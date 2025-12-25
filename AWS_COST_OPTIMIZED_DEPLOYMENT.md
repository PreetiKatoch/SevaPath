# AWS Cost-Optimized Deployment Guide

## Overview

This guide provides the most cost-effective AWS deployment strategy for low-traffic applications, optimizing for minimal initial and recurring costs.

---

## Cost Comparison: Standard vs Optimized

### Standard Setup (From Previous Guides)
- **Frontend:** S3 + CloudFront: $10-25/month
- **Backend:** ECS Fargate: $25-100/month
- **Database:** RDS PostgreSQL: $15-30/month
- **Cache:** ElastiCache Redis: $12-25/month
- **Load Balancer:** ALB: $20/month
- **Total: $82-200/month**

### Cost-Optimized Setup (Recommended for Low Traffic)
- **Frontend:** S3 + CloudFront: $1-5/month
- **Backend:** Single EC2 t3.micro: $8-10/month
- **Database:** Same EC2 (PostgreSQL): $0
- **Cache:** Same EC2 (Redis): $0
- **Load Balancer:** None (use EC2 public IP): $0
- **Total: $9-15/month** 💰

**Savings: ~85% reduction ($73-185/month saved)**

---

## Recommended: Ultra-Low-Cost Architecture

### Architecture Diagram

```
┌─────────────────────────────────────────┐
│  CloudFront CDN (Free tier eligible)    │
│  - Caches React static files            │
│  - 1TB data transfer/month free         │
└─────────────────────────────────────────┘
              ↓
┌─────────────────────────────────────────┐
│  S3 Bucket (React Build)                 │
│  - ~$0.50-2/month for storage            │
│  - Free tier: 5GB storage                │
└─────────────────────────────────────────┘

              ↓ API Calls (HTTPS)

┌─────────────────────────────────────────┐
│  Single EC2 t3.micro Instance            │
│  - $8.35/month (730 hours)               │
│  - OR t4g.micro: $6.53/month (ARM)       │
│  - Free tier: 750 hours/month (1 year)   │
│                                          │
│  Running on same instance:               │
│  ├── FastAPI (Port 8000)                 │
│  ├── PostgreSQL (Port 5432)              │
│  ├── Redis (Port 6379)                   │
│  └── Nginx (Port 80/443)                 │
└─────────────────────────────────────────┘
```

---

## Phase 1: Free Tier Maximization (First Year)

### AWS Free Tier Benefits (12 months)

**EC2:**
- 750 hours/month of t2.micro or t3.micro
- Enough for 1 instance running 24/7
- **Savings: $8-10/month**

**S3:**
- 5 GB storage
- 20,000 GET requests
- 2,000 PUT requests
- **Savings: $1-2/month**

**CloudFront:**
- 1 TB data transfer out
- 10,000,000 HTTP/HTTPS requests
- **Savings: $5-10/month**

**Data Transfer:**
- 100 GB outbound per month
- **Savings: $9/month**

**Total First Year Cost: ~$0-5/month** (mostly data transfer overages)

---

## Detailed Setup: Single EC2 Instance

### Step 1: Launch EC2 Instance

**Instance Configuration:**
- **Type:** t3.micro (2 vCPU, 1 GB RAM) or t4g.micro (ARM, cheaper)
- **OS:** Ubuntu 22.04 LTS (free)
- **Storage:** 20 GB gp3 (free tier: 30 GB)
- **Network:** Default VPC, Auto-assign public IP

**Launch via AWS CLI:**

