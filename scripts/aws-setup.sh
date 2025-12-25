#!/bin/bash
# AWS Infrastructure Setup Script

set -e

echo "========================================="
echo "NGO Donation Platform - AWS Setup"
echo "========================================="
echo ""

# Configuration
AWS_REGION="us-east-1"
PROJECT_NAME="ngo-donation"
DB_INSTANCE_CLASS="db.t3.micro"
CACHE_NODE_TYPE="cache.t3.micro"

# Check if AWS CLI is installed
if ! command -v aws &> /dev/null; then
    echo "Error: AWS CLI is not installed"
    echo "Install from: https://aws.amazon.com/cli/"
    exit 1
fi

# Check if user is logged in
echo "Checking AWS credentials..."
aws sts get-caller-identity > /dev/null 2>&1 || {
    echo "Error: AWS credentials not configured"
    echo "Run: aws configure"
    exit 1
}

AWS_ACCOUNT_ID=$(aws sts get-caller-identity --query Account --output text)
echo "AWS Account ID: $AWS_ACCOUNT_ID"
echo ""

# Create ECR Repository
echo "Creating ECR repository..."
aws ecr create-repository \
    --repository-name ${PROJECT_NAME}-platform \
    --region $AWS_REGION \
    --tags Key=Project,Value=$PROJECT_NAME \
    2>/dev/null || echo "ECR repository already exists"

# Create S3 Buckets
echo "Creating S3 buckets..."
aws s3 mb s3://${PROJECT_NAME}-static --region $AWS_REGION 2>/dev/null || echo "Static bucket already exists"
aws s3 mb s3://${PROJECT_NAME}-backups --region $AWS_REGION 2>/dev/null || echo "Backup bucket already exists"

# Enable versioning on backup bucket
aws s3api put-bucket-versioning \
    --bucket ${PROJECT_NAME}-backups \
    --versioning-configuration Status=Enabled

# Create CloudWatch Log Group
echo "Creating CloudWatch log group..."
aws logs create-log-group \
    --log-group-name /ecs/${PROJECT_NAME} \
    --region $AWS_REGION \
    2>/dev/null || echo "Log group already exists"

# Create ECS Cluster
echo "Creating ECS cluster..."
aws ecs create-cluster \
    --cluster-name ${PROJECT_NAME}-cluster \
    --region $AWS_REGION \
    --tags key=Project,value=$PROJECT_NAME \
    2>/dev/null || echo "ECS cluster already exists"

echo ""
echo "========================================="
echo "Setup Complete!"
echo "========================================="
echo ""
echo "Next steps:"
echo "1. Create RDS database (see AWS_DEPLOYMENT_GUIDE.md)"
echo "2. Create ElastiCache Redis (see AWS_DEPLOYMENT_GUIDE.md)"
echo "3. Configure secrets in AWS Secrets Manager"
echo "4. Run: ./scripts/build-and-push.sh"
echo ""
