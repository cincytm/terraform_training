# Plans against a mock AWS provider: no account credentials or paid resources.
mock_provider "aws" {
  mock_data "aws_caller_identity" {
    defaults = { account_id = "123456789012" }
  }
  mock_data "aws_availability_zones" {
    defaults = { names = ["us-east-1a", "us-east-1b"] }
  }
  mock_resource "aws_iam_role" {
    defaults = { arn = "arn:aws:iam::123456789012:role/mock-training-role" }
  }
}

variables {
  local_public_ip_cidr = "198.51.100.25/32"
  admin_principal_arn  = "arn:aws:iam::123456789012:role/training-admin"
}

run "one_worker_and_local_access" {
  command = plan
  assert {
    condition = (
      aws_eks_node_group.single.scaling_config[0].desired_size == 1 &&
      aws_eks_node_group.single.scaling_config[0].min_size == 1 &&
      aws_eks_node_group.single.scaling_config[0].max_size == 1
    )
    error_message = "The teaching cluster must have exactly one configured worker."
  }
  assert {
    condition = (
      length(aws_subnet.public) == 2 &&
      aws_subnet.public["a"].availability_zone != aws_subnet.public["b"].availability_zone &&
      alltrue([for subnet in aws_subnet.public : subnet.map_public_ip_on_launch])
    )
    error_message = "Use two public subnets in different AZs for this no-NAT lab."
  }
  assert {
    condition = (
      aws_eks_cluster.lab.vpc_config[0].endpoint_private_access &&
      aws_eks_cluster.lab.vpc_config[0].endpoint_public_access &&
      aws_eks_cluster.lab.vpc_config[0].public_access_cidrs == toset(["198.51.100.25/32"])
    )
    error_message = "Keep private node access and restrict public API access to the laptop's /32."
  }
  assert {
    condition = (
      aws_eks_cluster.lab.access_config[0].authentication_mode == "API" &&
      !aws_eks_cluster.lab.access_config[0].bootstrap_cluster_creator_admin_permissions &&
      aws_eks_access_entry.local_admin.principal_arn == var.admin_principal_arn
    )
    error_message = "Local access must be explicit and use the chosen IAM identity."
  }
}

run "reject_public_world_access" {
  command = plan
  variables { local_public_ip_cidr = "0.0.0.0/0" }
  expect_failures = [var.local_public_ip_cidr]
}
