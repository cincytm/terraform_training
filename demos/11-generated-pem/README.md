# Generate, attach, save, and output a PEM key

Source: Added requested demo. Rewritten example; original notes remain outside this repository.

Terraform generates an RSA key pair. AWS receives only the public key through aws_key_pair. local_sensitive_file saves the private PEM on your computer. The EC2 key_name attaches that key pair at launch.

## Before starting
Complete the setup in ../../index.html. Run commands inside this demo folder.
Requires AWS identity, EC2/VPC/key-pair permissions, SSM GetParameter and DescribeAvailabilityZones; demo 12 also requires scoped IAM and PassRole permissions.


## Steps
1. Copy-Item terraform.tfvars.example terraform.tfvars. Edit ssh_cidr to your own public IPv4/32 and confirm region.
2. Apply this lab. You do not need a pre-existing .pub file here.
3. Find classroom-key.pem in this demo folder. Use the SSH command output. On Windows, restrict its ACL using the setup instructions.
4. terraform output private_key_pem hides the secret by default; terraform output -raw private_key_pem deliberately reveals it. Avoid displaying or recording it in class.
5. Protect terraform.tfstate and backups: sensitive hides terminal output but does not encrypt state. Destroy removes the managed PEM file, so keep no valuable data on this demo instance.

```powershell
terraform init
terraform fmt -recursive
terraform validate
terraform plan -out=demo.tfplan
terraform apply demo.tfplan
terraform output
```

## Expected result
SSH with classroom-key.pem succeeds. AWS Key Pairs lists the key_name output. The private key is not stored in AWS.

## Cleanup
Run from this same folder and review the destroy plan.

```powershell
terraform plan -destroy -out=destroy.tfplan
terraform apply destroy.tfplan
terraform state list
```

An empty state list means this state tracks no resources. Check the AWS Console for leftovers if you changed state manually. Do not delete the folder before destroy.
