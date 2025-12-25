# Fix Vedicastro Installation Script
# Automated script to resolve C++ compilation issues

Write-Host "========================================" -ForegroundColor Cyan
Write-Host "Vedicastro Installation Fix" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""

# Activate virtual environment
Write-Host "Activating virtual environment..." -ForegroundColor Yellow
& ".\venv\Scripts\Activate.ps1"

# Check Python version
Write-Host ""
Write-Host "Checking Python version..." -ForegroundColor Yellow
$pythonVersion = python --version
Write-Host "  $pythonVersion" -ForegroundColor White

# Check if vedicastro is already installed
Write-Host ""
Write-Host "Checking current installation..." -ForegroundColor Yellow
$vedicastroInstalled = pip list | Select-String -Pattern "vedicastro" -Quiet
$geopyInstalled = pip list | Select-String -Pattern "geopy" -Quiet

if ($vedicastroInstalled) {
    Write-Host "  ✓ vedicastro is already installed" -ForegroundColor Green
} else {
    Write-Host "  ✗ vedicastro is NOT installed" -ForegroundColor Red
}

if ($geopyInstalled) {
    Write-Host "  ✓ geopy is already installed" -ForegroundColor Green
} else {
    Write-Host "  ✗ geopy is NOT installed" -ForegroundColor Red
}

# If both are installed, we're done
if ($vedicastroInstalled -and $geopyInstalled) {
    Write-Host ""
    Write-Host "✓ All required libraries are installed!" -ForegroundColor Green
    Write-Host ""
    Write-Host "Verifying imports..." -ForegroundColor Yellow
    python -c "import vedicastro; import geopy; print('✓ All imports successful')"
    exit 0
}

Write-Host ""
Write-Host "========================================" -ForegroundColor Cyan
Write-Host "Installation Options" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""

Write-Host "Choose a solution:" -ForegroundColor Yellow
Write-Host ""
Write-Host "1. Try installing with pip (may fail without C++ compiler)" -ForegroundColor White
Write-Host "2. Install geopy only (skip vedicastro for now)" -ForegroundColor White
Write-Host "3. Show instructions for C++ Build Tools" -ForegroundColor White
Write-Host "4. Show instructions for Python downgrade" -ForegroundColor White
Write-Host "5. Show instructions for Docker setup" -ForegroundColor White
Write-Host "6. Exit" -ForegroundColor White
Write-Host ""

$choice = Read-Host "Enter your choice (1-6)"

