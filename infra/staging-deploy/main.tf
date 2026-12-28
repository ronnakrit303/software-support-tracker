terraform {
  required_version = ">= 1.10.0, < 2.0.0"
  required_providers {
    aws = {
      source  = "hashicorp/aws"
      version = "~> 6.75.0"
    }
  }
}

variable "aws_account_id" {
  type = string
  validation {
    condition     = can(regex("^[0-9]{12}$", var.aws_account_id))
    error_message = "Use the account ID from the approved Staging receipt."
  }
}

variable "staging_instance_id" {
  type = string
  validation {
    condition     = can(regex("^i-[0-9a-f]{17}$", var.staging_instance_id))
    error_message = "Use the existing EC2 instance ID from the Staging receipt."
  }
}

variable "operator_role_arn" {
  type        = string
  default     = null
  description = "Exact ARN of an approved same-account operator role. Leave null for a locked trust policy."
  validation {
    condition     = var.operator_role_arn == null || can(regex("^arn:aws:iam::[0-9]{12}:role/[A-Za-z0-9+=,.@_/-]+$", var.operator_role_arn))
    error_message = "Use an IAM role ARN. IAM users and account-root principals are not valid operator inputs."
  }
}

variable "create_operator" {
  type        = bool
  default     = false
  description = "Plan a dedicated IAM sign-in identity and MFA-protected Operator Role when no approved role exists."
}

locals {
  region          = "ap-southeast-7"
  name            = "sst-staging-deploy"
  release_bucket  = "sst-staging-${var.aws_account_id}-${local.region}-releases"
  archive_prefix  = "releases/staging/"
  archive_arn     = "${data.aws_s3_bucket.releases.arn}/${local.archive_prefix}*.tar.gz"
  deploy_role_arn = "arn:aws:iam::${var.aws_account_id}:role/${local.name}"
  operator_name   = "sst-staging-operator"
  operator_arn = var.create_operator ? (
    "arn:aws:iam::${var.aws_account_id}:role/${aws_iam_role.operator[0].name}"
  ) : var.operator_role_arn
  expected_tags = { Environment = "staging", Project = "software-support-tracker" }
  command_params = {
    CommitSha     = "^[a-f0-9]{40}$"
    ArchiveSha256 = "^[a-f0-9]{64}$"
    ImageId       = "^sha256:[a-f0-9]{64}$"
    ObjectVersion = "^[A-Za-z0-9._/+=-]+$"
  }
}

provider "aws" {
  region              = local.region
  allowed_account_ids = [var.aws_account_id]
  default_tags {
    tags = merge(local.expected_tags, { ManagedBy = "terraform" })
  }
}

data "aws_instance" "staging" {
  instance_id = var.staging_instance_id
}

data "aws_s3_bucket" "releases" {
  bucket = local.release_bucket
}

data "aws_iam_role" "operator" {
  count = var.operator_role_arn == null ? 0 : 1
  name  = basename(var.operator_role_arn)
}

resource "aws_iam_user" "operator" {
  count = var.create_operator ? 1 : 0
  name  = local.operator_name
}

resource "aws_iam_role" "operator" {
  count                = var.create_operator ? 1 : 0
  name                 = local.operator_name
  max_session_duration = 3600
  assume_role_policy = jsonencode({
    Version = "2012-10-17"
    Statement = [{
      Effect    = "Allow"
      Principal = { AWS = "arn:aws:iam::${var.aws_account_id}:user/${aws_iam_user.operator[0].name}" }
      Action    = "sts:AssumeRole"
      Condition = { Bool = { "aws:MultiFactorAuthPresent" = "true" } }
    }]
  })
}

resource "aws_iam_user_policy" "operator_signin" {
  count = var.create_operator ? 1 : 0
  name  = "staging-operator-signin-only"
  user  = aws_iam_user.operator[0].name
  policy = jsonencode({
    Version = "2012-10-17"
    Statement = [
      {
        Effect   = "Allow"
        Action   = ["signin:AuthorizeOAuth2Access", "signin:CreateOAuth2Token"]
        Resource = "arn:aws:signin:*:${var.aws_account_id}:oauth2/public-client/localhost"
      },
      {
        Effect   = "Allow"
        Action   = "sts:AssumeRole"
        Resource = local.operator_arn
      },
    ]
  })
}