```bash
# Create security group
aws ec2 create-security-group \
    --group-name ngo-donation-sg \
    --description "NGO Donation Platform Security Group"

# Get security group ID
SG_ID=$(aws ec2 describe-security-groups \
    --group-names ngo-donation-sg \
    --query 'SecurityGroups[0].GroupId' \
    --output text)

# Allow SSH (your IP only)
aws ec2 authorize-security-group-ingress \
    --group-id $SG_ID \
    --protocol tcp \
    --port 22 \
    --cidr YOUR_IP/32

# Allow HTTP
aws ec2 authorize-security-group-ingress \
    --group-id $SG_ID \
    --protocol tcp \
    --port 80 \
    --cidr 0.0.0.0/0

# Allow HTTPS
aws ec2 authorize-security-group-ingress \
    --group-id $SG_ID \
    --protocol tcp \
    --port 443 \
    --cidr 0.0.0.0/0

# Launch instance
aws ec2 run-instances \
    --image-id ami-0c55b159cbfafe1f0 \
    --instance-type t3.micro \
    --key-name your-key-pair \
    --security-group-ids $SG_ID \
    --tag-specifications 'ResourceType=instance,Tags=[{Key=Name,Value=ngo-donation}]'
```

**Or via AWS Console:**
1. Go to EC2 → Launch Instance
2. Name: ngo-donation
3. AMI: Ubuntu 22.04 LTS
4. Instance type: t3.micro
5. Key pair: Create or select existing
6. Network: Default VPC
7. Security group: Allow SSH (your IP), HTTP, HTTPS
8. Storage: 20 GB gp3
9. Launch

---

### Step 2: Install All Services on EC2

**SSH into instance:**

```bash
ssh -i your-key.pem ubuntu@YOUR_EC2_PUBLIC_IP
```

**Installation script:**

```bash
#!/bin/bash
# install-all.sh - Install everything on single EC2 instance

set -e

echo "Updating system..."
sudo apt update && sudo apt upgrade -y

# Install Python 3.11
echo "Installing Python 3.11..."
sudo apt install -y software-properties-common
sudo add-apt-repository -y ppa:deadsnakes/ppa
sudo apt install -y python3.11 python3.11-venv python3.11-dev python3-pip

# Install PostgreSQL
echo "Installing PostgreSQL..."
sudo apt install -y postgresql postgresql-contrib
sudo systemctl start postgresql
sudo systemctl enable postgresql

# Install Redis
echo "Installing Redis..."
sudo apt install -y redis-server
sudo systemctl start redis-server
sudo systemctl enable redis-server

# Install Nginx
echo "Installing Nginx..."
sudo apt install -y nginx
sudo systemctl start nginx
sudo systemctl enable nginx

# Install Git
sudo apt install -y git

# Install Docker (optional, for future use)
# sudo apt install -y docker.io
# sudo systemctl start docker
# sudo systemctl enable docker

echo "Installation complete!"
```

**Run installation:**

```bash
chmod +x install-all.sh
./install-all.sh
```

---

### Step 3: Configure PostgreSQL

```bash
# Switch to postgres user
sudo -u postgres psql

# Create database and user
CREATE DATABASE ngo_donation_platform;
CREATE USER ngo_user WITH PASSWORD 'your_secure_password';
GRANT ALL PRIVILEGES ON DATABASE ngo_donation_platform TO ngo_user;
\q

# Configure PostgreSQL to accept connections
sudo nano /etc/postgresql/14/main/postgresql.conf
# Change: listen_addresses = 'localhost'

sudo nano /etc/postgresql/14/main/pg_hba.conf
# Add: local   all   ngo_user   md5

# Restart PostgreSQL
sudo systemctl restart postgresql
```

---

### Step 4: Deploy Backend Application

```bash
# Clone repository
cd /home/ubuntu
git clone https://github.com/your-org/ngo-backend.git
cd ngo-backend

# Create virtual environment
python3.11 -m venv venv
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Create .env file
cat > .env << EOF
DATABASE_URL=postgresql://ngo_user:your_secure_password@localhost:5432/ngo_donation_platform
REDIS_URL=redis://localhost:6379/0
SECRET_KEY=$(openssl rand -hex 32)
ENCRYPTION_KEY=$(python -c "from cryptography.fernet import Fernet; print(Fernet.generate_key().decode())")
DEBUG=False
ALLOWED_ORIGINS=https://yourfrontend.com
EOF

# Run migrations
alembic upgrade head

# Test application
uvicorn src.main:app --host 0.0.0.0 --port 8000
```

