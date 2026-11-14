# Give EC2 an IAM role

Source: Added requested IAM demo. Rewritten example; original notes remain outside this repository.

An IAM role is a temporary permission badge for a service. A trust policy says who may assume it. A permission policy says what it may do. An instance profile carries the role to EC2; no access keys are placed on the instance.

## Before starting
Complete the setup in ../../index.html. Run commands inside this demo folder.
Requires AWS identity, EC2/VPC/key-pair permissions, SSM GetParameter and DescribeAvailabilityZones; demo 12 also requires scoped IAM and PassRole permissions.
Needs your public .pub file from setup; remote provisioners also need the matching private PEM.

## Steps
1. Copy-Item terraform.tfvars.example terraform.tfvars. Edit ssh_cidr to your own public IPv4/32 and confirm region.
2. Apply with a training identity allowed to create IAM roles, policies, profiles, and pass this role to EC2.
3. Inspect the trust policy: only ec2.amazonaws.com may assume this role.
4. Inspect the permission policy: only s3:ListAllMyBuckets is granted. It does not allow reading or writing objects.
5. In EC2 → instance → Security, verify the IAM role. Optionally install AWS CLI v2 on EC2 and run aws sts get-caller-identity and aws s3api list-buckets there.

```powershell
terraform init
terraform fmt -recursive
terraform validate
terraform plan -out=demo.tfplan
terraform apply demo.tfplan
terraform output
```

## Expected result
The instance is attached to the role through the profile. STS on EC2 shows an assumed-role identity rather than your laptop identity.

## Cleanup
Run from this same folder and review the destroy plan.

```powershell
terraform plan -destroy -out=destroy.tfplan
terraform apply destroy.tfplan
terraform state list
```

An empty state list means this state tracks no resources. Check the AWS Console for leftovers if you changed state manually. Do not delete the folder before destroy.
