# EKS project verification

Checked 21 November 2026.

- Terraform 1.13.5 with the locally available AWS provider 6.73.0.
- `terraform init -backend=false` completed using the existing local provider installation. The project lock file reuses the original vendor-provided hashes after verifying its hash matches the local provider; future learners can run ordinary `terraform init`.
- `terraform validate` passed after the final Terraform configuration changes.
- `terraform fmt -check -recursive` passed.
- `terraform test` passed: **2 passed, 0 failed**, using a mock AWS provider, with no AWS calls. Assertions check the single-worker configuration, two public subnets in different zones, private API access, the local public /32 allowlist and explicit local administrator access. A negative test rejects world-open public API access.
- The example application's three YAML documents parse correctly; namespace, deployment, labels and ClusterIP service match.
- The original course checker and the EKS guide's local links/anchors passed.

No live AWS plan/apply/destroy was performed. No cluster has been provisioned by this work. Regional version availability, quotas/capacity, real IAM permissions, addon readiness, image pulls, local kubectl access and the Nginx page must be verified after deployment in your account. Mock tests cannot prove those live behaviors.

The browser access host was unavailable, so the new HTML guide was checked structurally but not visually in a browser.

## Recheck

From this project folder:

```powershell
terraform init -backend=false
terraform fmt -check -recursive
terraform validate
terraform test
```

The optional mock test suite requires Terraform 1.7 or later; use the tested 1.13.5 or another compatible version. Provisioning configuration itself supports Terraform 1.6+. Mock tests do not need terraform.tfvars or AWS credentials.

Before any live apply, fill in your own terraform.tfvars, verify AWS identity and current EKS pricing/version availability, and review the saved plan. Follow README.md for local connection and cleanup.
