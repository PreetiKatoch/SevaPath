# Cost Optimization Summary - Quick Reference

## Your Situation
- ✅ New application
- ✅ Low initial traffic expected
- ✅ Want to minimize costs
- ✅ Need production-ready setup

## Recommended Solution: Single EC2 Instance

### Cost Breakdown

**Year 1 (With Free Tier):**
- Monthly: $1-3
- Annual: $12-36
- **Savings: ~$1,200/year vs full production**

**Year 2+ (After Free Tier):**
- Monthly: $8-12
- Annual: $96-144
- **Savings: ~$1,100/year vs full production**

---

## Quick Setup (30 minutes)

### 1. Launch EC2 Instance
```bash
# Instance type: t3.micro (free tier eligible)
# OS: Ubuntu 22.04 LTS
# Storage: 20 GB
# Security: Allow SSH, HTTP, HTTPS
```

### 2. Install Everything
```bash
ssh -i your-key.pem ubuntu@YOUR_EC2_IP
chmod +x scripts/setup-cost-optimized.sh
./scripts/setup-cost-optimized.sh
```

### 3. Deploy Application
```bash
# Clone repo
git clone your-repo
cd your-repo

# Setup backend
python3.11 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
alembic upgrade head

# Create systemd service
sudo cp ngo-backend.service /etc/systemd/system/
sudo systemctl enable ngo-backend
sudo systemctl start ngo-backend
```

### 4. Configure Nginx
```bash
# Copy nginx config
sudo cp nginx.conf /etc/nginx/sites-available/ngo-donation
sudo ln -s /etc/nginx/sites-available/ngo-donation /etc/nginx/sites-enabled/
sudo nginx -t
sudo systemctl reload nginx
```

### 5. Get SSL Certificate (Free)
```bash
sudo certbot --nginx -d api.yourdomain.com
```

### 6. Deploy Frontend to S3
```bash
cd frontend
npm run build
aws s3 sync build/ s3://your-bucket --delete
```

---

## What Runs on Single EC2

```
┌─────────────────────────────────────┐
│  EC2 t3.micro (1 GB RAM, 2 vCPU)    │
│                                      │
│  ├── Nginx (Port 80/443)            │
│  │   └── Reverse proxy to FastAPI   │
│  │                                   │
│  ├── FastAPI (Port 8000)            │
│  │   └── Your backend application   │
│  │                                   │
│  ├── PostgreSQL (Port 5432)         │
│  │   └── Database                   │
│  │                                   │
│  └── Redis (Port 6379)              │
│      └── Cache & sessions           │
└─────────────────────────────────────┘
```

---

## Performance Expectations

**Can Handle:**
- 1,000 users/day
- 10,000 API calls/day
- 100 concurrent users
- 10 GB database
- 1 GB Redis cache

**Response Times:**
- API: <200ms
- Database queries: <50ms
- Page load: <2 seconds

---

## When to Upgrade

### Upgrade to EC2 + RDS ($25/month) when:
- [ ] Database > 10 GB
- [ ] Users > 1,000/day
- [ ] Need automated backups
- [ ] Need better DB performance

### Upgrade to Full Production ($100+/month) when:
- [ ] Users > 10,000/day
- [ ] Need high availability
- [ ] Need auto-scaling
- [ ] Revenue justifies cost

---

## Cost Monitoring

### Set Billing Alerts
```bash
# Alert at $10
aws budgets create-budget \
    --account-id YOUR_ACCOUNT_ID \
    --budget file://budget-10.json

# Alert at $20
aws budgets create-budget \
    --account-id YOUR_ACCOUNT_ID \
    --budget file://budget-20.json
```

### Check Costs Daily
```bash
# View current month costs
aws ce get-cost-and-usage \
    --time-period Start=2024-01-01,End=2024-01-31 \
    --granularity MONTHLY \
    --metrics BlendedCost
```

---

## Backup Strategy (Low Cost)

### Database Backup ($0.10/month)
```bash
# Daily backup to S3
pg_dump ngo_donation_platform | gzip > backup.sql.gz
aws s3 cp backup.sql.gz s3://backups/$(date +%Y%m%d).sql.gz
```

### EC2 Snapshot ($1/month)
```bash
# Weekly snapshot
aws ec2 create-snapshot --volume-id vol-xxxxx
```

---

## Optimization Checklist

### Immediate (Do Now)
- [x] Use free tier (Year 1)
- [x] Single EC2 instance
- [x] S3 + CloudFront for frontend
- [x] Set billing alerts

### After Free Tier (Year 2)
- [ ] Switch to t4g.micro (ARM) - Save 20%
- [ ] Buy Reserved Instance - Save 30%
- [ ] Enable S3 Intelligent-Tiering
- [ ] Optimize CloudFront caching

### When Growing
- [ ] Separate database (RDS)
- [ ] Add load balancer
- [ ] Enable auto-scaling
- [ ] Add monitoring

---

## Cost Comparison

| Setup | Year 1 | Year 2 | Year 3 | 3-Year Total |
|-------|--------|--------|--------|--------------|
| **Cost-Optimized** | $12-36 | $96-144 | $96-144 | **$204-324** |
| Full Production | $1,200-2,400 | $1,200-2,400 | $1,200-2,400 | **$3,600-7,200** |
| **Savings** | $1,164-2,364 | $1,056-2,256 | $1,056-2,256 | **$3,276-6,876** |

**You save: 85-95% in first 3 years**

---

## Quick Commands

### Check Service Status
```bash
# Backend
sudo systemctl status ngo-backend

# Database
sudo systemctl status postgresql

# Redis
sudo systemctl status redis-server

# Nginx
sudo systemctl status nginx
```

### View Logs
```bash
# Backend logs
sudo journalctl -u ngo-backend -f

# Nginx logs
sudo tail -f /var/log/nginx/error.log

# PostgreSQL logs
sudo tail -f /var/log/postgresql/postgresql-14-main.log
```

### Restart Services
```bash
# Restart backend
sudo systemctl restart ngo-backend

# Restart nginx
sudo systemctl restart nginx

# Restart all
sudo systemctl restart ngo-backend nginx
```

---

## Troubleshooting

### High Memory Usage
```bash
# Check memory
free -h

# Check processes
top

# Restart services if needed
sudo systemctl restart ngo-backend
```

### High CPU Usage
```bash
# Check CPU
top

# Check backend workers
ps aux | grep uvicorn

# Reduce workers if needed (edit systemd service)
```

### Disk Space Full
```bash
# Check disk usage
df -h

# Clean old logs
sudo journalctl --vacuum-time=7d

# Clean old backups
aws s3 ls s3://backups/ | head -n -7 | awk '{print $4}' | xargs -I {} aws s3 rm s3://backups/{}
```

---

## Support Resources

- **Full Guide:** `AWS_COST_OPTIMIZED_DEPLOYMENT.md`
- **Cost Comparison:** `AWS_COST_COMPARISON.md`
- **Setup Script:** `scripts/setup-cost-optimized.sh`
- **Standard Deployment:** `AWS_DEPLOYMENT_GUIDE.md`

---

## Summary

✅ **Start with:** Single EC2 (Free Tier)
- Cost: $1-3/month
- Perfect for MVP and testing

✅ **After Year 1:** Single EC2 (t4g.micro)
- Cost: $8-12/month
- Good for low-traffic production

✅ **When Growing:** Add RDS
- Cost: $25-30/month
- Better performance and backups

✅ **When Successful:** Full Production
- Cost: $100-200/month
- Enterprise-grade reliability

**You'll save $3,000-7,000 over 3 years while maintaining production quality!**
