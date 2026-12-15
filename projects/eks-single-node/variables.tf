variable "cluster_name" {
  description = "Name of this disposable training cluster."
  type        = string
  default     = "classroom-eks"
  validation {
    condition     = can(regex("^[A-Za-z][A-Za-z0-9-]{0,39}$", var.cluster_name))
    error_message = "Use 1-40 characters, starting with a letter; letters, numbers and hyphens only."
  }
}

variable "kubernetes_version" {
  description = "EKS standard-support version. Check regional availability before applying."
  type        = string
  default     = "1.37"
}

variable "local_public_ip_cidr" {
  description = "YOUR laptop/network public IPv4 followed by /32; permits API access only from this IP."
  type        = string
  validation {
    condition = (
      can(cidrnetmask(var.local_public_ip_cidr)) &&
      can(regex("/32$", var.local_public_ip_cidr)) &&
      !contains(["0.0.0.0/32", "203.0.113.10/32"], var.local_public_ip_cidr)
    )
    error_message = "Enter your real public IPv4/32, not 0.0.0.0/0 or the documentation example."
  }
}

variable "admin_principal_arn" {
  description = "Existing IAM user or role ARN used by your LOCAL AWS profile. Never an STS assumed-role session ARN."
  type        = string
  validation {
    condition     = can(regex("^arn:aws:iam::[0-9]{12}:(user|role)/.+$", var.admin_principal_arn))
    error_message = "Use arn:aws:iam::<account>:user/<name> or role/<path/name>, not arn:aws:sts::...:assumed-role/... ."
  }
}

variable "node_instance_type" {
  description = "One small x86 worker. t3.small gives 2 GiB for system pods plus a small demo; not a free-tier promise."
  type        = string
  default     = "t3.medium"
}
