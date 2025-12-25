#!/bin/bash
# Build and Push Docker Image to ECR

set -e

echo "========================================="
echo "Building and Pushing Docker Image"
echo "========================================="
echo ""

# Configuration
AWS_REGION="us-east-1"
PROJECT_NAME="ngo-donation"
IMAGE_NAME="${PROJECT_NAME}-platform"

# Get AWS Account ID
AWS_ACCOUNT_ID=$(aws sts get-caller-identity --query Account --output text)
ECR_REGISTRY="${AWS_ACCOUNT_ID}.dkr.ecr.${AWS_REGION}.amazonaws.com"
REPOSITORY_URI="${ECR_REGISTRY}/${IMAGE_NAME}"

# Get commit hash for tagging
if git rev-parse --git-dir > /dev/null 2>&1; then
    COMMIT_HASH=$(git rev-parse --short HEAD)
    IMAGE_TAG="${COMMIT_HASH}"
else
    IMAGE_TAG="latest"
fi

echo "Repository: $REPOSITORY_URI"
echo "Image Tag: $IMAGE_TAG"
echo ""

# Login to ECR
echo "Logging in to Amazon ECR..."
aws ecr get-login-password --region $AWS_REGION | \
    docker login --username AWS --password-stdin $ECR_REGISTRY

# Build Docker image
echo "Building Docker image..."
docker build -t $IMAGE_NAME:$IMAGE_TAG .

# Tag image
echo "Tagging image..."
docker tag $IMAGE_NAME:$IMAGE_TAG $REPOSITORY_URI:$IMAGE_TAG
docker tag $IMAGE_NAME:$IMAGE_TAG $REPOSITORY_URI:latest

# Push to ECR
echo "Pushing image to ECR..."
docker push $REPOSITORY_URI:$IMAGE_TAG
docker push $REPOSITORY_URI:latest

echo ""
echo "========================================="
echo "Build and Push Complete!"
echo "========================================="
echo ""
echo "Image: $REPOSITORY_URI:$IMAGE_TAG"
echo "Latest: $REPOSITORY_URI:latest"
echo ""
echo "Next step: ./scripts/deploy.sh"
echo ""
