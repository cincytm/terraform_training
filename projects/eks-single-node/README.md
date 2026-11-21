# Simple EKS project: one worker in North Virginia

Open [guide.html](guide.html) for the visual walkthrough. This folder is an independent Terraform project inside the existing `latest` Git repository. It does not use the EC2 classroom module.

Open [architecture.html](architecture.html) for the separate architecture plan: interactive SVG blueprint, traffic paths, IAM trust boundaries, subnet/address plan, resource ownership, creation order, design decisions and acceptance/cleanup checks.

The HTML guide explains every resource's purpose, important settings, dependencies and Console/kubectl verification. It covers all 15 Terraform resource blocks (20 explicitly managed instances after for_each), three data-source blocks, local values, inputs/outputs, AWS-managed underlying objects and the application YAML. It includes an AWS connection diagram, creation order, searchable resource explanations, expandable exact source code and a print/save-PDF button.

After editing Terraform files or this README, rebuild the guide with `python tools/build_guide.py` from this project folder. The builder rejects undocumented added/removed resource blocks so explanations cannot silently lose coverage.

## Cost first: EKS is not guaranteed free-tier

As checked on 21 November 2026, EKS standard-support control plane pricing is **$0.10/hour** (about **$73 for 730 hours**) before the worker EC2 instance, its 20 GiB EBS root volume, public IPv4, data transfer, taxes and any other resources. Eligible AWS credits may offset bills; check your account plan and credit eligibility. Do not assume a free EC2 allowance pays the EKS control-plane fee.

This lab avoids NAT Gateways and load balancers. It uses one On-Demand `t3.small` (2 GiB) for enough room for Kubernetes system pods and a tiny application. It is not labelled free-tier. Burst CPU credits may also affect EC2 charges. Spot is omitted to keep the first lab predictable.

One node means **one EC2 worker in steady state**, not one control-plane server. AWS manages a highly available control plane. There is no application high availability with one worker; updates/replacements can temporarily create extra instances. Destroy when finished; scaling workers down does not stop the EKS cluster fee. If a zero AWS bill is mandatory, use local kind/minikube instead of EKS.

## What Terraform creates

```text
Local laptop: AWS profile + kubectl
          | HTTPS 443, only YOUR public IP/32
          v
AWS-managed EKS API/control plane (Kubernetes 1.37)
          | private endpoint and cluster security group
          v
VPC 10.60.0.0/16, DNS enabled
  +-- Public subnet A: 10.60.1.0/24, first eligible AZ
  +-- Public subnet B: 10.60.2.0/24, second eligible AZ
       One managed node group spanning these subnets
       Exactly one desired worker; it lands in ONE subnet
       Amazon Linux 2023 + t3.small + 20 GiB root disk
  +-- Route table: 0.0.0.0/0 -> Internet Gateway
       Worker public IPv4 -> ECR/package internet access
```

EKS needs at least two subnets in different availability zones even with one worker. The project selects two available standard AZs, excluding the unsupported physical zone ID `use1-az3` (AZ letter names vary by account). These are public subnets to avoid the hourly NAT Gateway fee. The node uses the private API endpoint, so its public IP does not need to be added to the laptop allowlist. EKS manages the cluster security group; this project adds no inbound SSH, NodePort or public app rules. No PEM key is required. For a production design, use private worker subnets and deliberate egress, workload IAM, auditing and multiple workers.

## 1. Tools and AWS access

Install Terraform 1.6+ within major 1, current AWS CLI v2, and kubectl matching the cluster minor version (1.37), or within one minor version. Official install links are below. Use an existing non-root training profile, preferably SSO.

```powershell
terraform version
aws --version
kubectl version --client
$env:AWS_PROFILE = "terraform-class"
# For an SSO profile:
aws sso login --profile terraform-class
aws sts get-caller-identity
```

Bash equivalent: `export AWS_PROFILE=terraform-class`; the remaining aws/terraform/kubectl commands are the same. If using access-key authentication instead of SSO, configure it privately with `aws configure --profile terraform-class`; do not add credentials to .tf files.

