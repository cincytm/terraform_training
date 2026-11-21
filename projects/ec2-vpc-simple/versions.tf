terraform {
  required_version = ">= 1.6, < 2.0"
  required_providers {
    aws = {
      source  = "hashicorp/aws"
      version = "~> 6.0"
    }
  }
}

# Reads your selected AWS CLI profile; no credentials in source code.
provider "aws" {
  region = "us-east-1"
  default_tags {
    tags = { Project = "ec2-vpc-simple", ManagedBy = "Terraform" }
  }
}
