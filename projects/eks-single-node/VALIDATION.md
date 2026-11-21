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

## Expanded resource guide

- Rebuilt guide.html directly from the current Terraform files and README using tools/build_guide.py.
- Verified exact coverage of all **15 resource blocks**, with explanations of the **20 explicitly managed instances** produced by this configuration. The count excludes AWS-created underlying objects, data lookups and Kubernetes application objects.
- Verified 38 unique HTML IDs, all 39 guide links/anchor references, UTF-8 metadata, and removal of the old diagram's broken question-mark symbols.
- Embedded JavaScript passed `node --check`; resource filtering and print helpers still require interactive browser verification.
- Parent course structural and credential/private-key scan passed.
- This guide-only change does not alter Terraform infrastructure configuration; the prior Terraform validation and mock test results above remain applicable to that unchanged code.

The guide explains every resource's purpose, key settings, dependencies and verification, plus data sources, locals, IAM authentication/authorization, addon roles and the sample application. Its expandable resource code and source appendix are generated from the actual project files. Browser visual verification remains unconfirmed.

## Separate architecture plan

- Added architecture.html without changing any Terraform infrastructure configuration.
- Checked the topology, address ranges, IAM roles/policies and resource inventory against network.tf, iam.tf and main.tf.
- The plan distinguishes illustrative worker placement from the managed group's two-subnet eligibility, and the one-worker lab from the future production options.
- Architecture HTML: 18 unique IDs and 23 valid local/anchor links. The updated guide now has 40 valid links after linking to the plan.
- Embedded SVG parsed as valid XML; all arrow-marker references resolve; the three highlighted traffic path groups match their controls.
- Architecture JavaScript passed `node --check`.
- Parent course structural and credential/private-key scan passed.

Interactive highlighting, visual layout and print appearance have not been verified in a browser. The browser access host was unavailable during the preceding guide work; this plan's validation is structural, not a browser rendering claim. No AWS resources were created.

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
