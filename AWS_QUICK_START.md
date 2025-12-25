# AWS Deployment - Quick Start Guide

## What You Need

### 1. AWS Account Setup
- **AWS Account** with billing enabled
- **IAM User** with appropriate permissions:
  - EC2, ECS, ECR
  - RDS, ElastiCache
  - S3, CloudWatch
  - Secrets Manager
  - CodePipeline, CodeBuild

### 2. Local Tools
```bash
# Install AWS CLI
# Windows: Download from https://aws.amazon.com/cli/
# Mac: brew install awscli
# Linux: sudo apt-get install awscli

# Install Docker
# Download from https://www.docker.com/products/docker-desktop

# Configure AWS CLI
aws configure
# Enter: Access Key ID, Secret Access Key, Region (us-east-1), Output format (json)
```

### 3. Estimated Costs

**Development Environment:**
- RDS PostgreSQL (db.t3.micro): ~$15/month
- ElastiCache Redis (cache.t3.micro): ~$12/month
- ECS Fargate (2 tasks, 0.5 vCPU, 1GB): ~$25/month
- Application Load Balancer: ~$20/month
- Data Transfer: ~$5/month
- **Total: ~$75-100/month**

**Production Environment:**
- RDS PostgreSQL (db.t3.small): ~$30/month
- ElastiCache Redis (cache.t3.small): ~$25/month
- ECS Fargate (4 tasks, 1 vCPU, 2GB): ~$100/month
- Application Load Balancer: ~$20/month
- Data Transfer: ~$20/month
- **Total: ~$200-250/month**

---

## Deployment Steps

### Step 1: Prepare Your Code (5 minutes)

1. **Create Dockerfile** (already provided in AWS_DEPLOYMENT_GUIDE.md)
2. **Create .dockerignore** (already provided)
3. **Update .env for production** (template provided)

### Step 2: Set Up AWS Infrastructure (30 minutes)

#### Option A: Using AWS Console (Recommended for First Time)

**2.1 Create RDS Database:**
1. Go to AWS Console → RDS → Create database
2. Choose PostgreSQL, version 15.x
3. Template: Free tier (dev) or Production
4. DB instance identifier: `ngo-donation-db`
5. Master username: `ngoadmin`
6. Master password: (create strong password)
7. Instance size: db.t3.micro (dev) or db.t3.small (prod)
8. Storage: 20 GB
9. VPC: Default or create new
10. Public access: No
11. Create database

**2.2 Create ElastiCache Redis:**
1. Go to AWS Console → ElastiCache → Create
2. Choose Redis
3. Cluster mode: Disabled
4. Name: `ngo-donation-redis`
5. Node type: cache.t3.micro
6. Number of replicas: 0 (dev) or 1 (prod)
7. Subnet group: Default
8. Create

**2.3 Create Secrets:**
1. Go to AWS Console → Secrets Manager → Store a new secret
2. Secret type: Other type of secret
3. Key/value pairs:
   ```
   DATABASE_URL: postgresql://ngoadmin:password@rds-endpoint:5432/ngo_donation_platform
   REDIS_URL: redis://elasticache-endpoint:6379/0
   SECRET_KEY: (generate random 32-char string)
   ENCRYPTION_KEY: (your existing encryption key)
   ```
4. Secret name: `ngo-donation/config`
5. Store

#### Option B: Using Scripts (Faster)

```bash
# Make scripts executable
chmod +x scripts/*.sh

# Run setup script
./scripts/aws-setup.sh

# Then manually create RDS and ElastiCache using console
# (Scripts for these require more configuration)
```

### Step 3: Build and Deploy (15 minutes)

```bash
# 1. Build and push Docker image
./scripts/build-and-push.sh

# 2. Create ECS Task Definition (use AWS Console)
# - Go to ECS → Task Definitions → Create new
# - Use template from AWS_DEPLOYMENT_GUIDE.md
# - Update image URI from step 1

# 3. Create ECS Service (use AWS Console)
# - Go to ECS → Clusters → Create cluster
# - Cluster name: ngo-donation-cluster
# - Infrastructure: AWS Fargate
# - Create service with task definition from step 2

# 4. Deploy
./scripts/deploy.sh
```

### Step 4: Run Migrations (5 minutes)

```bash
# Run database migrations
./scripts/run-migrations.sh

# Or manually:
# 1. Get task ID from ECS console
# 2. Connect to task
# 3. Run: alembic upgrade head
```

### Step 5: Configure Domain (Optional, 20 minutes)

1. **Buy domain** (Route 53 or external)
2. **Request SSL certificate** (AWS Certificate Manager)
3. **Create Application Load Balancer**
4. **Configure Route 53** to point to ALB
5. **Update ALLOWED_ORIGINS** in secrets

---

## Code Synchronization Options

### Option 1: Git Push → Auto Deploy (Recommended)

**Setup:**
1. Push code to GitHub/GitLab
2. Create AWS CodePipeline:
   - Source: Your Git repository
   - Build: CodeBuild (uses buildspec.yml)
   - Deploy: ECS

**Usage:**
```bash
# Make changes
git add .
git commit -m "Update feature"
git push origin main

# AWS automatically:
# - Builds Docker image
# - Runs tests
# - Deploys to ECS
# - Zero downtime deployment
```

**Time to deploy:** 5-10 minutes (automatic)

### Option 2: Manual Deploy

```bash
# Build and deploy manually
./scripts/build-and-push.sh
./scripts/deploy.sh
```

**Time to deploy:** 3-5 minutes (manual)

### Option 3: GitHub Actions

