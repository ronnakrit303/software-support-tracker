terraform {
  required_version = ">= 1.10.0, < 2.0.0"
  required_providers {
    aws = {
      source  = "hashicorp/aws"
      version = "~> 6.75.0"
    }
  }
}

variable "account_id" { type = string }
variable "target_address" { type = string }
variable "probe_archive" { type = string }
variable "topic_arn" { type = string }
variable "schedule_end" { type = string }

provider "aws" {
  region              = "ap-southeast-7"
  allowed_account_ids = [var.account_id]

  default_tags {
    tags = {
      Project     = "software-support-tracker"
      Environment = "staging"
      Purpose     = "monitoring-rehearsal"
    }
  }
}

locals {
  name      = "sst-staging-monitoring-drill"
  region    = "ap-southeast-7"
  namespace = "SoftwareSupportTracker/StagingRehearsal"
  alarms = {
    WebAvailable   = { suffix = "web-down", periods = 2, missing = "missing" }
    SnapshotsFresh = { suffix = "snapshots-stale", periods = 2, missing = "missing" }
    ProbeCompleted = { suffix = "probe-silent", periods = 3, missing = "breaching" }
  }
}

resource "aws_cloudwatch_log_group" "probe" {
  name              = "/aws/lambda/${local.name}"
  retention_in_days = 7
}

resource "aws_iam_role" "probe" {
  name = "${local.name}-lambda"
  assume_role_policy = jsonencode({
    Version   = "2012-10-17"
    Statement = [{ Effect = "Allow", Action = "sts:AssumeRole", Principal = { Service = "lambda.amazonaws.com" } }]
  })
}

resource "aws_iam_role_policy" "probe" {
  name = "publish-probe-results"
  role = aws_iam_role.probe.id
  policy = jsonencode({
    Version = "2012-10-17"
    Statement = [
      {
        Effect   = "Allow"
        Action   = ["logs:CreateLogStream", "logs:PutLogEvents"]
        Resource = "${aws_cloudwatch_log_group.probe.arn}:log-stream:*"
      },
      {
        Effect    = "Allow"
        Action    = "cloudwatch:PutMetricData"
        Resource  = "*"
        Condition = { StringEquals = { "cloudwatch:namespace" = local.namespace } }
      }
    ]
  })
}

resource "aws_lambda_function" "probe" {
  function_name    = local.name
  role             = aws_iam_role.probe.arn
  filename         = var.probe_archive
  source_code_hash = filebase64sha256(var.probe_archive)
  runtime          = "python3.13"
  handler          = "probe.handler"
  memory_size      = 128
  timeout          = 10
  depends_on       = [aws_iam_role_policy.probe]

  environment {
    variables = {
      TARGET_ADDRESS   = var.target_address
      TARGET_HOSTNAME  = "staging.sst.test"
      METRIC_NAMESPACE = local.namespace
    }
  }
}

resource "aws_lambda_function_event_invoke_config" "probe" {
  function_name                = aws_lambda_function.probe.function_name
  maximum_event_age_in_seconds = 60
  maximum_retry_attempts       = 0
}

resource "aws_scheduler_schedule_group" "drill" {
  name = local.name
}

resource "aws_iam_role" "scheduler" {
  name = "${local.name}-scheduler"
  assume_role_policy = jsonencode({
    Version = "2012-10-17"
    Statement = [{
      Effect    = "Allow"
      Action    = "sts:AssumeRole"
      Principal = { Service = "scheduler.amazonaws.com" }
      Condition = {
        StringEquals = { "aws:SourceAccount" = var.account_id }
        ArnEquals    = { "aws:SourceArn" = aws_scheduler_schedule_group.drill.arn }
      }
    }]
  })
}

resource "aws_iam_role_policy" "scheduler" {
  name = "invoke-staging-probe"
  role = aws_iam_role.scheduler.id
  policy = jsonencode({
    Version   = "2012-10-17"
    Statement = [{ Effect = "Allow", Action = "lambda:InvokeFunction", Resource = aws_lambda_function.probe.arn }]
  })
}

resource "aws_scheduler_schedule" "probe" {
  name                = local.name
  group_name          = aws_scheduler_schedule_group.drill.name
  schedule_expression = "rate(1 minute)"
  end_date            = var.schedule_end
  depends_on          = [aws_iam_role_policy.scheduler, aws_lambda_function_event_invoke_config.probe]

  lifecycle {
    precondition {
      condition     = timecmp(var.schedule_end, plantimestamp()) > 0 && timecmp(var.schedule_end, timeadd(plantimestamp(), "2h")) <= 0
      error_message = "The one-minute staging drill must end within two hours."
    }
  }

  flexible_time_window { mode = "OFF" }

  target {
    arn      = aws_lambda_function.probe.arn
    role_arn = aws_iam_role.scheduler.arn
    retry_policy {
      maximum_event_age_in_seconds = 60
      maximum_retry_attempts       = 0
    }
  }
}

resource "aws_sns_topic_policy" "alarms" {
  arn = var.topic_arn
  policy = jsonencode({
    Version = "2012-10-17"
    Statement = [{
      Effect    = "Allow"
      Principal = { Service = "cloudwatch.amazonaws.com" }
      Action    = "sns:Publish"
      Resource  = var.topic_arn
      Condition = {
        StringEquals = { "aws:SourceAccount" = var.account_id }
        ArnEquals = {
          "aws:SourceArn" = [for alarm in local.alarms : "arn:aws:cloudwatch:${local.region}:${var.account_id}:alarm:${local.name}-${alarm.suffix}"]
        }
      }
    }]
  })
}

resource "aws_cloudwatch_metric_alarm" "probe" {
  for_each = local.alarms

  alarm_name          = "${local.name}-${each.value.suffix}"
  namespace           = local.namespace
  metric_name         = each.key
  dimensions          = { Environment = "staging" }
  statistic           = "Minimum"
  period              = 60
  evaluation_periods  = each.value.periods
  datapoints_to_alarm = each.value.periods
  comparison_operator = "LessThanThreshold"
  threshold           = 1
  treat_missing_data  = each.value.missing
  actions_enabled     = false
  alarm_actions       = [var.topic_arn]
  ok_actions          = [var.topic_arn]
  depends_on          = [aws_sns_topic_policy.alarms]
}
