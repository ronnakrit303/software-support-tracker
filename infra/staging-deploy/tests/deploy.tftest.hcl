mock_provider "aws" {
  mock_data "aws_s3_bucket" {
    defaults = { arn = "arn:aws:s3:::sst-staging-123456789012-ap-southeast-7-releases" }
  }
  mock_data "aws_instance" {
    defaults = {
      arn  = "arn:aws:ec2:ap-southeast-7:123456789012:instance/i-0123456789abcdef0"
      tags = { Environment = "staging", Project = "software-support-tracker" }
    }
  }
  mock_data "aws_iam_role" {
    defaults = { arn = "arn:aws:iam::123456789012:role/platform/approved-operator" }
  }
  mock_resource "aws_ssm_document" {
    defaults = { arn = "arn:aws:ssm:ap-southeast-7:123456789012:document/SST-Staging-DeployRelease" }
  }
}

variables {
  aws_account_id      = "123456789012"
  staging_instance_id = "i-0123456789abcdef0"
}

run "locked_until_a_role_is_approved" {
  command = plan

  assert {
    condition = (
      !output.operator_enabled && aws_iam_role.deploy.max_session_duration == 3600 &&
      one(jsondecode(aws_iam_role.deploy.assume_role_policy).Statement).Effect == "Deny"
    )
    error_message = "The default role must deny assumption and limit sessions to one hour."
  }
}

run "restrict_deploy_to_one_prefix_document_and_instance" {
  command = apply

  variables {
    operator_role_arn = "arn:aws:iam::123456789012:role/platform/approved-operator"
  }

  assert {
    condition = (
      one(jsondecode(aws_iam_role.deploy.assume_role_policy).Statement).Principal.AWS == var.operator_role_arn &&
      toset([for s in jsondecode(aws_iam_role_policy.deploy.policy).Statement : s.Action]) ==
      toset(["s3:PutObject", "s3:GetObject", "ssm:SendCommand", "ssm:GetCommandInvocation"]) &&
      alltrue([for s in jsondecode(aws_iam_role_policy.deploy.policy).Statement :
        startswith(s.Action, "s3:") ? s.Resource == "arn:aws:s3:::sst-staging-123456789012-ap-southeast-7-releases/releases/staging/*.tar.gz" : true
      ])
    )
    error_message = "The operator must trust only the approved role and use the staging-only object path."
  }

  assert {
    condition = toset([for s in jsondecode(aws_iam_role_policy.deploy.policy).Statement : s.Resource if s.Action == "ssm:SendCommand"]) == toset([
      "arn:aws:ssm:ap-southeast-7:123456789012:document/SST-Staging-DeployRelease",
      "arn:aws:ec2:ap-southeast-7:123456789012:instance/i-0123456789abcdef0",
    ])
    error_message = "SendCommand must be scoped to the Staging deployment document and instance."
  }

  assert {
    condition = (
      alltrue([for parameter in jsondecode(aws_ssm_document.deploy.content).parameters : parameter.interpolationType == "ENV_VAR"]) &&
      !strcontains(one(jsondecode(aws_ssm_document.deploy.content).mainSteps).inputs.runCommand[1], "{{") &&
      strcontains(one(jsondecode(aws_ssm_document.deploy.content).mainSteps).inputs.runCommand[1], "/staging.sh deploy-scoped")
    )
    error_message = "Document parameters must remain environment values for the fixed Staging helper."
  }
}

run "reject_wrong_environment" {
  command = plan

  override_data {
    target = data.aws_instance.staging
    values = { tags = { Environment = "production", Project = "software-support-tracker" } }
  }

  expect_failures = [aws_ssm_document.deploy]
}

run "reject_wrong_account_operator" {
  command = plan

  variables {
    operator_role_arn = "arn:aws:iam::987654321000:role/platform/approved-operator"
  }

  expect_failures = [aws_iam_role.deploy]
}

run "plan_dedicated_operator_with_mfa_and_no_direct_deploy_permissions" {
  command = plan

  variables {
    create_operator = true
  }

  assert {
    condition = (
      output.operator_enabled && length(aws_iam_user.operator) == 1 &&
      one(jsondecode(aws_iam_role.deploy.assume_role_policy).Statement).Principal.AWS == "arn:aws:iam::123456789012:role/sst-staging-operator" &&
      one(jsondecode(aws_iam_role.operator[0].assume_role_policy).Statement).Principal.AWS == "arn:aws:iam::123456789012:user/sst-staging-operator" &&
      one(jsondecode(aws_iam_role.operator[0].assume_role_policy).Statement).Condition.Bool["aws:MultiFactorAuthPresent"] == "true" &&
      aws_iam_role.operator[0].max_session_duration == 3600
    )
    error_message = "Trust must run from one dedicated human identity through MFA and the Operator Role to the Deploy Role."
  }

  assert {
    condition = (
      one(jsondecode(aws_iam_role_policy.operator[0].policy).Statement).Action == "sts:AssumeRole" &&
      one(jsondecode(aws_iam_role_policy.operator[0].policy).Statement).Resource == "arn:aws:iam::123456789012:role/sst-staging-deploy" &&
      jsondecode(aws_iam_user_policy.operator_signin[0].policy).Statement[1].Resource == "arn:aws:iam::123456789012:role/sst-staging-operator" &&
      jsondecode(aws_iam_user_policy.operator_signin[0].policy).Statement[0].Resource == "arn:aws:signin:*:123456789012:oauth2/public-client/localhost"
    )
    error_message = "The new user must be limited to local sign-in and assuming the Operator Role, which may assume only Staging Deploy."
  }
}

run "reject_two_operator_sources" {
  command = plan

  variables {
    create_operator   = true
    operator_role_arn = "arn:aws:iam::123456789012:role/platform/approved-operator"
  }

  expect_failures = [aws_iam_role.deploy]
}