---

### Step 5: Configure Systemd Service

**Create service file:**

```bash
sudo nano /etc/systemd/system/ngo-backend.service
```

**Content:**

```ini
[Unit]
Description=NGO Donation Platform Backend
After=network.target postgresql.service redis.service

[Service]
Type=simple
User=ubuntu
WorkingDirectory=/home/ubuntu/ngo-backend
Environment="PATH=/home/ubuntu/ngo-backend/venv/bin"
ExecStart=/home/ubuntu/ngo-backend/venv/bin/uvicorn src.main:app --host 127.0.0.1 --port 8000 --workers 2
Restart=always
RestartSec=10

[Install]
WantedBy=multi-user.target
```

**Enable and start service:**

```bash
sudo systemctl daemon-reload
sudo systemctl enable ngo-backend
sudo systemctl start ngo-backend
sudo systemctl status ngo-backend
```

---

### Step 6: Configure Nginx as Reverse Proxy

**Create Nginx configuration:**

```bash
sudo nano /etc/nginx/sites-available/ngo-donation
```

**Content:**

```nginx
server {
    listen 80;
    server_name api.yourngodomain.com;

    # Redirect HTTP to HTTPS
    return 301 https://$server_name$request_uri;
}

server {
    listen 443 ssl http2;
    server_name api.yourngodomain.com;

    # SSL certificates (we'll add these later)
    ssl_certificate /etc/letsencrypt/live/api.yourngodomain.com/fullchain.pem;
    ssl_certificate_key /etc/letsencrypt/live/api.yourngodomain.com/privkey.pem;

    # Security headers
    add_header X-Frame-Options "SAMEORIGIN" always;
    add_header X-Content-Type-Options "nosniff" always;
    add_header X-XSS-Protection "1; mode=block" always;

    # Proxy to FastAPI
    location / {
        proxy_pass http://127.0.0.1:8000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }

    # Health check endpoint
    location /health {
        proxy_pass http://127.0.0.1:8000/health;
        access_log off;
    }
}
```

**Enable site:**

```bash
sudo ln -s /etc/nginx/sites-available/ngo-donation /etc/nginx/sites-enabled/
sudo nginx -t
sudo systemctl reload nginx
```

---

### Step 7: Install SSL Certificate (Free with Let's Encrypt)

```bash
# Install Certbot
sudo apt install -y certbot python3-certbot-nginx

# Get certificate
sudo certbot --nginx -d api.yourngodomain.com

# Auto-renewal is configured automatically
sudo certbot renew --dry-run
```

---

### Step 8: Deploy Frontend to S3

**Same as before, but optimize for cost:**

```bash
# Build frontend
cd ngo-frontend
npm run build

# Create S3 bucket
aws s3 mb s3://ngo-frontend-prod

# Upload with aggressive caching
aws s3 sync build/ s3://ngo-frontend-prod \
    --delete \
    --cache-control "public, max-age=31536000, immutable" \
    --exclude "index.html" \
    --exclude "*.html"

# Upload HTML with no-cache
aws s3 sync build/ s3://ngo-frontend-prod \
    --cache-control "no-cache, no-store, must-revalidate" \
    --exclude "*" \
    --include "*.html"
```

**Configure CloudFront (Free Tier):**
- Origin: S3 bucket
- Price class: Use Only North America and Europe (cheaper)
- Compress objects automatically: Yes
- Cache policy: CachingOptimized

---

## Cost Breakdown: Optimized Setup

### Monthly Costs (After Free Tier)

**EC2 t3.micro:**
- Instance: $8.35/month (730 hours × $0.0114/hour)
- Storage (20 GB gp3): $1.60/month
- **Subtotal: $9.95/month**

**S3:**
- Storage (1 GB): $0.023/month
- Requests (10,000): $0.05/month
- **Subtotal: $0.08/month**

