# Change, replace, and destroy

Source: Demo2.txt + basic notes. Rewritten example; original notes remain outside this repository.

A Name tag is a label. Changing it normally updates the instance. Changing the AMI normally replaces the instance, losing data on its root disk.

## Before starting
Complete the setup in ../../index.html. Run commands inside this demo folder.
Requires AWS identity, EC2/VPC/key-pair permissions, SSM GetParameter and DescribeAvailabilityZones; demo 12 also requires scoped IAM and PassRole permissions.
Needs your public .pub file from setup; remote provisioners also need the matching private PEM.

## Steps
1. Copy-Item terraform.tfvars.example terraform.tfvars. Edit ssh_cidr to your own public IPv4/32 and confirm region.
2. Apply this lab once. Change lab_name in terraform.tfvars, then plan and inspect changes.
3. Find another Ubuntu x86 AMI in EC2 → AMIs → Public images; verify Canonical ownership and the same region. Set ami_id in terraform.tfvars.
4. Run plan and inspect replacement (-/+ or +/-). Apply only after accepting disk loss.
5. Remove ami_id to return to the SSM-selected image, or destroy the whole lab.

```powershell
terraform init
terraform fmt -recursive
terraform validate
terraform plan -out=demo.tfplan
terraform apply demo.tfplan
terraform output
```

## Expected result
Compare terraform output instance_ids before and after AMI replacement. Do not copy an AMI from another region.

## Cleanup
Run from this same folder and review the destroy plan.

```powershell
terraform plan -destroy -out=destroy.tfplan
terraform apply destroy.tfplan
terraform state list
```

An empty state list means this state tracks no resources. Check the AWS Console for leftovers if you changed state manually. Do not delete the folder before destroy.
