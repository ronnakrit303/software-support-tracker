# Stop alarm delivery before the probe's end date, without relying on an operator session.
resource "aws_iam_role" "stop_notifications" {
  count = local.pilot_stop_at == null ? 0 : 1

  name = "${local.name}-stop-notifications"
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

resource "aws_iam_role_policy" "stop_notifications" {
  count = length(aws_iam_role.stop_notifications)

  name = "disable-public-alarm-actions"
  role = aws_iam_role.stop_notifications[count.index].name
  policy = jsonencode({
    Version = "2012-10-17"
    Statement = [{
      Effect   = "Allow"
      Action   = "cloudwatch:DisableAlarmActions"
      Resource = local.alarm_arns
    }]
  })
}

resource "aws_scheduler_schedule" "stop_notifications" {
  count = length(aws_iam_role.stop_notifications)

  name                         = "${local.name}-stop-notifications"
  group_name                   = aws_scheduler_schedule_group.probe.name
  schedule_expression          = "at(${formatdate("YYYY-MM-DD'T'hh:mm:ss", local.pilot_stop_at)})"
  schedule_expression_timezone = "UTC"
  action_after_completion      = "NONE"
  state                        = "ENABLED"
  depends_on                   = [aws_iam_role_policy.stop_notifications, aws_scheduler_schedule.probe]

  flexible_time_window { mode = "OFF" }

  target {
    arn      = "arn:aws:scheduler:::aws-sdk:cloudwatch:disableAlarmActions"
    role_arn = aws_iam_role.stop_notifications[count.index].arn
    input    = jsonencode({ AlarmNames = local.alarm_names })
    retry_policy {
      maximum_event_age_in_seconds = 60
      maximum_retry_attempts       = 1
    }
  }
}
