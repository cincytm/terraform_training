# Upload and run a shell script

Source: Demo8_file.txt. Rewritten example; original notes remain outside this repository.

The file provisioner copies a local script to EC2. remote-exec then runs it. A script file is easier to read than a long list of inline commands.

## Before starting
Complete the setup in ../../index.html. Run commands inside this demo folder.
Requires AWS identity, EC2/VPC/key-pair permissions, SSM GetParameter and DescribeAvailabilityZones; demo 12 also requires scoped IAM and PassRole permissions.
Needs your public .pub file from setup; remote provisioners also need the matching private PEM.

## Steps
1. Copy-Item terraform.tfvars.example terraform.tfvars. Edit ssh_cidr to your own public IPv4/32 and confirm region.
2. Read script.sh before applying. It installs Nginx and writes a welcome page.
3. Apply. Terraform copies script.sh to /tmp and runs it using Bash.
4. If you edit the script, plan again: its SHA-256 hash is part of triggers_replace, so setup reruns.

```powershell
terraform init
terraform fmt -recursive
terraform validate
terraform plan -out=demo.tfplan
terraform apply demo.tfplan
terraform output
```

## Expected result
http://PUBLIC_IP shows Hello from the Terraform classroom.

## Cleanup
Run from this same folder and review the destroy plan.

```powershell
terraform plan -destroy -out=destroy.tfplan
terraform apply destroy.tfplan
terraform state list
```

An empty state list means this state tracks no resources. Check the AWS Console for leftovers if you changed state manually. Do not delete the folder before destroy.
