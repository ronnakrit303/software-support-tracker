mock_provider "aws" {}

variables {
  account_id    = "111111111111"
  probe_archive = "main.tf"
}

run "dormant_plan" {
  command = plan

  assert {
    condition = (
      aws_scheduler_schedule.probe.state == "DISABLED" &&
      aws_scheduler_schedule.probe.schedule_expression == "cron(0/5 * * * ? *)" &&
      aws_scheduler_schedule.probe.schedule_expression_timezone == "UTC" &&
      jsondecode(aws_scheduler_schedule.probe.target[0].input).scheduled_at == "<aws.scheduler.scheduled-time>" &&
      aws_cloudwatch_log_group.probe.retention_in_days == 7 &&
      length(aws_scheduler_schedule.stop_notifications) == 0
    )
    error_message = "The initial five-minute schedule must be dormant with seven-day logs."
  }

  assert {
    condition = alltrue([
      for alarm in aws_cloudwatch_metric_alarm.probe :
      !alarm.actions_enabled && alarm.period == 300 && alarm.dimensions.Environment == "public"
    ])
    error_message = "Initial alarms must be muted and evaluate only public five-minute metrics."
  }

  assert {
    condition = (
      aws_cloudwatch_metric_alarm.probe["WebAvailable"].datapoints_to_alarm == 2 &&
      aws_cloudwatch_metric_alarm.probe["WebAvailable"].treat_missing_data == "missing" &&
      aws_cloudwatch_metric_alarm.probe["SnapshotsFresh"].datapoints_to_alarm == 2 &&
      aws_cloudwatch_metric_alarm.probe["SnapshotsFresh"].treat_missing_data == "missing" &&
      aws_cloudwatch_metric_alarm.probe["UpdaterOnSchedule"].datapoints_to_alarm == 2 &&
      aws_cloudwatch_metric_alarm.probe["UpdaterOnSchedule"].treat_missing_data == "missing" &&
      length(aws_cloudwatch_metric_alarm.probe["UpdaterOnSchedule"].ok_actions) == 1 &&
      aws_cloudwatch_metric_alarm.probe["ProbeCompleted"].datapoints_to_alarm == 3 &&
      aws_cloudwatch_metric_alarm.probe["ProbeCompleted"].treat_missing_data == "breaching"
    )
    error_message = "Outage, stale data, an overdue updater, and missing probes require separate alarm semantics."
  }
}

run "pilot_stops_notifications_automatically" {
  command = plan

  variables {
    schedule_enabled = true
    pilot_end        = "${formatdate("YYYY-MM-DD'T'hh:mm:ss", timeadd(timestamp(), "47h"))}+05:30"
  }

  assert {
    condition = (
      aws_scheduler_schedule.probe.state == "ENABLED" &&
      aws_scheduler_schedule.probe.end_date == timeadd(replace(var.pilot_end, "+05:30", "Z"), "-5h30m") &&
      aws_scheduler_schedule.stop_notifications[0].schedule_expression == "at(${formatdate("YYYY-MM-DD'T'hh:mm:ss", timeadd(replace(var.pilot_end, "+05:30", "Z"), "-5h32m"))})" &&
      aws_scheduler_schedule.stop_notifications[0].target[0].arn == "arn:aws:scheduler:::aws-sdk:cloudwatch:disableAlarmActions" &&
      toset(jsondecode(aws_scheduler_schedule.stop_notifications[0].target[0].input).AlarmNames) == toset([
        "sst-public-monitoring-web-down", "sst-public-monitoring-snapshots-stale",
        "sst-public-monitoring-updater-overdue", "sst-public-monitoring-probe-silent"
      ])
    )
    error_message = "The stop schedule must disable all public alarms two minutes before the pilot ends."
  }

  assert {
    condition     = alltrue([for alarm in aws_cloudwatch_metric_alarm.probe : !alarm.actions_enabled])
    error_message = "Starting the pilot must support a warm-up with notifications off."
  }
}

run "continuous_monitoring_requires_explicit_selection" {
  command = plan

  variables {
    schedule_enabled      = true
    continuous_monitoring = true
  }

  assert {
    condition = (
      aws_scheduler_schedule.probe.state == "ENABLED" &&
      aws_scheduler_schedule.probe.end_date == null &&
      length(aws_scheduler_schedule.stop_notifications) == 0
    )
    error_message = "Continuous monitoring must run without pilot-only scheduling or SNS expiration."
  }
}

run "continuous_monitoring_with_deadline_is_rejected" {
  command = plan

  variables {
    schedule_enabled      = true
    continuous_monitoring = true
    pilot_end             = "2099-01-01T00:00:00Z"
  }

  expect_failures = [aws_scheduler_schedule.probe]
}

run "activation_without_deadline_is_rejected" {
  command = plan

  variables {
    schedule_enabled = true
  }

  expect_failures = [aws_scheduler_schedule.probe]
}

run "activation_with_outlying_deadline_is_rejected" {
  command = plan

  variables {
    schedule_enabled = true
    pilot_end        = "2099-01-01T00:00:00Z"
  }

  expect_failures = [aws_scheduler_schedule.probe]
}

run "alerts_on_a_disabled_schedule_are_rejected" {
  command = plan

  variables {
    notifications_enabled = true
  }

  expect_failures = [aws_scheduler_schedule.probe]
}
