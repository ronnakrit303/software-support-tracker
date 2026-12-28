# Staging deploy role

This root manages the release role, its inline permissions, and one SSM Command document. It reads the existing instance and releases bucket. Use a separate state key so changes here cannot replace the shared EC2 or modify its instance profile.

```powershell
terraform -chdir=infra/staging-deploy init -backend=false -input=false -lockfile=readonly
terraform -chdir=infra/staging-deploy validate
terraform -chdir=infra/staging-deploy test
```

The tests use a mock AWS provider. For an account plan, use `backend.tf.example` with the approved state bucket in a local checkout, input the account and instance recorded for Staging, and use `-lock=false` when the request is for a read-only review. Keep backend configuration, tfvars, state, and plan files outside tracked source.

The default plan keeps assumption denied. For an enabled plan, either set `operator_role_arn` to an existing, approved, same-account role, or set `create_operator = true` to plan a dedicated sign-in user and MFA-protected Operator Role. The dedicated user can sign in locally and assume the Operator Role. The Operator Role has only permission to assume the Deploy Role. Each role session is limited to one hour. Jenkins PR CI does not use these identities.

Terraform does not manage passwords, MFA devices, or access keys for the dedicated user. After authorization and Apply, an administrator enrolls the user in the AWS Console and enables MFA. Verify that the enrolled identity can sign in with `aws login` and assume the roles in order before sending any release. Review both trust policies before applying an enabled plan.

Before enabling deployment, install the reviewed `ops/staging/staging.sh` on the managed node as an administrator and verify SSM Agent supports `ENV_VAR` parameters. The fixed `deploy-scoped` action reads `releases/staging/<commit>/<checksum>.tar.gz` by S3 Version ID. Approve the Jenkins Image ID and archive checksum on the trusted host before upload. See the [operator and rollout notes](../../docs/project-memory/Staging%20Deploy%20Role.md).
