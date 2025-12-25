#!/bin/bash
# Deploy to AWS ECS

set -e

echo "========================================="
echo "Deploying to AWS ECS"
echo "========================================="
echo ""

# Configuration
AWS_REGION="us-east-1"
PROJECT_NAME="ngo-donation"
CLUSTER_NAME="${PROJECT_NAME}-cluster"
SERVICE_NAME="${PROJECT_NAME}-service"

# Check if service exists
SERVICE_EXISTS=$(aws ecs describe-services \
    --cluster $CLUSTER_NAME \
    --services $SERVICE_NAME \
    --region $AWS_REGION \
    --query 'services[0].serviceName' \
    --output text 2>/dev/null || echo "None")

if [ "$SERVICE_EXISTS" == "None" ] || [ "$SERVICE_EXISTS" == "" ]; then
    echo "Error: ECS service '$SERVICE_NAME' does not exist"
    echo "Please create the service first using AWS Console or CLI"
    echo "See AWS_DEPLOYMENT_GUIDE.md for instructions"
    exit 1
fi

# Force new deployment
echo "Triggering deployment..."
aws ecs update-service \
    --cluster $CLUSTER_NAME \
    --service $SERVICE_NAME \
    --force-new-deployment \
    --region $AWS_REGION \
    > /dev/null

echo "Deployment initiated!"
echo ""
echo "Monitoring deployment status..."
echo "(Press Ctrl+C to stop monitoring, deployment will continue)"
echo ""

# Monitor deployment
TIMEOUT=600  # 10 minutes
ELAPSED=0
INTERVAL=10

while [ $ELAPSED -lt $TIMEOUT ]; do
    # Get service status
    DEPLOYMENT_STATUS=$(aws ecs describe-services \
        --cluster $CLUSTER_NAME \
        --services $SERVICE_NAME \
        --region $AWS_REGION \
        --query 'services[0].deployments[0]' \
        --output json)
    
    RUNNING_COUNT=$(echo $DEPLOYMENT_STATUS | jq -r '.runningCount')
    DESIRED_COUNT=$(echo $DEPLOYMENT_STATUS | jq -r '.desiredCount')
    STATUS=$(echo $DEPLOYMENT_STATUS | jq -r '.rolloutState')
    
    echo "[$(date +%H:%M:%S)] Status: $STATUS | Running: $RUNNING_COUNT/$DESIRED_COUNT"
    
    if [ "$STATUS" == "COMPLETED" ]; then
        echo ""
        echo "========================================="
        echo "Deployment Successful!"
        echo "========================================="
        exit 0
    fi
    
    if [ "$STATUS" == "FAILED" ]; then
        echo ""
        echo "========================================="
        echo "Deployment Failed!"
        echo "========================================="
        echo ""
        echo "Check logs:"
        echo "aws logs tail /ecs/${PROJECT_NAME} --follow"
        exit 1
    fi
    
    sleep $INTERVAL
    ELAPSED=$((ELAPSED + INTERVAL))
done

echo ""
echo "Deployment monitoring timed out after $TIMEOUT seconds"
echo "Check status manually:"
echo "aws ecs describe-services --cluster $CLUSTER_NAME --services $SERVICE_NAME"
