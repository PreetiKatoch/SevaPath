# Committing ProjectD to GitHub - Complete Guide

## Repository Details
- **GitHub Username**: gitjamwal
- **Repository Name**: ProjectD
- **Full URL**: https://github.com/gitjamwal/ProjectD

---

## Prerequisites

### 1. Install Git for Windows

**Download and Install:**
1. Go to: https://git-scm.com/download/win
2. Download the latest version (64-bit recommended)
3. Run the installer
4. Use default settings (recommended)
5. Verify installation:
   ```powershell
   git --version
   ```

**Alternative - Using Winget:**
```powershell
winget install --id Git.Git -e --source winget
```

---

## Step-by-Step GitHub Setup

### Step 1: Create GitHub Repository

1. Go to: https://github.com/new
2. Fill in:
   - **Repository name**: `ProjectD`
   - **Description**: "NGO Donation Platform with Vedic Astrology Integration - FastAPI, PostgreSQL, Docker"
   - **Visibility**: Choose Private or Public
   - **DO NOT** check "Initialize with README" (we already have files)
   - **DO NOT** add .gitignore or license (we already have them)
3. Click "Create repository"

### Step 2: Verify .gitignore

Your `.gitignore` file should exclude sensitive files. Let me verify it's correct:

```powershell
Get-Content .gitignore
```

**Critical files that MUST be in .gitignore:**
- `.env`
- `.env.local`
- `*.db`
- `venv/`
- `__pycache__/`
- `ngo_donation.db*`

### Step 3: Initialize Git Repository

```powershell
# Navigate to your project directory (if not already there)
cd C:\path\to\ProjectD

# Initialize git
git init

# Check status
git status
```

### Step 4: Configure Git (First Time Only)

```powershell
# Set your name
git config --global user.name "Your Name"

# Set your email (use your GitHub email)
git config --global user.email "your.email@example.com"

# Verify configuration
git config --list
```

### Step 5: Add Remote Repository

```powershell
# Add GitHub repository as remote
git remote add origin https://github.com/gitjamwal/ProjectD.git

# Verify remote was added
git remote -v
```

### Step 6: Stage All Files

```powershell
# Add all files (respecting .gitignore)
git add .

# Check what will be committed
git status
```

