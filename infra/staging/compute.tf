data "aws_ssm_parameter" "ubuntu" {
  name = "/aws/service/canonical/ubuntu/server/24.04/stable/current/amd64/hvm/ebs-gp3/ami-id"
}

resource "aws_instance" "web" {
  ami                         = nonsensitive(data.aws_ssm_parameter.ubuntu.value)
  instance_type               = local.instance_type
  subnet_id                   = aws_subnet.web.id
  vpc_security_group_ids      = [module.web_security_group.id]
  iam_instance_profile        = aws_iam_instance_profile.web.name
  associate_public_ip_address = false

  credit_specification {
    cpu_credits = "standard"
  }

  metadata_options {
    http_endpoint               = "enabled"
    http_tokens                 = "required"
    http_put_response_hop_limit = 1
  }

  root_block_device {
    volume_type           = "gp3"
    volume_size           = 12
    encrypted             = true
    delete_on_termination = true
  }

  user_data = "#cloud-config\n${yamlencode({
    write_files = [
      {
        path        = "/usr/local/sbin/sst-mount-data"
        permissions = "0755"
        content     = file("${path.module}/files/mount-data.sh")
      },
      {
        path        = "/etc/systemd/system/sst-data.service"
        permissions = "0644"
        content     = templatefile("${path.module}/files/sst-data.service.tftpl", { volume_id = aws_ebs_volume.sqlite.id })
      }
    ]
    runcmd = [
      ["systemctl", "daemon-reload"],
      ["systemctl", "enable", "--now", "sst-data.service"],
    ]
  })}"
  user_data_replace_on_change = true

  tags = { Name = local.name }

  depends_on = [
    aws_iam_role_policy_attachment.ssm,
    aws_iam_role_policy.artifacts,
    aws_route_table_association.web,
    aws_route.internet,
  ]
}

resource "aws_ebs_volume" "sqlite" {
  availability_zone = aws_subnet.web.availability_zone
  type              = "gp3"
  size              = 8
  encrypted         = true

  tags = { Name = "${local.name}-sqlite" }
}

resource "aws_volume_attachment" "sqlite" {
  device_name = "/dev/sdf"
  volume_id   = aws_ebs_volume.sqlite.id
  instance_id = aws_instance.web.id
}
