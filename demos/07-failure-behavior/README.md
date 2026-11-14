# Understand provisioner failures

Source: demo7.txt. Rewritten example; original notes remain outside this repository.

This lab deliberately runs a failing command with on_failure = continue. Terraform can report success even when application setup fails. This is a teaching exercise, not a reliable deployment pattern.

## Before starting
Complete the setup in ../../index.html. Run commands inside this demo folder.
Requires AWS identity, EC2/VPC/key-pair permissions, SSM GetParameter and DescribeAvailabilityZones; demo 12 also requires scoped IAM and PassRole permissions.
Needs your public .pub file from setup; remote provisioners also need the matching private PEM.

## Steps
1. Copy-Item terraform.tfvars.example terraform.tfvars. Edit ssh_cidr to your own public IPv4/32 and confirm region.
2. Apply and watch for the intentional exit code 1.
3. Notice that the later local-exec message still appears. Terraform success does not prove the application is healthy.
4. For fail-fast behavior, remove on_failure = continue, then plan -replace=terraform_data.configure and apply the saved plan. Expect failure; restore the setting before retrying.

```powershell
terraform init
terraform fmt -recursive
terraform validate
terraform plan -out=demo.tfplan
terraform apply demo.tfplan
terraform output
```

## Expected result
The first run completes but explicitly reports an intentional application setup failure. No Nginx is installed.

## Cleanup
Run from this same folder and review the destroy plan.

```powershell
terraform plan -destroy -out=destroy.tfplan
terraform apply destroy.tfplan
terraform state list
```

An empty state list means this state tracks no resources. Check the AWS Console for leftovers if you changed state manually. Do not delete the folder before destroy.
