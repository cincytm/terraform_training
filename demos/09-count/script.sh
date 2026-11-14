#!/usr/bin/env bash
set -euo pipefail
cloud-init status --wait
apt-get update
DEBIAN_FRONTEND=noninteractive apt-get install -y nginx
printf '%s\n' '<h1>Hello from the Terraform classroom</h1>' > /var/www/html/index.html
systemctl enable --now nginx
