# Adding ProjectD to GitHub

## Prerequisites

1. **Git installed** - Check with: `git --version`
2. **GitHub account** - Create at https://github.com if you don't have one
3. **GitHub CLI (optional)** - For easier authentication

## Step 1: Initialize Git Repository (if not already done)

```powershell
# Check if git is already initialized
git status

# If not initialized, initialize it
git init
```

## Step 2: Create .gitignore (Important!)

Make sure you have a proper `.gitignore` file to exclude sensitive and unnecessary files:

```powershell
# Check if .gitignore exists
Get-Content .gitignore
```

If it doesn't exist or needs updating, I'll create one for you.

## Step 3: Create GitHub Repository

### Option A: Using GitHub Website (Recommended)

1. Go to https://github.com/new
2. Fill in:
   - **Repository name**: `ProjectD` or `ngo-donation-platform`
   - **Description**: "NGO Donation Platform with Vedic Astrology Integration"
   - **Visibility**: Choose Private or Public
   - **DO NOT** initialize with README, .gitignore, or license (we already have these)
3. Click "Create repository"

### Option B: Using GitHub CLI

```powershell
# Login to GitHub
gh auth login

# Create repository
gh repo create ProjectD --private --source=. --remote=origin
```

## Step 4: Add Remote Repository

After creating the repository on GitHub, you'll see commands like:

```powershell
# Add remote (replace YOUR_USERNAME with your GitHub username)
git remote add origin https://github.com/YOUR_USERNAME/ProjectD.git

# Or if using SSH
git remote add origin git@github.com:YOUR_USERNAME/ProjectD.git

# Verify remote was added
git remote -v
```

## Step 5: Stage and Commit Files

```powershell
# Check current status
git status

# Add all files (respecting .gitignore)
git add .

# Check what will be committed
git status

# Commit with a message
git commit -m "Initial commit: NGO Donation Platform with Vedic Astrology"
```

## Step 6: Push to GitHub

```powershell
# Set the default branch name (if needed)
git branch -M main

# Push to GitHub
git push -u origin main
```

## Complete Command Sequence

Here's the complete sequence to run:

```powershell
# 1. Initialize git (if not done)
git init

# 2. Add remote (replace YOUR_USERNAME)
git remote add origin https://github.com/YOUR_USERNAME/ProjectD.git

# 3. Stage all files
git add .

# 4. Commit
git commit -m "Initial commit: NGO Donation Platform with Vedic Astrology features"

# 5. Set branch to main
git branch -M main

# 6. Push to GitHub
git push -u origin main
```

## Important: What NOT to Commit

Make sure these are in your `.gitignore`:

```
# Environment variables (CRITICAL - Contains secrets!)
.env
.env.local
.env.*.local

# Database files
*.db
*.db-journal
ngo_donation.db*

# Virtual environment
venv/
ENV/
env/

# Python cache
__pycache__/
*.pyc

# Docker volumes data
postgres_data/
redis_data/

# IDE settings
.vscode/
.idea/

# Logs
*.log
logs/
```

## Troubleshooting

### Error: "remote origin already exists"

```powershell
# Remove existing remote
git remote remove origin

# Add new remote
git remote add origin https://github.com/YOUR_USERNAME/ProjectD.git
```

### Error: "failed to push some refs"

```powershell
# Pull first (if repository has initial files)
git pull origin main --allow-unrelated-histories

# Then push
git push -u origin main
```

### Error: "Authentication failed"

**For HTTPS:**
```powershell
# Use Personal Access Token instead of password
# Generate token at: https://github.com/settings/tokens
# Use token as password when prompted
```

**For SSH:**
```powershell
# Generate SSH key
ssh-keygen -t ed25519 -C "your_email@example.com"

# Add to GitHub: https://github.com/settings/keys
```

## After Pushing to GitHub

### 1. Verify on GitHub

Visit: `https://github.com/YOUR_USERNAME/ProjectD`

You should see all your files!

### 2. Add Repository Description

On GitHub:
1. Click "About" (gear icon)
2. Add description: "NGO Donation Platform with Vedic Astrology Integration"
3. Add topics: `python`, `fastapi`, `postgresql`, `docker`, `vedic-astrology`, `ngo`, `donations`

### 3. Create README.md (if not exists)

Your repository should have a good README. I can create one for you.

### 4. Set Up Branch Protection (Optional)

For team collaboration:
1. Go to Settings → Branches
2. Add rule for `main` branch
3. Enable "Require pull request reviews"

## Future Git Workflow

### Daily Workflow

```powershell
# Check status
git status

# Add changes
git add .

# Commit
git commit -m "Description of changes"

# Push
git push
```

### Creating Feature Branches

```powershell
# Create and switch to new branch
git checkout -b feature/new-feature

# Make changes, commit
git add .
git commit -m "Add new feature"

# Push branch
git push -u origin feature/new-feature

# Create Pull Request on GitHub
```

## Useful Git Commands

```powershell
# View commit history
git log --oneline

# View changes
git diff

# Undo last commit (keep changes)
git reset --soft HEAD~1

# Discard local changes
git checkout -- filename

# Pull latest changes
git pull

# View branches
git branch -a

# Switch branch
git checkout branch-name

# Delete branch
git branch -d branch-name
```

## Repository Structure

Your repository will include:

```
ProjectD/
├── src/                    # Source code
├── tests/                  # Test files
├── alembic/               # Database migrations
├── scripts/               # Utility scripts
├── docker-compose.yml     # Docker configuration
├── Dockerfile            # Docker image definition
├── requirements.txt      # Python dependencies
├── .gitignore           # Git ignore rules
├── README.md            # Project documentation
└── ... (other files)
```

## Security Checklist

Before pushing, verify:

- ✅ `.env` files are in `.gitignore`
- ✅ Database files (`.db`) are excluded
- ✅ No passwords or API keys in code
- ✅ No personal information in commits
- ✅ Virtual environment (`venv/`) is excluded

## Next Steps

1. ✅ Push code to GitHub
2. ✅ Add collaborators (if team project)
3. ✅ Set up GitHub Actions for CI/CD (optional)
4. ✅ Enable GitHub Issues for bug tracking
5. ✅ Create project documentation
6. ✅ Add license file

## GitHub Features to Use

### Issues
Track bugs and features: `https://github.com/YOUR_USERNAME/ProjectD/issues`

### Projects
Organize work: `https://github.com/YOUR_USERNAME/ProjectD/projects`

### Wiki
Documentation: `https://github.com/YOUR_USERNAME/ProjectD/wiki`

### Actions
CI/CD pipelines: `https://github.com/YOUR_USERNAME/ProjectD/actions`

---

**Your code is now safely backed up on GitHub and ready for collaboration!**
