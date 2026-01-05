#!/bin/bash
# Setup script for LCD System Stats systemd service

echo "Setting up LCD System Stats systemd service..."

# Install the service file
sudo mv /tmp/lcd-system-stats.service /etc/systemd/system/lcd-system-stats.service
sudo chmod 644 /etc/systemd/system/lcd-system-stats.service

# Reload systemd daemon
sudo systemctl daemon-reload

# Enable the service to start on boot
sudo systemctl enable lcd-system-stats.service

# Start the service
sudo systemctl start lcd-system-stats.service

# Check status
echo ""
echo "Service setup complete! Checking status..."
sudo systemctl status lcd-system-stats.service

echo ""
echo "Useful commands:"
echo "  sudo systemctl status lcd-system-stats   # Check service status"
echo "  sudo systemctl stop lcd-system-stats     # Stop the service"
echo "  sudo systemctl start lcd-system-stats    # Start the service"
echo "  sudo systemctl restart lcd-system-stats  # Restart the service"
echo "  sudo systemctl disable lcd-system-stats  # Disable auto-start on boot"
echo "  journalctl -u lcd-system-stats -f        # View live logs"
