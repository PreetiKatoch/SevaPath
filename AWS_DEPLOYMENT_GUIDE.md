# AWS Deployment Guide - NGO Donation Platform

## Overview

This guide covers deploying your FastAPI + PostgreSQL + Redis application to AWS with automated code synchronization.

## Architecture Options

### Option 1: AWS Elastic Beanstalk (Recommended for Quick Start)
**Best for:** Simple deployment, managed infrastructure, auto-scaling

**Services:**
- Elastic Beanstalk (Application hosting)
- RDS PostgreSQL (Database)
- ElastiCache Redis (Caching)
- S3 (Static files, backups)
- CodePipeline (CI/CD)

**Estimated Monthly Cost:** $50-150 (depending on traffic)

### Option 2: AWS ECS/Fargate (Recommended for Production)
**Best for:** Container-based, scalable, production-grade

**Services:**
- ECS Fargate (Container hosting)
- RDS PostgreSQL (Database)
- ElastiCache Redis (Caching)
- Application Load Balancer
- S3 (Static files, backups)
- CodePipeline + CodeBuild (CI/CD)

**Estimated Monthly Cost:** $100-300 (depending on traffic)

### Option 3: AWS EC2 (Full Control)
**Best for:** Custom configurations, full control

**Services:**
- EC2 instances (Application)
- RDS PostgreSQL (Database)
- ElastiCache Redis (Caching)
- S3 (Static files, backups)
- CodeDeploy (Deployment)

**Estimated Monthly Cost:** $80-200 (depending on instance size)

---

## Detailed Setup: Option 2 (ECS/Fargate) - Recommended

### Prerequisites

1. **AWS Account** with appropriate permissions
2. **AWS CLI** installed and configured
3. **Docker** installed locally
4. **Git repository** (GitHub, GitLab, or AWS CodeCommit)

### Step 1: Prepare Your Application

#### 1.1 Create Dockerfile

```dockerfile
# Dockerfile
FROM python:3.11-slim

# Set working directory
WORKDIR /app

# Install system dependencies
RUN apt-get update && apt-get install -y \
    gcc \
    postgresql-client \
    && rm -rf /var/lib/apt/lists/*

# Copy requirements
COPY requirements.txt .

# Install Python dependencies
RUN pip install --no-cache-dir -r requirements.txt

# Copy application code
COPY . .

# Expose port
EXPOSE 8000

# Run migrations and start server
CMD alembic upgrade head && uvicorn src.main:app --host 0.0.0.0 --port 8000
```

#### 1.2 Create .dockerignore

```
# .dockerignore
__pycache__
*.pyc
*.pyo
*.pyd
.Python
env/
venv/
.venv/
pip-log.txt
pip-delete-this-directory.txt
.tox/
.coverage
.coverage.*
.cache
nosetests.xml
coverage.xml
*.cover
*.log
.git
.gitignore
.mypy_cache
.pytest_cache
.hypothesis
*.db
*.db-journal
.env
.env.local
*.md
tests/
htmlcov/
database_dumps/
```

#### 1.3 Update .env for AWS

Create `.env.production` template:

```bash
# .env.production (template - actual values in AWS Secrets Manager)
DATABASE_URL=postgresql://username:password@rds-endpoint:5432/dbname
REDIS_URL=redis://elasticache-endpoint:6379/0
SECRET_KEY=your-secret-key-here
ENCRYPTION_KEY=your-encryption-key-here
DEBUG=False
ALLOWED_ORIGINS=https://yourdomain.com
```

### Step 2: Set Up AWS Infrastructure

#### 2.1 Create RDS PostgreSQL Database