resource "aws_iam_role_policy" "operator" {
  count = var.create_operator ? 1 : 0
  name  = "assume-staging-deploy-only"
  role  = aws_iam_role.operator[0].name
  policy = jsonencode({
    Version = "2012-10-17"
    Statement = [{
      Effect   = "Allow"
      Action   = "sts:AssumeRole"
      Resource = local.deploy_role_arn
    }]
  })
}

resource "aws_iam_role" "deploy" {
  name                 = local.name
  max_session_duration = 3600
  assume_role_policy = jsonencode({
    Version = "2012-10-17"
    Statement = [{
      Effect = local.operator_arn == null ? "Deny" : "Allow"
      Principal = {
        AWS = local.operator_arn == null ? "*" : local.operator_arn
      }
      Action = "sts:AssumeRole"
    }]
  })

  lifecycle {
    precondition {
      condition     = !var.create_operator || var.operator_role_arn == null
      error_message = "Select either a dedicated new operator or an existing operator role, not both."
    }
    precondition {
      condition = var.operator_role_arn == null ? true : (
        startswith(var.operator_role_arn, "arn:aws:iam::${var.aws_account_id}:role/") &&
        var.operator_role_arn != local.deploy_role_arn &&
        one(data.aws_iam_role.operator[*].arn) == var.operator_role_arn
      )
      error_message = "The operator must be a different, existing role in this account and match the complete ARN."
    }
  }
}

resource "aws_ssm_document" "deploy" {
  name            = "SST-Staging-DeployRelease"
  document_type   = "Command"
  document_format = "JSON"
  content = jsonencode({
    schemaVersion = "2.2"
    description   = "Deploy a versioned release from the staging-only S3 prefix using the installed wrapper."
    parameters = {
      for name, pattern in local.command_params : name => {
        type              = "String"
        interpolationType = "ENV_VAR"
        allowedPattern    = pattern
      }
    }
    mainSteps = [{
      action       = "aws:runShellScript"
      name         = "deployStagingRelease"
      precondition = { StringEquals = ["platformType", "Linux"] }
      inputs = {
        timeoutSeconds = "360"
        runCommand = [
          "set -eu",
          "exec /opt/software-support-tracker/staging.sh deploy-scoped \"$SSM_CommitSha\" \"$SSM_ArchiveSha256\" \"$SSM_ImageId\" \"$SSM_ObjectVersion\"",
        ]
      }
    }]
  })

  lifecycle {
    precondition {
      condition     = alltrue([for key, value in local.expected_tags : lookup(data.aws_instance.staging.tags, key, null) == value])
      error_message = "The selected EC2 instance must have both project and Staging tags."
    }
  }
}

resource "aws_iam_role_policy" "deploy" {
  name = "staging-release-only"
  role = aws_iam_role.deploy.name
  policy = jsonencode({
    Version = "2012-10-17"
    Statement = [
      {
        Sid       = "UploadNewStagingArchive"
        Effect    = "Allow"
        Action    = "s3:PutObject"
        Resource  = local.archive_arn
        Condition = { StringEquals = { "s3:if-none-match" = "*" } }
      },
      {
        Sid      = "VerifyExistingStagingArchive"
        Effect   = "Allow"
        Action   = "s3:GetObject"
        Resource = local.archive_arn
      },
      {
        Sid      = "UseStagingReleaseDocument"
        Effect   = "Allow"
        Action   = "ssm:SendCommand"
        Resource = "arn:aws:ssm:${local.region}:${var.aws_account_id}:document/${aws_ssm_document.deploy.name}"
      },
      {
        Sid      = "TargetTheTaggedStagingInstance"
        Effect   = "Allow"
        Action   = "ssm:SendCommand"
        Resource = data.aws_instance.staging.arn
        Condition = { StringEquals = {
          "ssm:resourceTag/Project"     = local.expected_tags.Project
          "ssm:resourceTag/Environment" = local.expected_tags.Environment
        } }
      },
      {
        Sid       = "PollRunCommandInStagingRegion"
        Effect    = "Allow"
        Action    = "ssm:GetCommandInvocation"
        Resource  = "*"
        Condition = { StringEquals = { "aws:RequestedRegion" = local.region } }
      },
    ]
  })
}

output "deploy_role_arn" { value = aws_iam_role.deploy.arn }
output "deploy_document" { value = aws_ssm_document.deploy.name }
output "archive_prefix" { value = local.archive_prefix }
output "operator_enabled" { value = local.operator_arn != null }
output "operator_role_arn" { value = local.operator_arn }
