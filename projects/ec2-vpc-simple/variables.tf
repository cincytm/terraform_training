variable "ssh_cidr" {
  description = "Your real public IPv4 address followed by /32."
  type        = string
  validation {
    condition = (
      can(cidrnetmask(var.ssh_cidr)) &&
      can(regex("/32$", var.ssh_cidr)) &&
      !contains(["203.0.113.10/32", "0.0.0.0/32"], var.ssh_cidr)
    )
    error_message = "Replace the example with your own public IPv4/32."
  }
}

variable "key_pair_name" {
  description = "Name of an existing EC2 key pair in us-east-1. Keep its matching private PEM locally."
  type        = string
  default     = "terraform_key_pair"
}

variable "private_key_path" {
  description = "Matching local PEM path, used only to print the SSH command; never uploaded."
  type        = string
  default     = "~/.ssh/kubernetes.pem"
}

variable "instance_type" {
  description = "Small x86 instance type; check account eligibility and cost before applying."
  type        = string
  default     = "t3.micro"
}

variable "ami_id" {
  description = "Optional verified Ubuntu x86 AMI in us-east-1; blank selects Canonical Ubuntu 24.04 through SSM."
  type        = string
  default     = ""
}
