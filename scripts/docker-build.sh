#!/bin/bash
# Build Docker images for local development or AWS deployment

set -e

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Configuration
IMAGE_NAME="ngo-donation-platform"
IMAGE_TAG="${1:-latest}"
BUILD_TYPE="${2:-dev}"

echo -e "${GREEN}Building Docker images...${NC}"
echo "Image: $IMAGE_NAME:$IMAGE_TAG"
echo "Build Type: $BUILD_TYPE"

# Build based on type
if [ "$BUILD_TYPE" == "prod" ]; then
    echo -e "${YELLOW}Building production image...${NC}"
    docker build -f Dockerfile.prod -t $IMAGE_NAME:$IMAGE_TAG .
    
    # Tag for AWS ECR if registry is set
    if [ ! -z "$AWS_ECR_REGISTRY" ]; then
        echo -e "${YELLOW}Tagging for AWS ECR...${NC}"
        docker tag $IMAGE_NAME:$IMAGE_TAG $AWS_ECR_REGISTRY/$IMAGE_NAME:$IMAGE_TAG
        echo -e "${GREEN}Tagged as: $AWS_ECR_REGISTRY/$IMAGE_NAME:$IMAGE_TAG${NC}"
    fi
else
    echo -e "${YELLOW}Building development image...${NC}"
    docker build -f Dockerfile -t $IMAGE_NAME:$IMAGE_TAG .
fi

echo -e "${GREEN}Build completed successfully!${NC}"

# Show image info
echo -e "\n${YELLOW}Image details:${NC}"
docker images | grep $IMAGE_NAME

# Optional: Run security scan
if command -v trivy &> /dev/null; then
    echo -e "\n${YELLOW}Running security scan...${NC}"
    trivy image $IMAGE_NAME:$IMAGE_TAG
fi

echo -e "\n${GREEN}Done!${NC}"
echo -e "To run locally: ${YELLOW}docker-compose up${NC}"
echo -e "To push to AWS: ${YELLOW}./scripts/docker-push-aws.sh${NC}"
