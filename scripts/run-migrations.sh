#!/bin/bash
# Run database migrations on AWS

set -e

echo "========================================="
echo "Running Database Migrations"
echo "========================================="
echo ""

# Configuration
AWS_REGION="us-east-1"
PROJECT_NAME="ngo-donation"
CLUSTER_NAME="${PROJECT_NAME}-cluster"
SERVICE_NAME="${PROJECT_NAME}-service"

# Get a running task
echo "Finding running task..."
TASK_ARN=$(aws ecs list-tasks \
    --cluster $CLUSTER_NAME \
    --service-name $SERVICE_NAME \
    --desired-status RUNNING \
    --region $AWS_REGION \
    --query 'taskArns[0]' \
    --output text)

if [ "$TASK_ARN" == "None" ] || [ "$TASK_ARN" == "" ]; then
    echo "Error: No running tasks found"
    exit 1
fi

echo "Task: $TASK_ARN"
echo ""

# Run migration command
echo "Running alembic upgrade head..."
aws ecs execute-command \
    --cluster $CLUSTER_NAME \
    --task $TASK_ARN \
    --container ${PROJECT_NAME}-app \
    --interactive \
    --command "alembic upgrade head" \
    --region $AWS_REGION

echo ""
echo "========================================="
echo "Migrations Complete!"
echo "========================================="