```bash
# Using AWS CLI
aws rds create-db-instance \
    --db-instance-identifier ngo-donation-db \
    --db-instance-class db.t3.micro \
    --engine postgres \
    --engine-version 15.4 \
    --master-username ngoadmin \
    --master-user-password YourSecurePassword123! \
    --allocated-storage 20 \
    --vpc-security-group-ids sg-xxxxxxxxx \
    --db-subnet-group-name your-subnet-group \
    --backup-retention-period 7 \
    --preferred-backup-window "03:00-04:00" \
    --preferred-maintenance-window "mon:04:00-mon:05:00" \
    --publicly-accessible false \
    --storage-encrypted \
    --tags Key=Project,Value=NGODonation
```

**Or use AWS Console:**
1. Go to RDS → Create database
2. Choose PostgreSQL
3. Select Free tier or Production template
4. Configure instance size (t3.micro for dev, t3.small+ for prod)
5. Set master username/password
6. Configure VPC and security groups
7. Enable automated backups

#### 2.2 Create ElastiCache Redis

```bash
# Using AWS CLI
aws elasticache create-cache-cluster \
    --cache-cluster-id ngo-donation-redis \
    --cache-node-type cache.t3.micro \
    --engine redis \
    --num-cache-nodes 1 \
    --cache-subnet-group-name your-subnet-group \
    --security-group-ids sg-xxxxxxxxx \
    --tags Key=Project,Value=NGODonation
```

**Or use AWS Console:**
1. Go to ElastiCache → Create
2. Choose Redis
3. Select cluster mode disabled
4. Choose node type (t3.micro for dev)
5. Configure VPC and security groups

#### 2.3 Create S3 Bucket for Static Files

```bash
aws s3 mb s3://ngo-donation-static
aws s3 mb s3://ngo-donation-backups

# Enable versioning for backups
aws s3api put-bucket-versioning \
    --bucket ngo-donation-backups \
    --versioning-configuration Status=Enabled
```

#### 2.4 Store Secrets in AWS Secrets Manager

```bash
# Create secret for database credentials
aws secretsmanager create-secret \
    --name ngo-donation/database \
    --secret-string '{
        "username":"ngoadmin",
        "password":"YourSecurePassword123!",
        "host":"your-rds-endpoint.rds.amazonaws.com",
        "port":"5432",
        "dbname":"ngo_donation_platform"
    }'

# Create secret for application secrets
aws secretsmanager create-secret \
    --name ngo-donation/app \
    --secret-string '{
        "SECRET_KEY":"your-secret-key-here",
        "ENCRYPTION_KEY":"your-encryption-key-here"
    }'
```

### Step 3: Set Up ECS/Fargate

#### 3.1 Create ECR Repository

```bash
# Create repository
aws ecr create-repository \
    --repository-name ngo-donation-platform \
    --region us-east-1

# Get login command
aws ecr get-login-password --region us-east-1 | \
    docker login --username AWS --password-stdin \
    YOUR_ACCOUNT_ID.dkr.ecr.us-east-1.amazonaws.com
```

#### 3.2 Build and Push Docker Image

```bash
# Build image
docker build -t ngo-donation-platform .

# Tag image
docker tag ngo-donation-platform:latest \
    YOUR_ACCOUNT_ID.dkr.ecr.us-east-1.amazonaws.com/ngo-donation-platform:latest

# Push to ECR
docker push YOUR_ACCOUNT_ID.dkr.ecr.us-east-1.amazonaws.com/ngo-donation-platform:latest
```

#### 3.3 Create ECS Task Definition

Create `task-definition.json`:

```json
{
  "family": "ngo-donation-task",
  "networkMode": "awsvpc",
  "requiresCompatibilities": ["FARGATE"],
  "cpu": "512",
  "memory": "1024",
  "executionRoleArn": "arn:aws:iam::YOUR_ACCOUNT_ID:role/ecsTaskExecutionRole",
  "taskRoleArn": "arn:aws:iam::YOUR_ACCOUNT_ID:role/ecsTaskRole",
  "containerDefinitions": [
    {
      "name": "ngo-donation-app",
      "image": "YOUR_ACCOUNT_ID.dkr.ecr.us-east-1.amazonaws.com/ngo-donation-platform:latest",
      "portMappings": [
        {
          "containerPort": 8000,
          "protocol": "tcp"
        }
      ],
      "essential": true,
      "environment": [
        {
          "name": "DEBUG",
          "value": "False"
        }
      ],
      "secrets": [
        {
          "name": "DATABASE_URL",
          "valueFrom": "arn:aws:secretsmanager:us-east-1:YOUR_ACCOUNT_ID:secret:ngo-donation/database"
        },
        {
          "name": "SECRET_KEY",
          "valueFrom": "arn:aws:secretsmanager:us-east-1:YOUR_ACCOUNT_ID:secret:ngo-donation/app:SECRET_KEY::"
        }
      ],
      "logConfiguration": {
        "logDriver": "awslogs",
        "options": {
          "awslogs-group": "/ecs/ngo-donation",
          "awslogs-region": "us-east-1",
          "awslogs-stream-prefix": "ecs"
        }
      }
    }
  ]
}
```

Register task definition:

```bash
aws ecs register-task-definition --cli-input-json file://task-definition.json
```

#### 3.4 Create ECS Service

```bash
aws ecs create-service \
    --cluster ngo-donation-cluster \
    --service-name ngo-donation-service \
    --task-definition ngo-donation-task \
    --desired-count 2 \
    --launch-type FARGATE \
    --network-configuration "awsvpcConfiguration={
        subnets=[subnet-xxxxx,subnet-yyyyy],
        securityGroups=[sg-zzzzz],
        assignPublicIp=ENABLED
    }" \
    --load-balancers "targetGroupArn=arn:aws:elasticloadbalancing:...,containerName=ngo-donation-app,containerPort=8000"
```

### Step 4: Set Up CI/CD Pipeline

#### 4.1 Create buildspec.yml for CodeBuild

```yaml
# buildspec.yml
version: 0.2

phases:
  pre_build:
    commands:
      - echo Logging in to Amazon ECR...
      - aws ecr get-login-password --region $AWS_DEFAULT_REGION | docker login --username AWS --password-stdin $AWS_ACCOUNT_ID.dkr.ecr.$AWS_DEFAULT_REGION.amazonaws.com
      - REPOSITORY_URI=$AWS_ACCOUNT_ID.dkr.ecr.$AWS_DEFAULT_REGION.amazonaws.com/ngo-donation-platform
      - COMMIT_HASH=$(echo $CODEBUILD_RESOLVED_SOURCE_VERSION | cut -c 1-7)
      - IMAGE_TAG=${COMMIT_HASH:=latest}
  build:
    commands:
      - echo Build started on `date`
      - echo Building the Docker image...
      - docker build -t $REPOSITORY_URI:latest .
      - docker tag $REPOSITORY_URI:latest $REPOSITORY_URI:$IMAGE_TAG
  post_build:
    commands:
      - echo Build completed on `date`
      - echo Pushing the Docker images...
      - docker push $REPOSITORY_URI:latest
      - docker push $REPOSITORY_URI:$IMAGE_TAG
      - echo Writing image definitions file...
      - printf '[{"name":"ngo-donation-app","imageUri":"%s"}]' $REPOSITORY_URI:$IMAGE_TAG > imagedefinitions.json

artifacts:
  files: imagedefinitions.json
```

#### 4.2 Create CodePipeline

**Using AWS Console:**

1. Go to CodePipeline → Create pipeline
2. **Source stage:** Connect to your Git repository (GitHub/GitLab/CodeCommit)
3. **Build stage:** Use CodeBuild with buildspec.yml
4. **Deploy stage:** Deploy to ECS service

**Using AWS CLI:**

```bash
# Create pipeline (simplified - use console for full setup)
aws codepipeline create-pipeline --cli-input-json file://pipeline.json
```

### Step 5: Configure Domain and SSL

#### 5.1 Set Up Route 53

```bash
# Create hosted zone
aws route53 create-hosted-zone \
    --name yourdomain.com \
    --caller-reference $(date +%s)

# Create A record pointing to ALB
aws route53 change-resource-record-sets \
    --hosted-zone-id YOUR_ZONE_ID \
    --change-batch file://dns-record.json
```

