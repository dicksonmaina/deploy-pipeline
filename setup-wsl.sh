#!/usr/bin/env bash
#
# WSL setup script for deploy pipeline
# Run this INSIDE WSL Ubuntu as the riziki user:
#   bash ~/workspace/deploy/setup-wsl.sh
#
# This script will:
# 1. Install Caddy
# 2. Set up the webhook listener
# 3. Configure systemd service
# 4. Start everything

set -e

echo "=== WSL Deploy Pipeline Setup ==="
echo ""

# Check if running on WSL
if ! grep -qi microsoft /proc/version; then
    echo "Error: This script must run inside WSL Ubuntu"
    exit 1
fi

# Install dependencies
echo "[1/5] Installing dependencies..."
sudo apt update
sudo apt install -y caddy rsync python3 python3-pip python3-venv git

# Create directory structure
echo "[2/5] Creating directory structure..."
mkdir -p ~/workspace/deploy
mkdir -p /var/www/sites

# Copy deploy scripts (if not already there)
if [ ! -f ~/workspace/deploy/deploy.sh ]; then
    echo "Error: deploy.sh not found in ~/workspace/deploy/"
    echo "Please copy the deploy-pipeline files to ~/workspace/deploy/ first"
    exit 1
fi

chmod +x ~/workspace/deploy/deploy.sh
chmod +x ~/workspace/deploy/plugins/minify/pre_build.py 2>/dev/null || true
chmod +x ~/workspace/deploy/plugins/minify/post_deploy.py 2>/dev/null || true
chmod +x ~/workspace/deploy/plugins/notify/post_deploy.py 2>/dev/null || true

# Set up webhook listener
echo "[3/5] Setting up webhook listener..."
mkdir -p ~/workspace/deploy/webhook
cd ~/workspace/deploy/webhook

python3 -m venv venv
source venv/bin/activate
pip install flask gunicorn

# Create systemd service for webhook listener
echo "[4/5] Creating systemd service..."
sudo tee /etc/systemd/system/deploy-webhook.service > /dev/null << 'EOF'
[Unit]
Description=Deploy Webhook Listener
After=network.target

[Service]
Type=notify
User=riziki
WorkingDirectory=/home/riziki/workspace/deploy/webhook
Environment="PATH=/home/riziki/workspace/deploy/webhook/venv/bin:/usr/bin:/bin"
ExecStart=/home/riziki/workspace/deploy/webhook/venv/bin/gunicorn --bind 0.0.0.0:5050 --workers 2 github_deploy_hook:app
Restart=always
RestartSec=5

[Install]
WantedBy=multi-user.target
EOF

# Create systemd service for Caddy
echo "[5/5] Creating Caddy service..."
sudo tee /etc/systemd/system/caddy-deploy.service > /dev/null << 'EOF'
[Unit]
Description=Caddy Deploy Server
After=network.target

[Service]
Type=notify
User=root
ExecStart=/usr/bin/caddy run --config /home/riziki/workspace/deploy/Caddyfile
Restart=always
RestartSec=5

[Install]
WantedBy=multi-user.target
EOF

# Reload systemd and enable services
sudo systemctl daemon-reload
sudo systemctl enable caddy-deploy
sudo systemctl enable deploy-webhook
sudo systemctl start caddy-deploy
sudo systemctl start deploy-webhook

# Wait for services to start
sleep 3

# Check status
echo ""
echo "=== Setup Complete ==="
echo ""
echo "Services:"
sudo systemctl status caddy-deploy --no-pager || true
echo ""
sudo systemctl status deploy-webhook --no-pager || true
echo ""
echo "Webhook listener: http://$(hostname -I | awk '{print $1}'):5050/health"
echo ""
echo "Next steps:"
echo "1. Get your Tailscale IP: tailscale ip -4"
echo "2. Set GITHUB_WEBHOOK_SECRET in ~/.bashrc:"
echo "   export GITHUB_WEBHOOK_SECRET=\"<random-string>\""
echo "3. Edit ~/workspace/deploy/webhook/github_deploy_hook.py and add repos to REPO_MAP"
echo "4. Add webhook in GitHub repo settings:"
echo "   URL: http://<tailscale-ip>:5050/webhook"
echo "   Secret: <same as GITHUB_WEBHOOK_SECRET>"
echo "   Event: push"
echo ""
echo "Test deploy:"
echo "  cd ~/workspace/deploy"
echo "  ./deploy.sh preview mysite"
echo "  ./deploy.sh production mysite"
