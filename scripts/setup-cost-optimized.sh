#!/bin/bash
# Cost-Optimized AWS Setup Script
# Installs everything on a single EC2 instance

set -e

echo "========================================="
echo "NGO Donation Platform - Cost-Optimized Setup"
echo "========================================="
echo ""

# Colors
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m'

# Check if running on Ubuntu
if [ ! -f /etc/lsb-release ]; then
    echo "Error: This script is designed for Ubuntu"
    exit 1
fi

echo -e "${GREEN}Step 1: Updating system...${NC}"
sudo apt update && sudo apt upgrade -y

echo -e "${GREEN}Step 2: Installing Python 3.11...${NC}"
sudo apt install -y software-properties-common
sudo add-apt-repository -y ppa:deadsnakes/ppa
sudo apt update
sudo apt install -y python3.11 python3.11-venv python3.11-dev python3-pip build-essential

echo -e "${GREEN}Step 3: Installing PostgreSQL...${NC}"
sudo apt install -y postgresql postgresql-contrib
sudo systemctl start postgresql
sudo systemctl enable postgresql

echo -e "${GREEN}Step 4: Installing Redis...${NC}"
sudo apt install -y redis-server
sudo systemctl start redis-server
sudo systemctl enable redis-server

echo -e "${GREEN}Step 5: Installing Nginx...${NC}"
sudo apt install -y nginx
sudo systemctl start nginx
sudo systemctl enable nginx

echo -e "${GREEN}Step 6: Installing Git and other tools...${NC}"
sudo apt install -y git curl wget unzip

echo -e "${GREEN}Step 7: Installing Certbot for SSL...${NC}"
sudo apt install -y certbot python3-certbot-nginx

echo ""
echo -e "${GREEN}✓ Installation complete!${NC}"
echo ""
echo "Next steps:"
echo "1. Configure PostgreSQL database"
echo "2. Clone your application repository"
echo "3. Set up systemd service"
echo "4. Configure Nginx"
echo "5. Get SSL certificate"
echo ""
echo "Run: ./configure-services.sh"
