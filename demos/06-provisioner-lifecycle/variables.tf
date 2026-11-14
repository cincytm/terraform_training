variable "region" {
  description = "AWS region used for every resource in this lab."
  type        = string
  default     = "us-east-1"
}
variable "lab_name" {
  description = "Unique name for this lab's resources."
  type        = string
  default     = "06-provisioner-lifecycle"
}
variable "ssh_cidr" {
  description = "Your current public IPv4 address followed by /32."
  type        = string
  validation {
    condition     = can(cidrnetmask(var.ssh_cidr)) && can(regex("/32$", var.ssh_cidr))
    error_message = "Use your own public IPv4 /32, for example 203.0.113.10/32."
  }
}
variable "public_key_path" {
  description = "Path to the PUBLIC .pub file, never the private PEM file."
  type        = string
  default     = "~/.ssh/terraform-class.pem.pub"
}
variable "private_key_path" {
  description = "Private PEM path on this computer; only provisioner demos read it."
  type        = string
  default     = "~/.ssh/terraform-class.pem"
}
variable "instance_type" {
  description = "Small x86 instance type; check pricing and regional availability."
  type        = string
  default     = "t3.micro"
}
variable "ami_id" {
  description = "Optional Ubuntu x86 AMI override in this region. Empty uses Canonical SSM."
  type        = string
  default     = ""
}
