#!/bin/bash
# Push Docker images to AWS ECR

set -e

# Colors
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m'

# Check required environment variables
if [ -z "$AWS_ECR_REGISTRY" ]; then
    echo -e "${RED}Error: AWS_ECR_REGISTRY environment variable is not set${NC}"
    echo "Example: export AWS_ECR_REGISTRY=123456789012.dkr.ecr.us-east-1.amazonaws.com"
    exit 1
fi

if [ -z "$AWS_REGION" ]; then
    echo -e "${RED}Error: AWS_REGION environment variable is not set${NC}"
    echo "Example: export AWS_REGION=us-east-1"
    exit 1
fi

IMAGE_NAME="ngo-donation-platform"
IMAGE_TAG="${1:-latest}"

echo -e "${GREEN}Pushing Docker image to AWS ECR...${NC}"
echo "Registry: $AWS_ECR_REGISTRY"
echo "Image: $IMAGE_NAME:$IMAGE_TAG"
echo "Region: $AWS_REGION"

# Login to ECR
echo -e "\n${YELLOW}Logging in to AWS ECR...${NC}"
aws ecr get-login-password --region $AWS_REGION | docker login --username AWS --password-stdin $AWS_ECR_REGISTRY

# Create repository if it doesn't exist
echo -e "\n${YELLOW}Checking if ECR repository exists...${NC}"
aws ecr describe-repositories --repository-names $IMAGE_NAME --region $AWS_REGION 2>/dev/null || \
    aws ecr create-repository --repository-name $IMAGE_NAME --region $AWS_REGION

# Tag image
echo -e "\n${YELLOW}Tagging image...${NC}"
docker tag $IMAGE_NAME:$IMAGE_TAG $AWS_ECR_REGISTRY/$IMAGE_NAME:$IMAGE_TAG

# Push image
echo -e "\n${YELLOW}Pushing image...${NC}"
docker push $AWS_ECR_REGISTRY/$IMAGE_NAME:$IMAGE_TAG

# Also tag and push as 'latest' if not already
if [ "$IMAGE_TAG" != "latest" ]; then
    echo -e "\n${YELLOW}Tagging and pushing as 'latest'...${NC}"
    docker tag $IMAGE_NAME:$IMAGE_TAG $AWS_ECR_REGISTRY/$IMAGE_NAME:latest
    docker push $AWS_ECR_REGISTRY/$IMAGE_NAME:latest
fi

echo -e "\n${GREEN}Successfully pushed to AWS ECR!${NC}"
echo -e "Image URI: ${YELLOW}$AWS_ECR_REGISTRY/$IMAGE_NAME:$IMAGE_TAG${NC}"
