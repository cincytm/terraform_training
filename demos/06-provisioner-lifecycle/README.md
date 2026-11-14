# Creation and destruction provisioners

Source: demo6.txt. Rewritten example; original notes remain outside this repository.

Creation provisioners run when their container resource is created. A destroy provisioner runs before its container is destroyed. Normal application installation should usually use user_data, an image, or configuration management.

## Before starting
Complete the setup in ../../index.html. Run commands inside this demo folder.
Requires AWS identity, EC2/VPC/key-pair permissions, SSM GetParameter and DescribeAvailabilityZones; demo 12 also requires scoped IAM and PassRole permissions.
Needs your public .pub file from setup; remote provisioners also need the matching private PEM.

## Steps
1. Copy-Item terraform.tfvars.example terraform.tfvars. Edit ssh_cidr to your own public IPv4/32 and confirm region.
2. Apply to install Nginx and print the private IP locally.
3. Run destroy and observe the SSH command stop Nginx before Terraform removes the instance.
4. The destruction connection uses self.input.host; destroy provisioners must not directly refer to unrelated resources.

```powershell
terraform init
terraform fmt -recursive
terraform validate
terraform plan -out=demo.tfplan
terraform apply demo.tfplan
terraform output
```

## Expected result
Nginx works after apply. Destroy finishes with no resources in this state. If EC2 is already gone, a destroy provisioner may fail; inspect and repair rather than hiding every failure.

## Cleanup
Run from this same folder and review the destroy plan.

```powershell
terraform plan -destroy -out=destroy.tfplan
terraform apply destroy.tfplan
terraform state list
```

An empty state list means this state tracks no resources. Check the AWS Console for leftovers if you changed state manually. Do not delete the folder before destroy.
