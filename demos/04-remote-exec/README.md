# Install Nginx over SSH

Source: Demo4.txt. Rewritten example; original notes remain outside this repository.

remote-exec runs commands on the EC2 computer over SSH. It needs a reachable public IP, port 22, the ubuntu login and your matching private PEM key.

## Before starting
Complete the setup in ../../index.html. Run commands inside this demo folder.
Requires AWS identity, EC2/VPC/key-pair permissions, SSM GetParameter and DescribeAvailabilityZones; demo 12 also requires scoped IAM and PassRole permissions.
Needs your public .pub file from setup; remote provisioners also need the matching private PEM.

## Steps
1. Copy-Item terraform.tfvars.example terraform.tfvars. Edit ssh_cidr to your own public IPv4/32 and confirm region.
2. Apply the lab. Terraform waits for cloud-init and installs Nginx through SSH.
3. Read the terraform_data resource: triggers_replace reruns setup when the instance ID changes.
4. Open http://PUBLIC_IP from the same public IP permitted by ssh_cidr. Use HTTP, not HTTPS.

```powershell
terraform init
terraform fmt -recursive
terraform validate
terraform plan -out=demo.tfplan
terraform apply demo.tfplan
terraform output
```

## Expected result
The Nginx welcome page loads. On EC2, systemctl is-active nginx prints active.

## Cleanup
Run from this same folder and review the destroy plan.

```powershell
terraform plan -destroy -out=destroy.tfplan
terraform apply destroy.tfplan
terraform state list
```

An empty state list means this state tracks no resources. Check the AWS Console for leftovers if you changed state manually. Do not delete the folder before destroy.