Your provisioning identity needs permissions to manage this VPC/network, EKS cluster/node groups/addons/access entries, IAM roles/policy attachments, required service-linked roles, and `iam:PassRole` for the cluster/node roles. Organization policies, boundaries, regional quotas and account plans can prevent creation. Let your administrator supply scoped training permissions.

Check EKS availability and standard-support versions in the requested region:

```powershell
aws eks describe-cluster-versions --region us-east-1 --query "clusterVersions[?status=='STANDARD_SUPPORT'].clusterVersion" --output table
```

The default is 1.37, listed by AWS in standard support when prepared. If it is unavailable in your account/region, choose a version shown by that command, and use matching kubectl. Do not choose an extended-support version to save money. The configuration requests STANDARD support; AWS may auto-upgrade the cluster when standard support ends. Addon versions are resolved for the chosen Kubernetes version at plan/apply time and may change on later plans.

## 2. Set two important values

From the `latest` directory:

```powershell
Set-Location projects/eks-single-node
Copy-Item terraform.tfvars.example terraform.tfvars
```

Edit `terraform.tfvars`:

1. `local_public_ip_cidr`: your laptop/network's current **public IPv4/32**. Find it from a trusted public-IP lookup or AWS Console's “My IP” helper. A home private address such as 192.168.x.x is not correct. Replace the example; validation deliberately rejects it. If using a VPN, use that network's public egress IP.
2. `admin_principal_arn`: the existing **IAM user or IAM role** behind your local AWS profile. This grants full Kubernetes administrator access to this lab cluster. Do not use root, the new node role or a temporary STS session ARN.

For an IAM user, `aws sts get-caller-identity` returns its usable IAM user ARN. For an SSO/assumed-role profile it returns an STS ARN, such as `arn:aws:sts::<account>:assumed-role/<role>/<session>`; that cannot be put in an EKS access entry. Obtain the original IAM role ARN from IAM → Roles (including any role path). SSO role ARNs often include an `aws-reserved/sso.amazonaws.com/.../` path. Ask your administrator if you cannot see it. Do not guess or simply replace `sts` with `iam`.

For a custom role profile, `aws configure get role_arn --profile terraform-class` may show the role ARN; SSO profiles often do not have that setting. Use the same account as the cluster for this simple project. A different deployment identity is allowed, but your local connection must actually use the identity you authorize here.

The region is fixed to **us-east-1 (US East, North Virginia)** in versions.tf. No access key, secret key or private SSH key is put in variables.

## 3. Create the cluster

```powershell
terraform init
terraform fmt -check
terraform validate
terraform plan -out=eks.tfplan
# Read the plan and its costs before this next command:
terraform apply eks.tfplan
terraform output
```

Allow roughly 15–30 minutes, sometimes longer. Terraform creates network and IAM roles, the EKS control plane, CNI/kube-proxy addons, the one-node managed group, CoreDNS, and your local IAM access entry/policy. The node role carries CNI permissions for this small lab; in production, separate CNI permissions using a workload identity.

The public API accepts only your /32. IAM access is also required: network access alone is not enough. The IAM roles on the cluster and node have different jobs from your local Kubernetes administrator.

## 4. Connect from your local computer

Stay in this folder, select the same authorized profile, then run:

```powershell
$env:AWS_PROFILE = "terraform-class"
aws sts get-caller-identity
$clusterName = terraform output -raw cluster_name
aws eks update-kubeconfig --region us-east-1 --name $clusterName --alias $clusterName
kubectl config current-context
kubectl get nodes -o wide
kubectl wait --for=condition=Ready nodes --all --timeout=300s
kubectl get pods -n kube-system
```

For Bash, set `export AWS_PROFILE=terraform-class`, then `clusterName=$(terraform output -raw cluster_name)`; the AWS command uses `--name "$clusterName" --alias "$clusterName"`.

Expected: one node is `Ready`; CNI, kube-proxy and CoreDNS become `Running`. CoreDNS may have two pods on the one node; two pods do not mean two EC2 nodes. `update-kubeconfig` writes/merges cluster settings into your home kubeconfig and selects its context. It does not download a permanent admin token: kubectl invokes AWS CLI to get temporary tokens. Keep AWS credentials/SSO sessions available on the laptop.

