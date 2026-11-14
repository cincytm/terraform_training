# Create a private GitHub repository

Source: Demo3.txt. Rewritten example; original notes remain outside this repository.

A provider is an API translator. The GitHub provider manages repositories; the AWS provider manages AWS resources. This lab creates no AWS resources.

## Before starting
Complete the setup in ../../index.html. Run commands inside this demo folder.
Requires GitHub authentication; does not need AWS.


## Steps
1. Copy-Item terraform.tfvars.example terraform.tfvars. Set a unique repository_name and GitHub environment variables.
2. Create a GitHub fine-grained token limited to a training owner, with repository Administration write permission and access sufficient to create the repository. Organization policies may require approval.
3. Set GITHUB_TOKEN in this terminal without writing it into a .tf file. Set GITHUB_OWNER to your GitHub user or approved organization.
4. Copy terraform.tfvars.example to terraform.tfvars and choose a unique repository_name. Run init, fmt, validate, plan, apply.
5. Open the repository_url output. Before destroy, keep anything you want: destroy deletes the GitHub repository.

```powershell
terraform init
terraform fmt -recursive
terraform validate
terraform plan -out=demo.tfplan
terraform apply demo.tfplan
terraform output
```

## Expected result
A private repository with a README exists under your chosen owner.

## Cleanup
Run from this same folder and review the destroy plan.

```powershell
terraform plan -destroy -out=destroy.tfplan
terraform apply destroy.tfplan
terraform state list
```

An empty state list means this state tracks no resources. Check the AWS Console for leftovers if you changed state manually. Do not delete the folder before destroy.
