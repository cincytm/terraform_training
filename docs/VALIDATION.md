# Validation report

Checked on 14 November 2026.

## Passed

- Terraform 1.13.5 CLI downloaded from HashiCorp; ZIP SHA-256 matched the vendor checksum file.
- `terraform fmt -recursive` completed; final `fmt -check -recursive` passed.
- All 13 demo roots initialized with `-backend=false` and passed `terraform validate`.
- Providers selected and locked: AWS 6.73.0, GitHub 6.13.0, TLS 4.4.2, Local 2.9.1. Lock files are included for each demo.
- Corrected a destroy-time connection reference identified by real Terraform validation; the corrected lab 06 passed validation again.
- Course checker verifies 13 demo structures, 28 unique HTML IDs, local-file links and anchor targets, and absence of AWS access-key-shaped IDs and private-key material in course source files.
- Git ignores PEM files, state, plans and personal tfvars; dependency lock files remain trackable.
- HTML code samples synchronized with the formatted runnable files.
- Embedded JavaScript passed Node syntax checking.

## Verification limits

No AWS or GitHub plan/apply/destroy was executed. Account permissions, regional quotas, actual instance capacity, SSH connectivity, package installation and billing behavior need to be checked in the learner's account. Validation checks Terraform configuration and provider schemas; it does not prove a live deployment will succeed.

The browser access host was unavailable. Desktop and mobile visual rendering, clipboard behavior and print layout were not verified in a browser. The HTML contains responsive and print CSS, self-contained diagrams, navigation and copy-button fallback, but those interactions are not claimed as browser-tested.

## Recheck locally

From latest, run `python tools/check_course.py` and `terraform fmt -check -recursive`.
In each demo, run `terraform init -backend=false` then `terraform validate`.
Only after configuring your own credentials and reviewing costs should you run the plan/apply workflow described in the guide.