**CloudFront:**
- Data transfer (10 GB): $0.85/month
- Requests (100,000): $0.01/month
- **Subtotal: $0.86/month**

**Data Transfer:**
- Outbound (5 GB): $0.45/month
- **Subtotal: $0.45/month**

**Route 53:**
- Hosted zone: $0.50/month
- Queries (1M): $0.40/month
- **Subtotal: $0.90/month**

**Total: ~$12.24/month**

### First Year (With Free Tier)

**Months 1-12:**
- EC2: $0 (free tier)
- S3: $0 (free tier)
- CloudFront: $0 (free tier)
- Data Transfer: $0-2/month (overages)
- Route 53: $0.90/month
- **Total: $0.90-2.90/month**

**Annual Cost (Year 1): $11-35/year**

---

## Further Cost Optimizations

### 1. Use ARM-based Instance (t4g.micro)

**Savings: 20% cheaper**

```bash
# t4g.micro pricing
# $6.53/month vs $8.35/month for t3.micro
# Savings: $1.82/month ($21.84/year)
```

**Note:** Requires ARM-compatible Docker images

### 2. Use Reserved Instances (After Free Tier)

**Savings: 30-40% for 1-year commitment**

```bash
# t3.micro Reserved Instance (1 year, no upfront)
# $5.84/month vs $8.35/month
# Savings: $2.51/month ($30.12/year)
```

### 3. Use Spot Instances (For Non-Critical)

**Savings: 70-90% but can be interrupted**

```bash
# t3.micro Spot Instance
# ~$2.50/month vs $8.35/month
# Savings: $5.85/month ($70.20/year)
```

**Not recommended for production database**

### 4. Optimize S3 Storage Class

```bash
# Use S3 Intelligent-Tiering
# Automatically moves objects to cheaper tiers
# Savings: 30-50% on storage costs
```

### 5. Reduce CloudFront Price Class

```bash
# Use "North America and Europe" only
# Instead of "All Edge Locations"
# Savings: ~25% on data transfer
```

### 6. Use AWS Lightsail (Alternative)

**Lightsail $5/month plan:**
- 1 GB RAM, 1 vCPU
- 40 GB SSD
- 2 TB data transfer
- Static IP included

**Lightsail $10/month plan:**
- 2 GB RAM, 1 vCPU
- 60 GB SSD
- 3 TB data transfer

**Pros:**
- Predictable pricing
- Includes data transfer
- Simple management

**Cons:**
- Less flexible than EC2
- Limited scaling options

---

## Scaling Strategy (When Traffic Grows)

### Phase 1: Single EC2 (Current)
**Cost: $12/month**
**Handles: ~1,000 users/day**

### Phase 2: Separate Database
**Cost: $27/month**
- EC2: $10/month
- RDS t4g.micro: $15/month
- S3 + CloudFront: $2/month
**Handles: ~5,000 users/day**

### Phase 3: Add Load Balancer
**Cost: $47/month**
- 2× EC2: $20/month
- RDS: $15/month
- ALB: $10/month
- S3 + CloudFront: $2/month
**Handles: ~20,000 users/day**

### Phase 4: Full Production Setup
**Cost: $100-200/month**
- ECS Fargate: $50/month
- RDS: $30/month
- ElastiCache: $15/month
- ALB: $20/month
- S3 + CloudFront: $5/month
**Handles: 100,000+ users/day**

---

## Monitoring & Alerts (Free)

### CloudWatch Free Tier
- 10 custom metrics
- 10 alarms
- 1 million API requests
- 5 GB log ingestion

**Set up cost alerts:**

```bash
# Create billing alarm
aws cloudwatch put-metric-alarm \
    --alarm-name monthly-cost-alert \
    --alarm-description "Alert when monthly cost exceeds $15" \
    --metric-name EstimatedCharges \
    --namespace AWS/Billing \
    --statistic Maximum \
    --period 21600 \
    --evaluation-periods 1 \
    --threshold 15 \
    --comparison-operator GreaterThanThreshold
```