Create `.github/workflows/deploy.yml` (template in AWS_DEPLOYMENT_GUIDE.md)

```bash
# Push to trigger
git push origin main

# GitHub Actions:
# - Builds image
# - Pushes to ECR
# - Deploys to ECS
```

**Time to deploy:** 5-8 minutes (automatic)

---

## Monitoring Your Application

### View Logs

```bash
# Real-time logs
aws logs tail /ecs/ngo-donation --follow

# Last 1 hour
aws logs tail /ecs/ngo-donation --since 1h

# Search for errors
aws logs tail /ecs/ngo-donation --filter-pattern "ERROR"
```

### Check Service Status

```bash
# Service health
aws ecs describe-services \
    --cluster ngo-donation-cluster \
    --services ngo-donation-service

# Running tasks
aws ecs list-tasks \
    --cluster ngo-donation-cluster \
    --service-name ngo-donation-service
```

### CloudWatch Dashboard

1. Go to CloudWatch → Dashboards
2. Create dashboard: `ngo-donation-metrics`
3. Add widgets:
   - ECS CPU/Memory utilization
   - RDS connections
   - ALB request count
   - Application errors

---

## Common Tasks

### Update Environment Variables

```bash
# Update secrets
aws secretsmanager update-secret \
    --secret-id ngo-donation/config \
    --secret-string '{"DATABASE_URL":"new-value",...}'

# Restart service to pick up changes
./scripts/deploy.sh
```

### Scale Application

```bash
# Scale to 4 tasks
aws ecs update-service \
    --cluster ngo-donation-cluster \
    --service ngo-donation-service \
    --desired-count 4
```

### Backup Database

```bash
# Create RDS snapshot
aws rds create-db-snapshot \
    --db-instance-identifier ngo-donation-db \
    --db-snapshot-identifier ngo-donation-backup-$(date +%Y%m%d)
```

### Restore Database

```bash
# Restore from snapshot
aws rds restore-db-instance-from-db-snapshot \
    --db-instance-identifier ngo-donation-db-restored \
    --db-snapshot-identifier ngo-donation-backup-20241222
```

---

## Troubleshooting

### Issue: Container won't start

```bash
# Check logs
aws logs tail /ecs/ngo-donation --follow

# Common causes:
# - Database connection failed (check DATABASE_URL)
# - Missing environment variables
# - Port already in use
```

### Issue: Can't connect to database

```bash
# Check security groups
# - ECS tasks must be in same VPC as RDS
# - RDS security group must allow inbound from ECS security group
# - Port 5432 must be open

# Test connection
aws ecs execute-command \
    --cluster ngo-donation-cluster \
    --task TASK_ID \
    --container ngo-donation-app \
    --interactive \
    --command "/bin/bash"

# Inside container:
psql $DATABASE_URL
```

### Issue: Deployment stuck

```bash
# Check service events
aws ecs describe-services \
    --cluster ngo-donation-cluster \
    --services ngo-donation-service \
    --query 'services[0].events[0:5]'

# Force stop old tasks
aws ecs update-service \
    --cluster ngo-donation-cluster \
    --service ngo-donation-service \
    --force-new-deployment
```

---

## Cost Optimization Tips

1. **Use Fargate Spot** for non-critical tasks (70% cheaper)
2. **Enable RDS Auto Scaling** for storage
3. **Use Reserved Instances** for RDS (save 30-60%)
4. **Set up Auto Scaling** for ECS tasks based on CPU
5. **Use S3 Lifecycle Policies** to archive old backups
6. **Enable CloudWatch Logs retention** (7-30 days)
7. **Use CloudFront** for static assets

---

## Security Checklist

- [ ] Database in private subnet
- [ ] Security groups properly configured
- [ ] Secrets in AWS Secrets Manager (not .env)
- [ ] SSL/TLS enabled (HTTPS)
- [ ] IAM roles with least privilege
- [ ] CloudTrail enabled for audit logs
- [ ] Regular security patches
- [ ] Backup retention policy
- [ ] Multi-factor authentication on AWS account
- [ ] VPC Flow Logs enabled

---

## Next Steps

1. **Set up CI/CD pipeline** (CodePipeline or GitHub Actions)
2. **Configure custom domain** with Route 53
3. **Enable auto-scaling** for ECS tasks
4. **Set up CloudWatch alarms** for monitoring
5. **Create staging environment** for testing
6. **Implement blue-green deployments**
7. **Set up automated backups**
8. **Configure WAF** for security

---

## Support

- **AWS Documentation:** https://docs.aws.amazon.com/
- **AWS Support:** https://console.aws.amazon.com/support/
- **Community:** https://repost.aws/
- **Pricing Calculator:** https://calculator.aws/

---

## Estimated Timeline

- **Initial Setup:** 1-2 hours
- **First Deployment:** 30 minutes
- **CI/CD Setup:** 1-2 hours
- **Domain & SSL:** 30 minutes
- **Monitoring Setup:** 1 hour
- **Total:** 4-6 hours for complete setup

---

## Summary

**To deploy your application to AWS:**

1. Create AWS account and configure CLI
2. Set up RDS PostgreSQL and ElastiCache Redis
3. Store secrets in Secrets Manager
4. Build and push Docker image to ECR
5. Create ECS cluster and service
6. Deploy application
7. Run database migrations
8. Set up CI/CD for automatic deployments

**For code synchronization:**
- Use Git + CodePipeline for automatic deployments
- Or use manual scripts for quick updates
- GitHub Actions for advanced workflows

**Monthly cost:** $75-250 depending on environment size
