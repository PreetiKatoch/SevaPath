# Git Setup Script for ProjectD
# This script helps you commit your code to GitHub

$ErrorActionPreference = "Stop"

Write-Host "============================================" -ForegroundColor Green
Write-Host "   ProjectD - GitHub Setup Script          " -ForegroundColor Green
Write-Host "============================================" -ForegroundColor Green
Write-Host ""

# Check if Git is installed
Write-Host "Checking Git installation..." -ForegroundColor Yellow
try {
    $gitVersion = git --version
    Write-Host "✓ Git is installed: $gitVersion" -ForegroundColor Green
} catch {
    Write-Host "✗ Git is not installed!" -ForegroundColor Red
    Write-Host ""
    Write-Host "Please install Git first:" -ForegroundColor Yellow
    Write-Host "  1. Download from: https://git-scm.com/download/win" -ForegroundColor Yellow
    Write-Host "  2. Or use: winget install --id Git.Git -e --source winget" -ForegroundColor Yellow
    Write-Host ""
    Write-Host "After installing Git, run this script again." -ForegroundColor Yellow
    exit 1
}

Write-Host ""

# Check if already initialized
if (Test-Path .git) {
    Write-Host "✓ Git repository already initialized" -ForegroundColor Green
    
    # Check if remote exists
    try {
        $remote = git remote get-url origin 2>&1
        Write-Host "✓ Remote 'origin' already configured: $remote" -ForegroundColor Green
    } catch {
        Write-Host "⚠ Remote 'origin' not configured" -ForegroundColor Yellow
        
        $addRemote = Read-Host "Do you want to add remote 'origin' now? (yes/no)"
        if ($addRemote -eq "yes") {
            Write-Host ""
            Write-Host "Adding remote repository..." -ForegroundColor Yellow
            git remote add origin https://github.com/gitjamwal/ProjectD.git
            Write-Host "✓ Remote added successfully" -ForegroundColor Green
        }
    }
} else {
    Write-Host "Initializing Git repository..." -ForegroundColor Yellow
    git init
    Write-Host "✓ Git repository initialized" -ForegroundColor Green
    Write-Host ""
    
    # Configure Git
    Write-Host "Configuring Git..." -ForegroundColor Yellow
    
    $userName = Read-Host "Enter your name for Git commits"
    $userEmail = Read-Host "Enter your email for Git commits"
    
    git config --global user.name "$userName"
    git config --global user.email "$userEmail"
    
    Write-Host "✓ Git configured" -ForegroundColor Green
    Write-Host ""
    
    # Add remote
    Write-Host "Adding remote repository..." -ForegroundColor Yellow
    git remote add origin https://github.com/gitjamwal/ProjectD.git
    Write-Host "✓ Remote added: https://github.com/gitjamwal/ProjectD.git" -ForegroundColor Green
}

Write-Host ""

# Check .gitignore
Write-Host "Checking .gitignore..." -ForegroundColor Yellow
if (Test-Path .gitignore) {
    $gitignoreContent = Get-Content .gitignore -Raw
    
    $criticalFiles = @(".env", ".env.local", "*.db", "venv/", "__pycache__/")
    $allPresent = $true
    
    foreach ($file in $criticalFiles) {
        if ($gitignoreContent -notmatch [regex]::Escape($file)) {
            Write-Host "⚠ Warning: '$file' not found in .gitignore" -ForegroundColor Yellow
            $allPresent = $false
        }
    }
    
    if ($allPresent) {
        Write-Host "✓ .gitignore looks good - sensitive files will be excluded" -ForegroundColor Green
    } else {
        Write-Host "⚠ Some critical files may not be excluded" -ForegroundColor Yellow
        Write-Host "  Please review .gitignore before committing" -ForegroundColor Yellow
    }
} else {
    Write-Host "✗ .gitignore not found!" -ForegroundColor Red
    Write-Host "  This is dangerous - sensitive files may be committed!" -ForegroundColor Red
    exit 1
}

Write-Host ""

# Check for sensitive files
Write-Host "Checking for sensitive files..." -ForegroundColor Yellow
$sensitiveFiles = @(".env", ".env.local", "ngo_donation.db")
$foundSensitive = $false

foreach ($file in $sensitiveFiles) {
    if (Test-Path $file) {
        Write-Host "  Found: $file (will be ignored)" -ForegroundColor Cyan
        $foundSensitive = $true
    }
}

