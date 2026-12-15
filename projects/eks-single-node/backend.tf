terraform {
  backend "s3" {
    bucket       = "cincytm-terraform-state-869483685456"
    key          = "eks-single-node/terraform.tfstate"
    region       = "us-east-1"
    encrypt      = true
    use_lockfile = true
  }
}