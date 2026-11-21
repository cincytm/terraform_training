# Simple EC2 + VPC + Elastic IP project

This is a corrected, standalone version of the VPC project pasted in class. It is an EC2 web-server project, not an EKS/Kubernetes cluster. The region is North Virginia (`us-east-1`).

```text
Your browser -- HTTP 80 ------------------------+
Your laptop -- SSH 22, only your public IP/32 ---+
                                               v
Internet Gateway -> public route -> Elastic IP
VPC 10.0.0.0/16
  Subnet 10.0.1.0/24 in us-east-1b
    Security group -> ENI 10.0.1.10 -> Ubuntu EC2 -> Nginx
```

The Internet Gateway provides internet connectivity; the subnet route table sends internet-bound traffic to it. The Elastic IP maps a public address to the ENI's private address. The security group controls which connections can enter. The existing AWS key pair supplies the public SSH key at launch; its matching private PEM stays on your laptop.

## What was corrected

- Removed pasted backslashes and HTML `&#x20;` entities; these are not Terraform syntax.
- Kept AWS API credentials outside the code; the provider reads your AWS CLI profile.
- Used the course's AWS provider major version 6 and `domain = "vpc"` for the Elastic IP instead of the older `vpc = true` argument.
- Removed IPv6 routes/rules because the VPC and subnet have no IPv6 CIDR allocation.
- Restricted SSH to your own public IPv4/32. HTTP 80 remains public for this demonstration.
- Removed the HTTPS rule: installing Nginx alone does not configure certificates or an HTTPS listener.
- Used direct references instead of interpolation-only strings.
- Replaced the old hard-coded AMI with Canonical's regional Ubuntu 24.04 SSM parameter, with an optional verified AMI override. A later image change can cause replacement, so inspect plans or pin ami_id for a class session.
- Let the primary ENI determine the instance's subnet, security group and availability zone; there is no duplicate instance AZ setting.
- Ordered Elastic IP attachment after the interface attaches to EC2. Boot installation retries because the instance starts before its Elastic IP is associated.

## 1. Prepare your account and key

Use an existing non-root training profile with EC2/VPC/key-pair permissions and `ssm:GetParameter` for Canonical's public AMI parameter when using automatic image selection. An explicit ami_id skips that lookup.

```powershell
$env:AWS_PROFILE = "terraform-class"
# For SSO profiles, refresh your session:
aws sso login --profile terraform-class
aws sts get-caller-identity
```

For access-key profiles use `aws configure --profile terraform-class` privately instead of the SSO command. Never put API credentials into Terraform files. In Bash, use `export AWS_PROFILE=terraform-class`.

In the EC2 Console, select **us-east-1 → Key Pairs**. If you already have `kubernetes` and its matching PEM, use it. Otherwise create a new RSA/.pem key pair and download the private file once. Keep it outside this repository and set key_pair_name/private_key_path to match. This project reads the existing key pair; it does not create or delete it. Lost private keys cannot be downloaded again.

## 2. Fill in your inputs

From `latest`:

```powershell
Set-Location projects/ec2-vpc-simple
Copy-Item terraform.tfvars.example terraform.tfvars
```

Edit terraform.tfvars:

- Replace ssh_cidr with your current real **public IPv4/32**, not a private 192.168.x.x address. The documentation example is deliberately rejected.
- Confirm the key pair name exists in us-east-1 and the private_key_path points to the matching file.
- For Windows paths use forward slashes, such as `C:/Users/YourName/.ssh/kubernetes.pem`.

Restrict PEM permissions: on Linux/macOS use `chmod 600 ~/.ssh/kubernetes.pem`; on Windows restrict the file's Security permissions to your own account. The private file is never read by this project; its path is used only in the printed SSH command.

## 3. Review and create

```powershell
terraform init
terraform fmt
terraform validate
terraform plan -out=demo.tfplan
# Review the changes, then:
terraform apply demo.tfplan
terraform output
```

AWS charges can apply to compute, EBS, public IPv4 and data transfer; this is not a guaranteed free-tier project. Check your account's credits and current pricing. Terraform apply does not wait for Nginx/cloud-init to finish.

## 4. Connect from your local computer

Run the displayed ssh_command, or replace the example values below:

```powershell
ssh -i "C:/Users/YourName/.ssh/kubernetes.pem" ubuntu@YOUR_ELASTIC_IP
```

Verify the initial SSH host fingerprint using trusted EC2 information before accepting it. On the Ubuntu instance, wait for installation and verify the service:

```bash
sudo cloud-init status --wait
sudo systemctl status nginx --no-pager
curl http://localhost
```

Open the website_url output in your laptop browser using **http://**, not https://. You should see “Hello from the Terraform VPC project”.

## 5. Troubleshoot

| Symptom | Check |
| --- | --- |
| Key pair not found | The key must exist in us-east-1 under the exact name. |
| SSH timeout | Use the Elastic IP output; check your current public /32, port 22, Internet Gateway route and local firewall/VPN. |
| Permission denied (publickey) | Use ubuntu and the private PEM matching the instance's AWS key pair. |
| Website not ready | Wait for cloud-init. Check sudo tail -n 100 /var/log/cloud-init-output.log and Nginx status. |
| User-data failed during boot | Fix routing/package access, then retry the script deliberately over SSH or review a replacement plan; user-data does not automatically rerun on every apply. |
| AMI or capacity error | Use an available Ubuntu x86 AMI and supported instance type; check regional quotas and us-east-1b capacity. |

## 6. Destroy after the demo

```powershell
terraform plan -destroy -out=destroy.tfplan
terraform apply destroy.tfplan
terraform state list
```

The state list should be empty. Terraform removes its EC2, EBS root disk, Elastic IP and network resources. The pre-existing key pair and your private PEM are retained. Do not delete state before cleanup. Files containing state, plans, PEMs and personal tfvars are already ignored by the parent Git repository.

## Reference and verification

- [AWS provider Elastic IP reference](https://registry.terraform.io/providers/hashicorp/aws/latest/docs/resources/eip)
- [AWS provider EC2 instance reference](https://registry.terraform.io/providers/hashicorp/aws/latest/docs/resources/instance)
- [Validation report](VALIDATION.md)

For the existing visual classroom walkthrough of this architecture, open [demo 10 in the course guide](../../index.html#10-vpc-project).
