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
variable "probe_archive" { type = string }
variable "schedule_enabled" {
  type    = bool
  default = false
}

variable "notifications_enabled" {
  type    = bool
  default = false
}

variable "continuous_monitoring" {
  type    = bool
  default = false
}

variable "pilot_end" {
  type    = string
  default = null
}

provider "aws" {
  region              = "ap-southeast-7"
  allowed_account_ids = [var.account_id]

  default_tags {
    tags = {
      Project     = "software-support-tracker"
      Environment = "public"
      Purpose     = "public-monitoring"
    }
  }
}

locals {
  name      = "sst-public-monitoring"
  region    = "ap-southeast-7"
  namespace = "SoftwareSupportTracker/PublicMonitoring"
  alarms = {
    WebAvailable      = { suffix = "web-down", periods = 2, missing = "missing" }
    SnapshotsFresh    = { suffix = "snapshots-stale", periods = 2, missing = "missing" }
    ProbeCompleted    = { suffix = "probe-silent", periods = 3, missing = "breaching" }
    UpdaterOnSchedule = { suffix = "updater-overdue", periods = 2, missing = "missing" }
  }
  alarm_names = [for alarm in local.alarms : "${local.name}-${alarm.suffix}"]
  alarm_arns  = [for name in local.alarm_names : "arn:aws:cloudwatch:${local.region}:${var.account_id}:alarm:${name}"]

  # A one-time Scheduler expression has no offset field. Convert the deadline
  # to UTC before formatting the recurring and one-time schedules.
  pilot_offset = try(regex("(?P<sign>[+-])(?P<hours>[0-9]{2}):(?P<minutes>[0-9]{2})$", var.pilot_end), null)
  pilot_offset_minutes = local.pilot_offset == null ? 0 : (
    (tonumber(local.pilot_offset.hours) * 60 + tonumber(local.pilot_offset.minutes)) *
    (local.pilot_offset.sign == "+" ? 1 : -1)
  )
  pilot_end_utc = try(
    timeadd(replace(var.pilot_end, "/[+-][0-9]{2}:[0-9]{2}$/", "Z"), "${- local.pilot_offset_minutes}m"),
    null
  )
  pilot_stop_at = var.schedule_enabled ? try(timeadd(local.pilot_end_utc, "-2m"), null) : null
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
  handler          = "ops.monitoring.public_probe.handler"
  architectures    = ["x86_64"]
  memory_size      = 128
  timeout          = 10
  depends_on       = [aws_iam_role_policy.probe]
}

resource "aws_lambda_function_event_invoke_config" "probe" {
  function_name                = aws_lambda_function.probe.function_name
  maximum_event_age_in_seconds = 60
  maximum_retry_attempts       = 0
}

resource "aws_scheduler_schedule_group" "probe" {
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
        ArnEquals    = { "aws:SourceArn" = aws_scheduler_schedule_group.probe.arn }
      }
    }]
  })
}

resource "aws_iam_role_policy" "scheduler" {
  name = "invoke-public-probe"
  role = aws_iam_role.scheduler.id
  policy = jsonencode({
    Version   = "2012-10-17"
    Statement = [{ Effect = "Allow", Action = "lambda:InvokeFunction", Resource = aws_lambda_function.probe.arn }]
  })
}

resource "aws_scheduler_schedule" "probe" {
  name                         = local.name
  group_name                   = aws_scheduler_schedule_group.probe.name
  schedule_expression          = "cron(0/5 * * * ? *)"
  schedule_expression_timezone = "UTC"
  state                        = var.schedule_enabled ? "ENABLED" : "DISABLED"
  end_date                     = local.pilot_end_utc
  depends_on                   = [aws_iam_role_policy.scheduler, aws_lambda_function_event_invoke_config.probe]

  lifecycle {
    precondition {
      condition = !var.schedule_enabled || (var.continuous_monitoring ? var.pilot_end == null : (
        var.pilot_end == null ? false : try(
          timecmp(var.pilot_end, plantimestamp()) > 0 && timecmp(var.pilot_end, timeadd(plantimestamp(), "48h")) <= 0,
          false
        )
      ))
      error_message = "Continuous monitoring must have no end time. An enabled pilot needs a valid end time within 48 hours."
    }

    precondition {
      condition     = !var.notifications_enabled || var.schedule_enabled
      error_message = "Notifications require an enabled probe schedule."
    }
  }

  flexible_time_window { mode = "OFF" }

  target {
    arn      = aws_lambda_function.probe.arn
    role_arn = aws_iam_role.scheduler.arn
    # Scheduler replaces the literal context attribute at invocation.
    input = "{\"scheduled_at\":\"<aws.scheduler.scheduled-time>\"}"
    retry_policy {
      maximum_event_age_in_seconds = 60
      maximum_retry_attempts       = 0
    }
  }
}

resource "aws_sns_topic" "alarms" {
  name = local.name
}

resource "aws_sns_topic_policy" "alarms" {
  arn = aws_sns_topic.alarms.arn
  policy = jsonencode({
    Version = "2012-10-17"
    Statement = [{
      Effect    = "Allow"
      Principal = { Service = "cloudwatch.amazonaws.com" }
      Action    = "sns:Publish"
      Resource  = aws_sns_topic.alarms.arn
      Condition = merge({
        StringEquals = { "aws:SourceAccount" = var.account_id }
        ArnEquals    = { "aws:SourceArn" = local.alarm_arns }
        }, local.pilot_stop_at == null ? {} : {
        DateLessThan = { "aws:CurrentTime" = var.pilot_end }
      })
    }]
  })
}

resource "aws_cloudwatch_metric_alarm" "probe" {
  for_each = local.alarms

  alarm_name          = "${local.name}-${each.value.suffix}"
  namespace           = local.namespace
  metric_name         = each.key
  dimensions          = { Environment = "public" }
  statistic           = "Minimum"
  period              = 300
  evaluation_periods  = each.value.periods
  datapoints_to_alarm = each.value.periods
  comparison_operator = "LessThanThreshold"
  threshold           = 1
  treat_missing_data  = each.value.missing
  actions_enabled     = var.notifications_enabled
  alarm_actions       = [aws_sns_topic.alarms.arn]
  ok_actions          = [aws_sns_topic.alarms.arn]
  depends_on          = [aws_sns_topic_policy.alarms, aws_scheduler_schedule.stop_notifications]
}
