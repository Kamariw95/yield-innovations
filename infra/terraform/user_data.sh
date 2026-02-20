#!/bin/bash
set -euo pipefail

# Log everything
exec > >(tee /var/log/user_data.log) 2>&1
echo "Starting user_data.sh at $(date)"

# Environment
ENVIRONMENT="${environment}"
APP_DIR="/opt/yield-innovations"

# Wait for cloud-init to finish
cloud-init status --wait || true

# Update system
export DEBIAN_FRONTEND=noninteractive
apt-get update -y
apt-get upgrade -y -o Dpkg::Options::="--force-confold"

# Install Docker
if ! command -v docker &> /dev/null; then
    echo "Installing Docker..."
    curl -fsSL https://get.docker.com | sh
    systemctl enable docker
    systemctl start docker
fi

# Install Docker Compose plugin
if ! docker compose version &> /dev/null; then
    echo "Installing Docker Compose plugin..."
    apt-get install -y docker-compose-plugin
fi

# Install utilities
apt-get install -y \
    git \
    curl \
    ufw \
    fail2ban \
    jq \
    htop

# Configure UFW firewall
ufw --force reset
ufw default deny incoming
ufw default allow outgoing
ufw allow ssh
ufw allow http
ufw allow https
ufw --force enable

# Configure fail2ban
cat > /etc/fail2ban/jail.local << 'EOF'
[sshd]
enabled = true
port = ssh
filter = sshd
logpath = /var/log/auth.log
maxretry = 5
bantime = 3600
EOF
systemctl enable fail2ban
systemctl restart fail2ban

# Create app directory
mkdir -p "$APP_DIR"
chown -R root:root "$APP_DIR"

# Configure Docker logging (prevent disk fill)
mkdir -p /etc/docker
cat > /etc/docker/daemon.json << 'EOF'
{
  "log-driver": "json-file",
  "log-opts": {
    "max-size": "10m",
    "max-file": "3"
  }
}
EOF
systemctl restart docker

# Install DigitalOcean monitoring agent
curl -sSL https://repos.insights.digitalocean.com/install.sh | bash || true

# Create systemd service for the app
cat > /etc/systemd/system/yield-innovations.service << 'EOF'
[Unit]
Description=Yield Innovations Application
Requires=docker.service
After=docker.service

[Service]
Type=oneshot
RemainAfterExit=yes
WorkingDirectory=/opt/yield-innovations
ExecStart=/usr/bin/docker compose -f docker-compose.prod.yml up -d
ExecStop=/usr/bin/docker compose -f docker-compose.prod.yml down
TimeoutStartSec=300

[Install]
WantedBy=multi-user.target
EOF

systemctl daemon-reload
systemctl enable yield-innovations.service

echo "user_data.sh completed at $(date)"
echo "Environment: $ENVIRONMENT"
echo "Ready for deployment via GitHub Actions"