#### 5.2 Request SSL Certificate (ACM)

```bash
aws acm request-certificate \
    --domain-name yourdomain.com \
    --subject-alternative-names www.yourdomain.com \
    --validation-method DNS
```

---

## Code Synchronization Strategies

### Strategy 1: Git-Based CI/CD (Recommended)

**Setup:**

1. **Push code to Git repository** (GitHub, GitLab, Bitbucket)
2. **CodePipeline automatically triggers** on push to main branch
3. **CodeBuild builds Docker image** and pushes to ECR
4. **ECS automatically deploys** new image with zero-downtime rolling update

**Workflow:**

```bash
# Local development
git add .
git commit -m "Feature: Add new functionality"
git push origin main

# AWS automatically:
# 1. Detects push
# 2. Builds Docker image
# 3. Runs tests
# 4. Deploys to ECS
# 5. Performs health checks
```

**Configuration:**

```yaml
# .github/workflows/deploy.yml (if using GitHub Actions instead)
name: Deploy to AWS

on:
  push:
    branches: [ main ]

jobs:
  deploy:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v2
      
      - name: Configure AWS credentials
        uses: aws-actions/configure-aws-credentials@v1
        with:
          aws-access-key-id: ${{ secrets.AWS_ACCESS_KEY_ID }}
          aws-secret-access-key: ${{ secrets.AWS_SECRET_ACCESS_KEY }}
          aws-region: us-east-1
      
      - name: Login to Amazon ECR
        id: login-ecr
        uses: aws-actions/amazon-ecr-login@v1
      
      - name: Build, tag, and push image to Amazon ECR
        env:
          ECR_REGISTRY: ${{ steps.login-ecr.outputs.registry }}
          ECR_REPOSITORY: ngo-donation-platform
          IMAGE_TAG: ${{ github.sha }}
        run: |
          docker build -t $ECR_REGISTRY/$ECR_REPOSITORY:$IMAGE_TAG .
          docker push $ECR_REGISTRY/$ECR_REPOSITORY:$IMAGE_TAG
      
      - name: Deploy to ECS
        run: |
          aws ecs update-service --cluster ngo-donation-cluster \
            --service ngo-donation-service --force-new-deployment
```

### Strategy 2: AWS CodeDeploy with EC2

**Setup:**

1. Install CodeDeploy agent on EC2
2. Create deployment scripts
3. Configure CodePipeline to use CodeDeploy

**appspec.yml:**

```yaml
version: 0.0
os: linux
files:
  - source: /
    destination: /var/www/ngo-donation
hooks:
  BeforeInstall:
    - location: scripts/install_dependencies.sh
      timeout: 300
      runas: root
  AfterInstall:
    - location: scripts/start_server.sh
      timeout: 300
      runas: root
  ApplicationStop:
    - location: scripts/stop_server.sh
      timeout: 300
      runas: root
```

### Strategy 3: Manual Deployment with Scripts

Create `deploy.sh`:

```bash
#!/bin/bash
# deploy.sh - Manual deployment script

set -e

echo "Building Docker image..."
docker build -t ngo-donation-platform .

echo "Tagging image..."
docker tag ngo-donation-platform:latest \
    $AWS_ACCOUNT_ID.dkr.ecr.us-east-1.amazonaws.com/ngo-donation-platform:latest

echo "Pushing to ECR..."
docker push $AWS_ACCOUNT_ID.dkr.ecr.us-east-1.amazonaws.com/ngo-donation-platform:latest

echo "Updating ECS service..."
aws ecs update-service \
    --cluster ngo-donation-cluster \
    --service ngo-donation-service \
    --force-new-deployment

echo "Deployment initiated. Check ECS console for status."
```

---

## Database Migration Strategy

### Automated Migrations in CI/CD

Add to buildspec.yml:

