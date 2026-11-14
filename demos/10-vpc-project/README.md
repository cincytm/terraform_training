# Build the complete AWS network

Source: Terrafrom_Project_Demo.txt + Basic_Concepts.pptx. Rewritten example; original notes remain outside this repository.

This project adds an explicit network interface with private IP 10.42.1.10 and an Elastic IP. user_data installs Nginx at boot without Terraform SSH provisioners.

## Before starting
Complete the setup in ../../index.html. Run commands inside this demo folder.
Requires AWS identity, EC2/VPC/key-pair permissions, SSM GetParameter and DescribeAvailabilityZones; demo 12 also requires scoped IAM and PassRole permissions.
Needs your public .pub file from setup; remote provisioners also need the matching private PEM.

## Steps
1. Copy-Item terraform.tfvars.example terraform.tfvars. Edit ssh_cidr to your own public IPv4/32 and confirm region.
2. Read the shared module from top to bottom: VPC → subnet → gateway → route table → security group → key pair → ENI → EC2 → Elastic IP.
3. Apply. The network interface and EC2 use the same subnet and security group. The Elastic IP depends on EC2 attaching the ENI.
4. Wait for cloud-init using SSH: sudo cloud-init status --wait. Open the public IP with HTTP.
5. Explain why port 443 is not open: no TLS certificate or HTTPS listener has been configured.

```powershell
terraform init
terraform fmt -recursive
terraform validate
terraform plan -out=demo.tfplan
terraform apply demo.tfplan
terraform output
```

## Expected result
A stable Elastic IP serves Nginx. EC2 networking shows 10.42.1.10. Verify route 0.0.0.0/0 points to the Internet Gateway.

## Cleanup
Run from this same folder and review the destroy plan.

```powershell
terraform plan -destroy -out=destroy.tfplan
terraform apply destroy.tfplan
terraform state list
```

An empty state list means this state tracks no resources. Check the AWS Console for leftovers if you changed state manually. Do not delete the folder before destroy.
