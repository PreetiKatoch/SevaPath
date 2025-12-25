#!/bin/bash
# Deploy React Frontend to AWS S3 + CloudFront

set -e

echo "========================================="
echo "NGO Donation Platform - Frontend Deploy"
echo "========================================="
echo ""

# Configuration
AWS_REGION="us-east-1"
PROJECT_NAME="ngo-donation"
S3_BUCKET="${PROJECT_NAME}-frontend-prod"
FRONTEND_DIR="../ngo-frontend"  # Adjust path to your frontend repo

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Check if AWS CLI is installed
if ! command -v aws &> /dev/null; then
    echo -e "${RED}Error: AWS CLI is not installed${NC}"
    echo "Install from: https://aws.amazon.com/cli/"
    exit 1
fi

# Check if frontend directory exists
if [ ! -d "$FRONTEND_DIR" ]; then
    echo -e "${RED}Error: Frontend directory not found at $FRONTEND_DIR${NC}"
    echo "Please update FRONTEND_DIR variable in this script"
    exit 1
fi

# Check if Node.js is installed
if ! command -v node &> /dev/null; then
    echo -e "${RED}Error: Node.js is not installed${NC}"
    echo "Install from: https://nodejs.org/"
    exit 1
fi

echo -e "${GREEN}✓ Prerequisites check passed${NC}"
echo ""

# Get CloudFront distribution ID (if exists)
echo "Checking for existing CloudFront distribution..."
CLOUDFRONT_ID=$(aws cloudfront list-distributions \
    --query "DistributionList.Items[?Origins.Items[?DomainName=='${S3_BUCKET}.s3.amazonaws.com']].Id | [0]" \
    --output text 2>/dev/null || echo "")

if [ "$CLOUDFRONT_ID" == "None" ] || [ -z "$CLOUDFRONT_ID" ]; then
    echo -e "${YELLOW}⚠ No CloudFront distribution found${NC}"
    echo "You'll need to create one manually after S3 upload"
    CLOUDFRONT_ID=""
else
    echo -e "${GREEN}✓ Found CloudFront distribution: $CLOUDFRONT_ID${NC}"
fi
echo ""

# Navigate to frontend directory
cd "$FRONTEND_DIR"

# Check if package.json exists
if [ ! -f "package.json" ]; then
    echo -e "${RED}Error: package.json not found in $FRONTEND_DIR${NC}"
    exit 1
fi

# Install dependencies
echo "Installing dependencies..."
npm ci
echo -e "${GREEN}✓ Dependencies installed${NC}"
echo ""

# Build React app
echo "Building React application..."
npm run build

# Check if build was successful
if [ ! -d "build" ] && [ ! -d "dist" ]; then
    echo -e "${RED}Error: Build directory not found${NC}"
    echo "Expected 'build' or 'dist' directory after npm run build"
    exit 1
fi

# Determine build directory
if [ -d "build" ]; then
    BUILD_DIR="build"
else
    BUILD_DIR="dist"
fi

echo -e "${GREEN}✓ Build completed successfully${NC}"
echo ""

# Check if S3 bucket exists
echo "Checking S3 bucket..."
if aws s3 ls "s3://${S3_BUCKET}" 2>&1 | grep -q 'NoSuchBucket'; then
    echo "Creating S3 bucket..."
    aws s3 mb "s3://${S3_BUCKET}" --region $AWS_REGION
    
    # Configure bucket for static website hosting
    aws s3 website "s3://${S3_BUCKET}" \
        --index-document index.html \
        --error-document index.html
    
    # Set bucket policy for public read
    cat > /tmp/bucket-policy.json <<EOF
{
    "Version": "2012-10-17",
    "Statement": [
        {
            "Sid": "PublicReadGetObject",
            "Effect": "Allow",
            "Principal": "*",
            "Action": "s3:GetObject",
            "Resource": "arn:aws:s3:::${S3_BUCKET}/*"
        }
    ]
}
EOF
    
    aws s3api put-bucket-policy \
        --bucket "${S3_BUCKET}" \
        --policy file:///tmp/bucket-policy.json
    
    rm /tmp/bucket-policy.json
    
    echo -e "${GREEN}✓ S3 bucket created and configured${NC}"
else
    echo -e "${GREEN}✓ S3 bucket exists${NC}"
fi
echo ""

# Upload to S3
echo "Uploading files to S3..."
aws s3 sync "$BUILD_DIR/" "s3://${S3_BUCKET}" \
    --delete \
    --cache-control "public, max-age=31536000" \
    --exclude "index.html" \
    --exclude "*.html"

# Upload HTML files with no-cache
aws s3 sync "$BUILD_DIR/" "s3://${S3_BUCKET}" \
    --cache-control "no-cache" \
    --exclude "*" \
    --include "*.html"

echo -e "${GREEN}✓ Files uploaded to S3${NC}"
echo ""

# Invalidate CloudFront cache
if [ -n "$CLOUDFRONT_ID" ]; then
    echo "Invalidating CloudFront cache..."
    INVALIDATION_ID=$(aws cloudfront create-invalidation \
        --distribution-id "$CLOUDFRONT_ID" \
        --paths "/*" \
        --query 'Invalidation.Id' \
        --output text)
    
    echo -e "${GREEN}✓ CloudFront invalidation created: $INVALIDATION_ID${NC}"
    echo "Cache invalidation may take 5-10 minutes to complete"
else
    echo -e "${YELLOW}⚠ Skipping CloudFront invalidation (no distribution found)${NC}"
fi
echo ""

# Get S3 website URL
S3_WEBSITE_URL="http://${S3_BUCKET}.s3-website-${AWS_REGION}.amazonaws.com"

echo "========================================="
echo "Deployment Complete!"
echo "========================================="
echo ""
echo "S3 Bucket: ${S3_BUCKET}"
echo "S3 Website URL: ${S3_WEBSITE_URL}"

if [ -n "$CLOUDFRONT_ID" ]; then
    CLOUDFRONT_DOMAIN=$(aws cloudfront get-distribution \
        --id "$CLOUDFRONT_ID" \
        --query 'Distribution.DomainName' \
        --output text)
    echo "CloudFront URL: https://${CLOUDFRONT_DOMAIN}"
fi

echo ""
echo "Next steps:"
if [ -z "$CLOUDFRONT_ID" ]; then
    echo "1. Create CloudFront distribution:"
    echo "   - Origin: ${S3_BUCKET}.s3.amazonaws.com"
    echo "   - Default root object: index.html"
    echo "   - Error pages: 404 → /index.html (200)"
    echo "2. Request SSL certificate from ACM"
    echo "3. Configure custom domain in Route 53"
else
    echo "1. Wait for CloudFront cache invalidation to complete"
    echo "2. Test your application"
    echo "3. Configure custom domain if needed"
fi
echo ""
