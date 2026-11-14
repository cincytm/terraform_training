# Your first EC2 instance

Source: Demo1.txt. Rewritten example; original notes remain outside this repository.

Terraform reads your code and asks AWS to build a small Ubuntu computer. A shared module also creates a VPC, public subnet, route, security group and key pair, so no default VPC is needed.

## Before starting
Complete the setup in ../../index.html. Run commands inside this demo folder.
Requires AWS identity, EC2/VPC/key-pair permissions, SSM GetParameter and DescribeAvailabilityZones; demo 12 also requires scoped IAM and PassRole permissions.
Needs your public .pub file from setup; remote provisioners also need the matching private PEM.

## Steps
1. Copy-Item terraform.tfvars.example terraform.tfvars. Edit ssh_cidr to your own public IPv4/32 and confirm region.
2. Open main.tf: source points to the shared classroom module. Open that module to follow the actual aws_instance resource.
3. Run the standard lab workflow. In the plan, + means create. Read every resource before approving.
4. Find the instance in EC2 → Instances in the selected region. Connect with the SSH command output.

```powershell
terraform init
terraform fmt -recursive
terraform validate
terraform plan -out=demo.tfplan
terraform apply demo.tfplan
terraform output
```

## Expected result
EC2 shows running and status checks pass. SSH displays an Ubuntu shell. No web server is installed yet.

## Cleanup
Run from this same folder and review the destroy plan.

```powershell
terraform plan -destroy -out=destroy.tfplan
terraform apply destroy.tfplan
terraform state list
```

An empty state list means this state tracks no resources. Check the AWS Console for leftovers if you changed state manually. Do not delete the folder before destroy.