if ($foundSensitive) {
    Write-Host "✓ Sensitive files found but will be excluded by .gitignore" -ForegroundColor Green
} else {
    Write-Host "✓ No sensitive files found in root directory" -ForegroundColor Green
}

Write-Host ""

# Stage files
Write-Host "Staging files..." -ForegroundColor Yellow
git add .

# Show status
Write-Host ""
Write-Host "Files to be committed:" -ForegroundColor Yellow
git status --short

Write-Host ""

# Count files
$stagedFiles = (git diff --cached --name-only).Count
Write-Host "Total files staged: $stagedFiles" -ForegroundColor Cyan

Write-Host ""

# Confirm commit
$confirm = Read-Host "Do you want to commit these files? (yes/no)"

if ($confirm -ne "yes") {
    Write-Host "Commit cancelled. Files are still staged." -ForegroundColor Yellow
    Write-Host "Run 'git status' to see staged files" -ForegroundColor Yellow
    exit 0
}

# Commit
Write-Host ""
Write-Host "Creating commit..." -ForegroundColor Yellow

$commitMessage = @"
Initial commit: NGO Donation Platform with Vedic Astrology features

- FastAPI backend with PostgreSQL and Redis
- Docker containerization with docker-compose
- Donor and NGO management systems
- Vedic Astrology integration with Dasha calculations
- Recurring and scheduled donations with Hindu calendar
- Comprehensive API documentation
- Property-based testing with Hypothesis
- Alembic database migrations
"@

git commit -m $commitMessage

Write-Host "✓ Commit created successfully" -ForegroundColor Green

Write-Host ""

# Set branch to main
Write-Host "Setting branch to 'main'..." -ForegroundColor Yellow
git branch -M main
Write-Host "✓ Branch set to 'main'" -ForegroundColor Green

Write-Host ""

# Push
Write-Host "============================================" -ForegroundColor Green
Write-Host "Ready to push to GitHub!" -ForegroundColor Green
Write-Host "============================================" -ForegroundColor Green
Write-Host ""
Write-Host "Repository: https://github.com/gitjamwal/ProjectD" -ForegroundColor Cyan
Write-Host ""
Write-Host "To push your code, run:" -ForegroundColor Yellow
Write-Host "  git push -u origin main" -ForegroundColor Cyan
Write-Host ""
Write-Host "You will be prompted for:" -ForegroundColor Yellow
Write-Host "  Username: gitjamwal" -ForegroundColor Cyan
Write-Host "  Password: <your GitHub Personal Access Token>" -ForegroundColor Cyan
Write-Host ""
Write-Host "Don't have a token? Generate one at:" -ForegroundColor Yellow
Write-Host "  https://github.com/settings/tokens" -ForegroundColor Cyan
Write-Host ""

$pushNow = Read-Host "Do you want to push now? (yes/no)"

if ($pushNow -eq "yes") {
    Write-Host ""
    Write-Host "Pushing to GitHub..." -ForegroundColor Yellow
    Write-Host "You will be prompted for your GitHub credentials" -ForegroundColor Yellow
    Write-Host ""
    
    try {
        git push -u origin main
        Write-Host ""
        Write-Host "============================================" -ForegroundColor Green
        Write-Host "   SUCCESS! Code pushed to GitHub!         " -ForegroundColor Green
        Write-Host "============================================" -ForegroundColor Green
        Write-Host ""
        Write-Host "View your repository at:" -ForegroundColor Yellow
        Write-Host "  https://github.com/gitjamwal/ProjectD" -ForegroundColor Cyan
        Write-Host ""
    } catch {
        Write-Host ""
        Write-Host "✗ Push failed!" -ForegroundColor Red
        Write-Host ""
        Write-Host "Common issues:" -ForegroundColor Yellow
        Write-Host "  1. Authentication failed - Use Personal Access Token as password" -ForegroundColor Yellow
        Write-Host "  2. Repository doesn't exist - Create it on GitHub first" -ForegroundColor Yellow
        Write-Host "  3. Network issues - Check your internet connection" -ForegroundColor Yellow
        Write-Host ""
        Write-Host "See GITHUB_COMMIT_GUIDE.md for detailed troubleshooting" -ForegroundColor Yellow
    }
} else {
    Write-Host ""
    Write-Host "Commit created but not pushed." -ForegroundColor Yellow
    Write-Host "When ready, run: git push -u origin main" -ForegroundColor Cyan
}

Write-Host ""
Write-Host "For detailed instructions, see: GITHUB_COMMIT_GUIDE.md" -ForegroundColor Green