```yaml
post_build:
  commands:
    # Run migrations before deployment
    - echo Running database migrations...
    - docker run --rm \
        -e DATABASE_URL=$DATABASE_URL \
        $REPOSITORY_URI:$IMAGE_TAG \
        alembic upgrade head
```

### Manual Migration Process

```bash
# Connect to ECS task
aws ecs execute-command \
    --cluster ngo-donation-cluster \
    --task TASK_ID \
    --container ngo-donation-app \
    --interactive \
    --command "/bin/bash"

# Inside container
alembic upgrade head
```

---

## Monitoring and Logging

### CloudWatch Logs

```bash
# View logs
aws logs tail /ecs/ngo-donation --follow

# Create log insights query
aws logs start-query \
    --log-group-name /ecs/ngo-donation \
    --start-time $(date -d '1 hour ago' +%s) \
    --end-time $(date +%s) \
    --query-string 'fields @timestamp, @message | filter @message like /ERROR/'
```

### CloudWatch Alarms

```bash
# Create CPU alarm
aws cloudwatch put-metric-alarm \
    --alarm-name ngo-donation-high-cpu \
    --alarm-description "Alert when CPU exceeds 80%" \
    --metric-name CPUUtilization \
    --namespace AWS/ECS \
    --statistic Average \
    --period 300 \
    --threshold 80 \
    --comparison-operator GreaterThanThreshold \
    --evaluation-periods 2
```

---

## Cost Optimization

1. **Use Reserved Instances** for RDS (save 30-60%)
2. **Enable Auto Scaling** for ECS tasks
3. **Use S3 Lifecycle Policies** for old backups
4. **Enable RDS automated backups** with retention
5. **Use CloudFront** for static content delivery
6. **Monitor with AWS Cost Explorer**

---

## Security Checklist

- [ ] Enable VPC with private subnets
- [ ] Use Security Groups to restrict access
- [ ] Store secrets in AWS Secrets Manager
- [ ] Enable encryption at rest (RDS, S3)
- [ ] Enable encryption in transit (SSL/TLS)
- [ ] Use IAM roles with least privilege
- [ ] Enable CloudTrail for audit logging
- [ ] Set up WAF for application protection
- [ ] Enable GuardDuty for threat detection
- [ ] Regular security patches and updates

---

## Quick Start Commands

```bash
# 1. Initialize AWS resources
./scripts/aws-setup.sh

# 2. Build and push initial image
./scripts/build-and-push.sh

# 3. Deploy application
./scripts/deploy.sh

# 4. Run migrations
./scripts/run-migrations.sh

# 5. Check deployment status
aws ecs describe-services \
    --cluster ngo-donation-cluster \
    --services ngo-donation-service
```

---

## Troubleshooting

### Common Issues

**Issue: Container fails to start**
```bash
# Check logs
aws logs tail /ecs/ngo-donation --follow

# Check task definition
aws ecs describe-task-definition --task-definition ngo-donation-task
```

**Issue: Database connection fails**
```bash
# Test connection from ECS task
aws ecs execute-command --cluster ngo-donation-cluster --task TASK_ID \
    --container ngo-donation-app --interactive --command "/bin/bash"

# Inside container
psql $DATABASE_URL
```

**Issue: Deployment stuck**
```bash
# Check service events
aws ecs describe-services \
    --cluster ngo-donation-cluster \
    --services ngo-donation-service \
    --query 'services[0].events'
```

---

## Next Steps

1. Set up staging environment
2. Configure automated backups
3. Implement blue-green deployments
4. Set up monitoring dashboards
5. Configure auto-scaling policies
6. Implement disaster recovery plan

---

## Support Resources

- [AWS ECS Documentation](https://docs.aws.amazon.com/ecs/)
- [AWS RDS Documentation](https://docs.aws.amazon.com/rds/)
- [AWS CodePipeline Documentation](https://docs.aws.amazon.com/codepipeline/)
- [FastAPI Deployment Guide](https://fastapi.tiangolo.com/deployment/)
