# Staging deploy role

This root manages the release role, its inline permissions, and one SSM Command document. It reads the existing instance and releases bucket. Use a separate state key so changes here cannot replace the shared EC2 or modify its instance profile.

```powershell
terraform -chdir=infra/staging-deploy init -backend=false -input=false -lockfile=readonly
terraform -chdir=infra/staging-deploy validate
terraform -chdir=infra/staging-deploy test
```

The tests use a mock AWS provider. For an account plan, use `backend.tf.example` with the approved state bucket in a local checkout, input the account and instance recorded for Staging, and use `-lock=false` when the request is for a read-only review. Keep backend configuration, tfvars, state, and plan files outside tracked source.

Leave `operator_role_arn` unset to review the proposal with assumption explicitly denied. An enabled plan requires an existing, approved, same-account operator role and a new review. Use temporary operator access with MFA at the identity provider to obtain a Deploy Role session of at most one hour. Jenkins PR CI does not use this identity.

Before enabling deployment, install the reviewed `ops/staging/staging.sh` on the managed node as an administrator and verify SSM Agent supports `ENV_VAR` parameters. The fixed `deploy-scoped` action reads `releases/staging/<commit>/<checksum>.tar.gz` by S3 Version ID. Approve the Jenkins Image ID and archive checksum on the trusted host before upload. See the [operator and rollout notes](../../docs/project-memory/Staging%20Deploy%20Role.md).