## 5. Test an application without a paid load balancer

```powershell
kubectl apply -f app.yaml
kubectl rollout status deployment/hello -n demo --timeout=180s
kubectl get pods,svc -n demo
kubectl port-forward -n demo service/hello 8080:80
```

Keep that terminal open and visit **http://localhost:8080**. The Nginx welcome page should appear. Ctrl+C stops forwarding. The included service is ClusterIP, not LoadBalancer: no cloud load balancer or public inbound app port is needed. The sample uses the official Nginx image's moving `stable` tag on ECR Public; for durable workloads pin a verified digest and review image updates.

## 6. Clean up and stop charges

Stop port-forward, then run in this exact project folder:

```powershell
kubectl delete -f app.yaml
terraform plan -destroy -out=destroy.tfplan
terraform apply destroy.tfplan
terraform state list
```

The state list should be empty. If you created extra LoadBalancer services, ingresses, storage/PVCs or controllers, delete them through Kubernetes and wait for AWS cleanup **before** destroying the cluster; otherwise chargeable resources can remain and block VPC deletion. Do not delete the project or state before destroy. Check the EKS, EC2, volumes and VPC consoles in us-east-1 afterwards.

Optional: remove the retired context using `kubectl config delete-context classroom-eks` (or your actual alias). Local kubeconfig cleanup is separate from AWS deletion.

## Troubleshooting

| Problem | First check |
| --- | --- |
| API timeout | Your current public IPv4 must equal local_public_ip_cidr. Update the variable and run a reviewed Terraform apply if your network changes. Local firewall/VPN must permit HTTPS 443. |
| Unauthorized / Forbidden | STS identity must match the IAM user/role in the EKS access entry. Check EKS → Access and the cluster admin policy. Refresh SSO login. Access changes can take a short time to propagate. |
| update-kubeconfig denied | Local identity needs AWS `eks:DescribeCluster` permission in addition to Kubernetes authorization. |
| Node creation failed | Check node group health, IAM attachments, EC2 quota/capacity, subnet public IP assignment and Internet Gateway route. Keep private endpoint enabled for node-to-API access. |
| Pending pod | One small worker has limited memory and pod IP slots. Check kubectl describe pod -n demo and avoid adding large apps. |
| ImagePullBackOff | Describe the pod; check the registry tag, DNS and node outbound internet access. |
| AccessDenied creating IAM/EKS | Ask the account administrator for the denied action; do not hard-code another person's keys. |
| Destroy cannot remove VPC | Remove Kubernetes-created load balancers, network interfaces or other manual attachments first. |

## Files

- `network.tf`: VPC, two public subnets, Internet Gateway and public routes.
- `iam.tf`: cluster/node roles and explicit local administrator access.
- `main.tf`: EKS control plane, managed addons and exactly one desired worker.
- `variables.tf` / `terraform.tfvars.example`: safe inputs, no credentials.
- `outputs.tf`: names, endpoint and local connection command.
- `app.yaml`: one Nginx pod with an internal service.
- `VALIDATION.md`: checks actually run and verification limits.

## Official references

- [EKS pricing](https://aws.amazon.com/eks/pricing/)
- [EKS VPC and subnet requirements](https://docs.aws.amazon.com/eks/latest/userguide/network-reqs.html)
- [EKS versions and support calendar](https://docs.aws.amazon.com/eks/latest/userguide/kubernetes-versions.html)
- [Connect local kubectl](https://docs.aws.amazon.com/eks/latest/userguide/create-kubeconfig.html)
- [EKS access entries](https://docs.aws.amazon.com/eks/latest/userguide/access-entries.html)
- [Install kubectl](https://docs.aws.amazon.com/eks/latest/userguide/install-kubectl.html)
- [Terraform installation](https://developer.hashicorp.com/terraform/install)
- [AWS CLI installation](https://docs.aws.amazon.com/cli/latest/userguide/getting-started-install.html)
