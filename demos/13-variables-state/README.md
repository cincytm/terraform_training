# Variables, outputs, state, and drift

Source: Advance concepts .txt + Terraform_Understand_Basic_function.txt + new 1.txt. Rewritten example; original notes remain outside this repository.

Variables are inputs; outputs are results; state maps Terraform addresses to AWS IDs. State belongs to this working directory. It is sensitive and must survive until cleanup.

## Before starting
Complete the setup in ../../index.html. Run commands inside this demo folder.
Requires AWS identity, EC2/VPC/key-pair permissions, SSM GetParameter and DescribeAvailabilityZones; demo 12 also requires scoped IAM and PassRole permissions.
Needs your public .pub file from setup; remote provisioners also need the matching private PEM.

## Steps
1. Copy-Item terraform.tfvars.example terraform.tfvars. Edit ssh_cidr to your own public IPv4/32 and confirm region.
2. Apply and run terraform state list. Inspect module.classroom.aws_instance.web[0] with state show.
3. Change the Name tag of the instance manually in AWS. Run plan to see Terraform propose restoring it, then apply.
4. Use plan -refresh-only to inspect updates to state without proposing to change AWS. Apply such a plan only after review.
5. Use the advanced exercises in the guide for precedence, replacement and state removal. Never delete state to clean up infrastructure.

```powershell
terraform init
terraform fmt -recursive
terraform validate
terraform plan -out=demo.tfplan
terraform apply demo.tfplan
terraform output
```

## Expected result
The normal plan says no changes after apply. A manually changed managed tag appears as drift.

## Cleanup
Run from this same folder and review the destroy plan.

```powershell
terraform plan -destroy -out=destroy.tfplan
terraform apply destroy.tfplan
terraform state list
```

An empty state list means this state tracks no resources. Check the AWS Console for leftovers if you changed state manually. Do not delete the folder before destroy.
