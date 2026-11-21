#!/usr/bin/env bash
set -euo pipefail

# The Elastic IP is associated AFTER EC2 starts. Wait for that association and
# internet connectivity before attempting package installation.
for attempt in $(seq 1 60); do
  if apt-get update && DEBIAN_FRONTEND=noninteractive apt-get install -y nginx; then
    printf '%s\n' '<h1>Hello from the Terraform VPC project</h1>' > /var/www/html/index.html
    systemctl enable --now nginx
    exit 0
  fi
  sleep 10
done

echo "Nginx installation failed after repeated attempts; inspect networking and apt logs." >&2
exit 1