---

## Backup Strategy (Low Cost)

### Database Backups

**Option 1: pg_dump to S3 (Cheapest)**

```bash
# Daily backup script
#!/bin/bash
DATE=$(date +%Y%m%d)
pg_dump -U ngo_user ngo_donation_platform | gzip > /tmp/backup_$DATE.sql.gz
aws s3 cp /tmp/backup_$DATE.sql.gz s3://ngo-backups/db/backup_$DATE.sql.gz
rm /tmp/backup_$DATE.sql.gz

# Keep only last 7 days
aws s3 ls s3://ngo-backups/db/ | while read -r line; do
    createDate=$(echo $line | awk {'print $1" "$2'})
    createDate=$(date -d "$createDate" +%s)
    olderThan=$(date -d "7 days ago" +%s)
    if [[ $createDate -lt $olderThan ]]; then
        fileName=$(echo $line | awk {'print $4'})
        aws s3 rm s3://ngo-backups/db/$fileName
    fi
done
```

**Cost: ~$0.10/month** (for 7 days of backups)

**Option 2: EBS Snapshots**

```bash
# Create snapshot
aws ec2 create-snapshot \
    --volume-id vol-xxxxx \
    --description "Daily backup"

# Cost: $0.05/GB/month
# 20 GB = $1/month
```

---

## Deployment Scripts

### Auto-Deploy Script

```bash
#!/bin/bash
# deploy-cost-optimized.sh

set -e

echo "Deploying to cost-optimized EC2 setup..."

# SSH into EC2
ssh -i your-key.pem ubuntu@YOUR_EC2_IP << 'EOF'
    cd /home/ubuntu/ngo-backend
    git pull origin main
    source venv/bin/activate
    pip install -r requirements.txt
    alembic upgrade head
    sudo systemctl restart ngo-backend
    echo "Backend deployed successfully!"
EOF

# Deploy frontend
cd ngo-frontend
npm run build
aws s3 sync build/ s3://ngo-frontend-prod --delete
aws cloudfront create-invalidation --distribution-id YOUR_ID --paths "/*"

echo "Deployment complete!"
```

---

## Cost Comparison Summary

| Setup | Monthly Cost | Annual Cost | Best For |
|-------|-------------|-------------|----------|
| **Single EC2 (Free Tier)** | $1-3 | $12-36 | First year, MVP |
| **Single EC2 (After Free Tier)** | $12-15 | $144-180 | Low traffic |
| **EC2 + RDS** | $25-30 | $300-360 | Growing traffic |
| **Full Production (ECS)** | $100-200 | $1,200-2,400 | High traffic |

---

## Recommended Path

### Year 1: Ultra-Low-Cost
- Use free tier maximally
- Single EC2 instance
- **Cost: $1-3/month**

### Year 2: Optimize for Growth
- Move to t4g.micro (ARM)
- Add Reserved Instance
- **Cost: $8-10/month**

### Year 3: Scale as Needed
- Separate database when needed
- Add load balancer when traffic grows
- **Cost: Scales with usage**

---

## Quick Start Commands

```bash
# 1. Launch EC2 instance
aws ec2 run-instances --instance-type t3.micro ...

# 2. SSH and install
ssh -i key.pem ubuntu@EC2_IP
./install-all.sh

# 3. Deploy backend
git clone repo && cd repo
./deploy-backend.sh

# 4. Deploy frontend
./deploy-frontend.sh

# 5. Configure DNS
# Point api.yourdomain.com to EC2 IP
```

---

## Next Steps

1. **Start with free tier** - Maximize 12 months of free usage
2. **Monitor costs** - Set up billing alerts
3. **Optimize gradually** - Move to ARM, Reserved Instances
4. **Scale when needed** - Separate services as traffic grows

**Estimated savings: $70-185/month compared to full production setup**
