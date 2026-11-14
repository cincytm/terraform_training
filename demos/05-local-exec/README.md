# Run a command on your own computer

Source: demo5.txt. Rewritten example; original notes remain outside this repository.

local-exec runs on the computer running Terraform, not on EC2. Here it prints the EC2 private IP. That IP is inside the VPC and is not usually reachable from your laptop.

## Before starting
Complete the setup in ../../index.html. Run commands inside this demo folder.
Requires AWS identity, EC2/VPC/key-pair permissions, SSM GetParameter and DescribeAvailabilityZones; demo 12 also requires scoped IAM and PassRole permissions.
Needs your public .pub file from setup; remote provisioners also need the matching private PEM.

## Steps
1. Copy-Item terraform.tfvars.example terraform.tfvars. Edit ssh_cidr to your own public IPv4/32 and confirm region.
2. Apply and observe the terminal message.
3. Run terraform output private_ips and compare it with the message.
4. Run apply again: the provisioner does not rerun unless its resource is replaced.

```powershell
terraform init
terraform fmt -recursive
terraform validate
terraform plan -out=demo.tfplan
terraform apply demo.tfplan
terraform output
```

## Expected result
The Terraform terminal prints the private IP; nothing is installed on EC2.

## Cleanup
Run from this same folder and review the destroy plan.

```powershell
terraform plan -destroy -out=destroy.tfplan
terraform apply destroy.tfplan
terraform state list
```

An empty state list means this state tracks no resources. Check the AWS Console for leftovers if you changed state manually. Do not delete the folder before destroy.
