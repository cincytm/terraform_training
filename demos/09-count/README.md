# Create three instances with count

Source: Demo9.txt + new 2.txt. Rewritten example; original notes remain outside this repository.

count creates indexed copies: [0], [1], [2]. count.index starts at zero. Tags add one so the names end in 1, 2, 3. Three instances cost more than one.

## Before starting
Complete the setup in ../../index.html. Run commands inside this demo folder.
Requires AWS identity, EC2/VPC/key-pair permissions, SSM GetParameter and DescribeAvailabilityZones; demo 12 also requires scoped IAM and PassRole permissions.
Needs your public .pub file from setup; remote provisioners also need the matching private PEM.

## Steps
1. Copy-Item terraform.tfvars.example terraform.tfvars. Edit ssh_cidr to your own public IPv4/32 and confirm region.
2. Review instance_count = 3 in main.tf and count = 3 in terraform_data. Keep them aligned.
3. Apply only when you are ready to pay for three instances. Each gets the script.
4. Read the public_ips list and visit all three HTTP addresses.

```powershell
terraform init
terraform fmt -recursive
terraform validate
terraform plan -out=demo.tfplan
terraform apply demo.tfplan
terraform output
```

## Expected result
Three EC2 instances have unique IDs, IPs and numbered tags. All show the welcome page.

## Cleanup
Run from this same folder and review the destroy plan.

```powershell
terraform plan -destroy -out=destroy.tfplan
terraform apply destroy.tfplan
terraform state list
```

An empty state list means this state tracks no resources. Check the AWS Console for leftovers if you changed state manually. Do not delete the folder before destroy.
