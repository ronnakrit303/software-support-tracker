output "instance_id" {
  value = aws_instance.web.id
}

output "sqlite_volume_id" {
  value = aws_ebs_volume.sqlite.id
}

output "artifact_buckets" {
  value = { for kind, bucket in aws_s3_bucket.artifacts : kind => bucket.bucket }
}

output "staging_ipv4" {
  description = "Target for the manually managed staging A record."
  value       = aws_eip.web.public_ip
}

output "staging_url" {
  description = "Planned Caddy URL. DNS and HTTPS are verified during the rehearsal."
  value       = var.staging_hostname == null ? null : "https://${var.staging_hostname}"
}