switch ($choice) {
    "1" {
        Write-Host ""
        Write-Host "Attempting to install vedicastro and geopy..." -ForegroundColor Yellow
        Write-Host ""
        
        # Try installing geopy first (should work)
        if (-not $geopyInstalled) {
            Write-Host "Installing geopy..." -ForegroundColor Cyan
            pip install geopy==2.4.1
        }
        
        # Try installing vedicastro (may fail)
        if (-not $vedicastroInstalled) {
            Write-Host ""
            Write-Host "Installing vedicastro (this may take a while)..." -ForegroundColor Cyan
            pip install vedicastro==0.2.1
            
            if ($LASTEXITCODE -ne 0) {
                Write-Host ""
                Write-Host "✗ Installation failed!" -ForegroundColor Red
                Write-Host ""
                Write-Host "This is expected if you don't have C++ Build Tools installed." -ForegroundColor Yellow
                Write-Host ""
                Write-Host "Next steps:" -ForegroundColor Cyan
                Write-Host "  1. Install C++ Build Tools (see FIX_VEDICASTRO_INSTALLATION.md)" -ForegroundColor White
                Write-Host "  2. Or downgrade to Python 3.12 (recommended)" -ForegroundColor White
                Write-Host "  3. Or use Docker (best for production)" -ForegroundColor White
                Write-Host ""
                Write-Host "Run this script again and choose option 3, 4, or 5 for instructions." -ForegroundColor Yellow
            } else {
                Write-Host ""
                Write-Host "✓ Installation successful!" -ForegroundColor Green
                Write-Host ""
                Write-Host "Verifying..." -ForegroundColor Yellow
                python -c "import vedicastro; import geopy; print('✓ All imports successful')"
            }
        }
    }
    
    "2" {
        Write-Host ""
        Write-Host "Installing geopy only..." -ForegroundColor Yellow
        pip install geopy==2.4.1
        
        Write-Host ""
        Write-Host "✓ geopy installed successfully" -ForegroundColor Green
        Write-Host ""
        Write-Host "Note: Vedic Astrology features will not work without vedicastro." -ForegroundColor Yellow
        Write-Host "The rest of your application will work normally." -ForegroundColor White
        Write-Host ""
        Write-Host "To install vedicastro later, run this script again and choose option 1." -ForegroundColor Cyan
    }
    
    "3" {
        Write-Host ""
        Write-Host "========================================" -ForegroundColor Cyan
        Write-Host "C++ Build Tools Installation" -ForegroundColor Cyan
        Write-Host "========================================" -ForegroundColor Cyan
        Write-Host ""
        Write-Host "Step 1: Download Build Tools" -ForegroundColor Yellow
        Write-Host "  Visit: https://visualstudio.microsoft.com/visual-cpp-build-tools/" -ForegroundColor White
        Write-Host "  Download: Build Tools for Visual Studio 2022" -ForegroundColor White
        Write-Host ""
        Write-Host "Step 2: Install Components" -ForegroundColor Yellow
        Write-Host "  Select these in the installer:" -ForegroundColor White
        Write-Host "    ✓ Desktop development with C++" -ForegroundColor Green
        Write-Host "    ✓ MSVC v143 - VS 2022 C++ x64/x86 build tools" -ForegroundColor Green
        Write-Host "    ✓ Windows 10/11 SDK" -ForegroundColor Green
        Write-Host ""
        Write-Host "Step 3: After Installation" -ForegroundColor Yellow
        Write-Host "  1. Restart your computer" -ForegroundColor White
        Write-Host "  2. Run this script again and choose option 1" -ForegroundColor White
        Write-Host ""
        Write-Host "Note: This requires ~7GB disk space and takes 10-15 minutes." -ForegroundColor Gray
        Write-Host ""
        Write-Host "Opening download page in browser..." -ForegroundColor Cyan
        Start-Process "https://visualstudio.microsoft.com/visual-cpp-build-tools/"
    }
    
    "4" {
        Write-Host ""
        Write-Host "========================================" -ForegroundColor Cyan
        Write-Host "Python Downgrade Instructions" -ForegroundColor Cyan
        Write-Host "========================================" -ForegroundColor Cyan
        Write-Host ""
        Write-Host "Current Python version: $pythonVersion" -ForegroundColor Yellow
        Write-Host "Recommended version: Python 3.12.x" -ForegroundColor Green
        Write-Host ""
        Write-Host "Step 1: Download Python 3.12" -ForegroundColor Yellow
        Write-Host "  Visit: https://www.python.org/downloads/" -ForegroundColor White
        Write-Host "  Download: Python 3.12.x (latest 3.12 version)" -ForegroundColor White
        Write-Host "  Install: Check 'Add to PATH' during installation" -ForegroundColor White
        Write-Host ""
        Write-Host "Step 2: Recreate Virtual Environment" -ForegroundColor Yellow
        Write-Host "  Run these commands:" -ForegroundColor White
        Write-Host ""
        Write-Host "    # Remove old virtual environment" -ForegroundColor Gray
        Write-Host "    Remove-Item -Recurse -Force venv" -ForegroundColor Cyan
        Write-Host ""
        Write-Host "    # Create new venv with Python 3.12" -ForegroundColor Gray
        Write-Host "    py -3.12 -m venv venv" -ForegroundColor Cyan
        Write-Host ""
        Write-Host "    # Activate new venv" -ForegroundColor Gray
        Write-Host "    .\venv\Scripts\Activate.ps1" -ForegroundColor Cyan
        Write-Host ""
        Write-Host "    # Install all dependencies" -ForegroundColor Gray
        Write-Host "    pip install -r requirements.txt" -ForegroundColor Cyan
        Write-Host ""
        Write-Host "Note: This is the most reliable solution for Windows." -ForegroundColor Green
        Write-Host ""
        Write-Host "Opening Python downloads page in browser..." -ForegroundColor Cyan
        Start-Process "https://www.python.org/downloads/"
    }
    
    "5" {
        Write-Host ""
        Write-Host "========================================" -ForegroundColor Cyan
        Write-Host "Docker Setup Instructions" -ForegroundColor Cyan
        Write-Host "========================================" -ForegroundColor Cyan
        Write-Host ""
        Write-Host "Docker avoids all Windows compilation issues!" -ForegroundColor Green
        Write-Host ""
        Write-Host "Step 1: Install Docker Desktop" -ForegroundColor Yellow
        Write-Host "  Visit: https://www.docker.com/products/docker-desktop" -ForegroundColor White
        Write-Host "  Download: Docker Desktop for Windows" -ForegroundColor White
        Write-Host "  Install: Follow the installer" -ForegroundColor White
        Write-Host "  Restart: Restart your computer after installation" -ForegroundColor White
        Write-Host ""
        Write-Host "Step 2: Start Your Application" -ForegroundColor Yellow
        Write-Host "  Run this command:" -ForegroundColor White
        Write-Host ""
        Write-Host "    .\docker-start.ps1" -ForegroundColor Cyan
        Write-Host ""
        Write-Host "  This will:" -ForegroundColor White
        Write-Host "    ✓ Generate secure keys" -ForegroundColor Green
        Write-Host "    ✓ Build Docker images" -ForegroundColor Green
        Write-Host "    ✓ Start all services (Backend, PostgreSQL, Redis, Nginx)" -ForegroundColor Green
        Write-Host "    ✓ Run database migrations" -ForegroundColor Green
        Write-Host ""
        Write-Host "Step 3: Access Your Application" -ForegroundColor Yellow
        Write-Host "  Frontend: http://localhost" -ForegroundColor White
        Write-Host "  Backend:  http://localhost:8000" -ForegroundColor White
        Write-Host "  API Docs: http://localhost:8000/docs" -ForegroundColor White
        Write-Host ""
        Write-Host "Benefits:" -ForegroundColor Cyan
        Write-Host "  ✓ No C++ compiler needed" -ForegroundColor Green
        Write-Host "  ✓ Identical to AWS production environment" -ForegroundColor Green
        Write-Host "  ✓ All dependencies pre-installed" -ForegroundColor Green
        Write-Host "  ✓ Easy to reset/rebuild" -ForegroundColor Green
        Write-Host ""
        Write-Host "Opening Docker Desktop download page in browser..." -ForegroundColor Cyan
        Start-Process "https://www.docker.com/products/docker-desktop"
    }
    
    "6" {
        Write-Host ""
        Write-Host "Exiting..." -ForegroundColor Yellow
        exit 0
    }
    
    default {
        Write-Host ""
        Write-Host "Invalid choice. Please run the script again." -ForegroundColor Red
        exit 1
    }
}

Write-Host ""
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""
Write-Host "For more details, see: FIX_VEDICASTRO_INSTALLATION.md" -ForegroundColor Cyan
Write-Host ""
