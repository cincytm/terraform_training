# Verification

- Terraform 1.13.5, AWS provider 6.73.0, using the existing verified course provider and its full dependency lock file.
- `terraform init -backend=false` succeeded using the local provider directory.
- `terraform fmt -check` passed.
- `terraform validate` passed.
- `bash -n user-data.sh` passed (syntax-only, without running the script).
- Parent course structural and credential/private-key checks passed.

No AWS plan/apply/destroy was performed. The existing key pair, current AMI, real account permissions, instance capacity, boot-time package access, SSH and the web page still require verification in your AWS account. Terraform validation does not confirm those runtime behaviors.
