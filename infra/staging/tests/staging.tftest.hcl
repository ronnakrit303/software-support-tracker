mock_provider "aws" {
  override_during = plan

  mock_data "aws_ec2_instance_type_offerings" {
    defaults = { locations = ["ap-southeast-7a"] }
  }

  mock_data "aws_ssm_parameter" {
    defaults = { value = "ami-00000000000000000" }
  }

  mock_resource "aws_instance" {
    defaults = { id = "i-00000000000000000" }
  }

  mock_resource "aws_security_group" {
    defaults = { id = "sg-00000000000000000" }
  }

  mock_resource "aws_ebs_volume" {
    defaults = { id = "vol-00000000000000000" }
  }
}

override_resource {
  target          = aws_s3_bucket.artifacts["backups"]
  override_during = plan
  values          = { arn = "arn:aws:s3:::sst-staging-mock-backups" }
}

override_resource {
  target          = aws_s3_bucket.artifacts["releases"]
  override_during = plan
  values          = { arn = "arn:aws:s3:::sst-staging-mock-releases" }
}

variables {
  aws_account_id   = "000000000000"
  staging_hostname = "staging.example.com"
}

run "staging_review" {
  command = plan

  assert {
    condition = (
      aws_instance.web.instance_type == "t3.small" &&
      aws_instance.web.credit_specification[0].cpu_credits == "standard" &&
      !aws_instance.web.associate_public_ip_address &&
      aws_instance.web.metadata_options[0].http_tokens == "required" &&
      aws_instance.web.metadata_options[0].http_put_response_hop_limit == 1 &&
      !aws_subnet.web.map_public_ip_on_launch &&
      aws_eip_association.web.instance_id == aws_instance.web.id &&
      aws_route.internet.destination_cidr_block == "0.0.0.0/0" &&
      aws_instance.web.vpc_security_group_ids == toset([module.web_security_group.id])
    )
    error_message = "Staging must use one t3.small in the web security group, IMDSv2, and a single Elastic IP."
  }

  assert {
    condition = (
      aws_instance.web.root_block_device[0].encrypted &&
      aws_instance.web.root_block_device[0].volume_size == 12 &&
      aws_instance.web.root_block_device[0].volume_type == "gp3" &&
      aws_ebs_volume.sqlite.encrypted && aws_ebs_volume.sqlite.size == 8 &&
      aws_ebs_volume.sqlite.type == "gp3" &&
      aws_ebs_volume.sqlite.availability_zone == aws_subnet.web.availability_zone &&
      aws_volume_attachment.sqlite.volume_id == aws_ebs_volume.sqlite.id &&
      strcontains(aws_instance.web.user_data, aws_ebs_volume.sqlite.id) &&
      !strcontains(file("${path.module}/files/mount-data.sh"), "\r") &&
      !strcontains(file("${path.module}/files/sst-data.service.tftpl"), "\r")
    )
    error_message = "The encrypted SQLite volume must be separate from the 12 GiB root and mounted by volume ID with LF-formatted bootstrap files."
  }

  assert {
    condition = (
      toset(keys(aws_s3_bucket.artifacts)) == toset(["backups", "releases"]) &&
      alltrue([for bucket in aws_s3_bucket.artifacts : !bucket.force_destroy]) &&
      alltrue([for block in aws_s3_bucket_public_access_block.artifacts :
        block.block_public_acls && block.block_public_policy &&
        block.ignore_public_acls && block.restrict_public_buckets
      ]) &&
      alltrue([for owner in aws_s3_bucket_ownership_controls.artifacts :
        owner.rule[0].object_ownership == "BucketOwnerEnforced"
      ]) &&
      alltrue([for bucket in aws_s3_bucket_server_side_encryption_configuration.artifacts :
        one(one(bucket.rule).apply_server_side_encryption_by_default).sse_algorithm == "AES256"
      ]) &&
      alltrue([for bucket in aws_s3_bucket_versioning.artifacts :
        bucket.versioning_configuration[0].status == "Enabled"
      ]) &&
      alltrue([for policy in aws_s3_bucket_policy.tls :
        jsondecode(policy.policy).Statement[0].Condition.Bool["aws:SecureTransport"] == "false" &&
        jsondecode(policy.policy).Statement[0].Effect == "Deny"
      ])
    )
    error_message = "The release and backup buckets must keep private, versioned, encrypted objects and deny non-TLS requests."
  }

  assert {
    condition = (
      aws_iam_role_policy_attachment.ssm.policy_arn == "arn:aws:iam::aws:policy/AmazonSSMManagedInstanceCore" &&
      {
        for s in jsondecode(aws_iam_role_policy.artifacts.policy).Statement :
        s.Sid => { actions = toset(s.Action), resource = s.Resource }
        } == {
        ReadReleaseObjects = { actions = toset(["s3:GetObject", "s3:GetObjectVersion"]), resource = "${aws_s3_bucket.artifacts["releases"].arn}/releases/*" }
        WriteBackups       = { actions = toset(["s3:PutObject"]), resource = "${aws_s3_bucket.artifacts["backups"].arn}/backups/*" }
        ReadRestoreObjects = { actions = toset(["s3:GetObject", "s3:GetObjectVersion"]), resource = "${aws_s3_bucket.artifacts["backups"].arn}/restore/*" }
      } &&
      output.staging_url == "https://staging.example.com"
    )
    error_message = "The EC2 role must have SSM core access and separate release, backup, and restore prefix permissions."
  }
}

run "hostname_can_wait_for_dns" {
  command = plan

  variables {
    staging_hostname = null
  }

  assert {
    condition     = output.staging_url == null
    error_message = "DNS can be left unset while planning the infrastructure."
  }
}

run "rejects_url_in_hostname" {
  command = plan

  variables {
    staging_hostname = "https://staging.example.com/path"
  }

  expect_failures = [var.staging_hostname]
}
