terraform {
  required_version = ">= 1.6, < 2.0"
  required_providers {
    github = { source = "integrations/github", version = "~> 6.0" }
  }
}
provider "github" {} # Reads GITHUB_TOKEN and GITHUB_OWNER from the environment.
variable "repository_name" {
  type    = string
  default = "terraform-class-example"
}
resource "github_repository" "example" {
  name        = var.repository_name
  description = "Terraform classroom demo"
  visibility  = "private"
  auto_init   = true
}
output "repository_url" { value = github_repository.example.html_url }