**Expected output:**
- Green files = will be committed
- Red files = not tracked or ignored
- `.env`, `.env.local`, `*.db` should NOT appear (they're ignored)

### Step 7: Create First Commit

```powershell
# Commit with descriptive message
git commit -m "Initial commit: NGO Donation Platform with Vedic Astrology features

- FastAPI backend with PostgreSQL and Redis
- Docker containerization with docker-compose
- Donor and NGO management systems
- Vedic Astrology integration with Dasha calculations
- Recurring and scheduled donations with Hindu calendar
- Comprehensive API documentation
- Property-based testing with Hypothesis
- Alembic database migrations"
```

### Step 8: Set Default Branch to 'main'

```powershell
# Rename branch to main (if needed)
git branch -M main
```

### Step 9: Push to GitHub

```powershell
# Push to GitHub
git push -u origin main
```

**If you get authentication error**, see Authentication section below.

---

## Authentication Methods

### Option 1: Personal Access Token (Recommended)

1. **Generate Token:**
   - Go to: https://github.com/settings/tokens
   - Click "Generate new token" → "Generate new token (classic)"
   - Give it a name: "ProjectD Development"
   - Select scopes: `repo` (full control of private repositories)
   - Click "Generate token"
   - **COPY THE TOKEN** (you won't see it again!)

2. **Use Token as Password:**
   ```powershell
   git push -u origin main
   ```
   - Username: `gitjamwal`
   - Password: `<paste your token here>`

3. **Save Credentials (Optional):**
   ```powershell
   # Windows Credential Manager will save it
   git config --global credential.helper wincred
   ```

### Option 2: SSH Key (Advanced)

1. **Generate SSH Key:**
   ```powershell
   ssh-keygen -t ed25519 -C "your.email@example.com"
   ```
   - Press Enter for default location
   - Enter passphrase (optional)

2. **Copy Public Key:**
   ```powershell
   Get-Content ~/.ssh/id_ed25519.pub | clip
   ```

3. **Add to GitHub:**
   - Go to: https://github.com/settings/keys
   - Click "New SSH key"
   - Paste the key
   - Click "Add SSH key"

4. **Change Remote to SSH:**
   ```powershell
   git remote set-url origin git@github.com:gitjamwal/ProjectD.git
   ```

5. **Push:**
   ```powershell
   git push -u origin main
   ```

---

## Complete Command Sequence

Here's the complete sequence to run (after installing Git):

```powershell
# 1. Initialize git
git init

# 2. Configure git (first time only)
git config --global user.name "Your Name"
git config --global user.email "your.email@example.com"

# 3. Add remote
git remote add origin https://github.com/gitjamwal/ProjectD.git

# 4. Stage all files
git add .

# 5. Check what will be committed
git status

# 6. Commit
git commit -m "Initial commit: NGO Donation Platform with Vedic Astrology features"

# 7. Set branch to main
git branch -M main

# 8. Push to GitHub
git push -u origin main
```

---

## Verification

After pushing, verify on GitHub:

1. Go to: https://github.com/gitjamwal/ProjectD
2. You should see all your files!
3. Check that sensitive files are NOT there:
   - ❌ `.env` should NOT be visible
   - ❌ `.env.local` should NOT be visible
   - ❌ `ngo_donation.db` should NOT be visible
   - ❌ `venv/` folder should NOT be visible

---

## What Gets Committed

### ✅ Files That WILL Be Committed:

**Source Code:**
- `src/` - All Python source code
- `tests/` - All test files
- `alembic/` - Database migrations
- `scripts/` - Utility scripts

**Configuration:**
- `requirements.txt` - Python dependencies
- `docker-compose.yml` - Docker configuration
- `Dockerfile` - Docker image definition
- `nginx.conf` - Nginx configuration
- `alembic.ini` - Alembic configuration
- `.gitignore` - Git ignore rules

**Documentation:**
- `README.md` - Project documentation
- `*.md` files - All markdown documentation
- `GITHUB_SETUP_GUIDE.md`
- `DOCKER_DEPLOYMENT_GUIDE.md`
- etc.

**Static Files:**
- `src/static/` - CSS, JavaScript
- `src/templates/` - HTML templates

### ❌ Files That Will NOT Be Committed (Excluded by .gitignore):

**Sensitive:**
- `.env` - Environment variables with secrets
- `.env.local` - Local environment configuration
- `.env.docker` - Docker environment (if contains secrets)

**Generated:**
- `__pycache__/` - Python cache
- `*.pyc` - Compiled Python files
- `.pytest_cache/` - Pytest cache
- `.hypothesis/` - Hypothesis cache
- `.coverage` - Coverage reports
- `htmlcov/` - HTML coverage reports

**Database:**
- `*.db` - SQLite database files
- `*.db-journal` - SQLite journal files
- `ngo_donation.db*` - All database files

**Virtual Environment:**
- `venv/` - Virtual environment folder
- `ENV/` - Alternative venv name
- `env/` - Alternative venv name

**IDE:**
- `.vscode/` - VS Code settings
- `.idea/` - PyCharm settings

**OS:**
- `.DS_Store` - macOS files
- `Thumbs.db` - Windows thumbnails

---

## Troubleshooting

### Error: "remote origin already exists"

```powershell
# Remove existing remote
git remote remove origin

# Add new remote
git remote add origin https://github.com/gitjamwal/ProjectD.git
```

### Error: "failed to push some refs"

This means the remote has commits you don't have locally.

```powershell
# Pull first (if repository has initial files)
git pull origin main --allow-unrelated-histories

# Then push
git push -u origin main
```

### Error: "Authentication failed"

**For HTTPS:**
- Use Personal Access Token instead of password
- Generate at: https://github.com/settings/tokens
- Use token as password when prompted

**For SSH:**
- Make sure SSH key is added to GitHub
- Test connection: `ssh -T git@github.com`

### Error: "Permission denied (publickey)"

Your SSH key is not configured correctly.

```powershell
# Check if SSH key exists
ls ~/.ssh/

# If not, generate one
ssh-keygen -t ed25519 -C "your.email@example.com"

# Add to GitHub: https://github.com/settings/keys
```

### Large Files Warning

If you get warnings about large files:

```powershell
# Check file sizes
git ls-files | ForEach-Object { Get-Item $_ } | Sort-Object Length -Descending | Select-Object -First 20 Name, @{Name="Size(MB)";Expression={[math]::Round($_.Length/1MB,2)}}
```

Files over 100MB should be excluded or use Git LFS.

---

## After Pushing to GitHub

### 1. Add Repository Description

On GitHub:
1. Click "About" (gear icon on right side)
2. Add description: "NGO Donation Platform with Vedic Astrology Integration - FastAPI, PostgreSQL, Docker"
3. Add topics: `python`, `fastapi`, `postgresql`, `docker`, `vedic-astrology`, `ngo`, `donations`, `redis`, `alembic`
4. Add website (if you have one)
5. Click "Save changes"

### 2. Create README.md (if not exists)

Your repository should have a comprehensive README. Check if it exists:

```powershell
Get-Content README.md
```

If it doesn't exist or needs updating, I can create one for you.

### 3. Set Up Branch Protection (Optional)

For team collaboration:
1. Go to: Settings → Branches
2. Add rule for `main` branch
3. Enable:
   - "Require pull request reviews before merging"
   - "Require status checks to pass before merging"
4. Click "Create"

### 4. Enable GitHub Actions (Optional)

Create `.github/workflows/tests.yml` for automated testing:

```yaml
name: Tests

on: [push, pull_request]

jobs:
  test:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v2
      - name: Set up Python
        uses: actions/setup-python@v2
        with:
          python-version: 3.13
      - name: Install dependencies
        run: |
          pip install -r requirements.txt
      - name: Run tests
        run: |
          pytest
```

---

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

### Pulling Latest Changes

```powershell
# Pull latest changes from main
git pull origin main

# Or if you're on main branch
git pull
```

### Viewing History

```powershell
# View commit history
git log --oneline

# View changes
git diff

# View specific file history
git log --follow -- filename
```

---

## Security Checklist

Before pushing, verify:

- ✅ `.env` is in `.gitignore`
- ✅ `.env.local` is in `.gitignore`
- ✅ Database files (`.db`) are excluded
- ✅ No passwords or API keys in code
- ✅ No personal information in commits
- ✅ Virtual environment (`venv/`) is excluded
- ✅ `__pycache__/` is excluded
- ✅ Test database files are excluded

**Double-check with:**
```powershell
# See what will be committed
git status

# See ignored files
git status --ignored
```

---

## Repository Structure

Your repository will include:

```
ProjectD/
├── .github/              # GitHub Actions (optional)
├── .kiro/               # Kiro specs and settings
├── alembic/             # Database migrations
│   └── versions/        # Migration files
├── scripts/             # Utility scripts
│   ├── aws-setup.sh
│   ├── deploy.sh
│   └── ...
├── src/                 # Source code
│   ├── api/            # API routes
│   ├── models/         # Database models
│   ├── schemas/        # Pydantic schemas
│   ├── services/       # Business logic
│   ├── static/         # CSS, JavaScript
│   ├── templates/      # HTML templates
│   └── utils/          # Utility functions
├── tests/              # Test files
├── .dockerignore       # Docker ignore rules
├── .gitignore          # Git ignore rules
├── alembic.ini         # Alembic configuration
├── docker-compose.yml  # Docker Compose configuration
├── Dockerfile          # Docker image definition
├── nginx.conf          # Nginx configuration
├── requirements.txt    # Python dependencies
├── README.md           # Project documentation
└── ... (other files)
```

---

## Next Steps After Pushing

1. ✅ Verify all files are on GitHub
2. ✅ Add repository description and topics
3. ✅ Create comprehensive README.md (if needed)
4. ✅ Set up branch protection (optional)
5. ✅ Enable GitHub Actions for CI/CD (optional)
6. ✅ Add collaborators (if team project)
7. ✅ Create GitHub Issues for bug tracking
8. ✅ Set up GitHub Projects for task management

---

## Quick Reference Commands

```powershell
# Status
git status                          # Check current status
git log --oneline                   # View commit history
git remote -v                       # View remote repositories

# Staging
git add .                           # Stage all changes
git add filename                    # Stage specific file
git reset filename                  # Unstage file

# Committing
git commit -m "message"             # Commit with message
git commit --amend                  # Amend last commit

# Pushing/Pulling
git push                            # Push to remote
git pull                            # Pull from remote
git fetch                           # Fetch without merging

# Branching
git branch                          # List branches
git branch name                     # Create branch
git checkout name                   # Switch branch
git checkout -b name                # Create and switch
git merge name                      # Merge branch

# Undoing
git reset --soft HEAD~1             # Undo last commit (keep changes)
git reset --hard HEAD~1             # Undo last commit (discard changes)
git checkout -- filename            # Discard file changes
```

---

## Support

If you encounter issues:

1. Check this guide's Troubleshooting section
2. Check GitHub documentation: https://docs.github.com
3. Check Git documentation: https://git-scm.com/doc
4. Ask for help with specific error messages

---

**Your code will be safely backed up on GitHub and ready for collaboration!**
