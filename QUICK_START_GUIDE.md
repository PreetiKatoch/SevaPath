# Quick Start Guide - NGO Donation Platform

## 🚀 Getting Started in 3 Steps

### Step 1: Install Dependencies
```bash
pip install -r requirements.txt
```

### Step 2: Initialize Database
```bash
alembic upgrade head
```

### Step 3: Start the Server

**Choose your preferred method:**

#### A. Regular Terminal (Development)
```bash
python -m src.main
```

#### B. Batch File (Windows - Easy)
```cmd
run_server.bat
```

#### C. Background (PowerShell - Keeps Running)
```powershell
.\start_server.ps1
```

## 🌐 Access the Platform

Once the server is running, open your browser to:

**Main Application:** http://localhost:8000

**API Documentation:** http://localhost:8000/docs

**Health Check:** http://localhost:8000/health

## 📱 Using the Donor Interface

### 1. Register a New Account
- Go to: http://localhost:8000/register
- Fill in your details (PAN, Aadhaar, phone, etc.)
- Submit and receive OTP

### 2. Login
- Go to: http://localhost:8000/login
- Enter your phone number and password
- Access your dashboard

### 3. Find NGOs
- Go to: http://localhost:8000/search
- Use filters (cause, location)
- View NGO ratings
- Scan QR codes for verification

### 4. Make a Donation
- Select an NGO
- Choose one-time or recurring
- Enter amount
- Complete payment

### 5. View Receipts
- Go to: http://localhost:8000/receipts
- Download tax receipts
- Bulk download available

## 🛑 Stopping the Server

### If running in terminal:
Press `Ctrl + C`

### If running in background:
```powershell
.\stop_server.ps1
```

## 🔧 Troubleshooting

### Port Already in Use
```powershell
# Check what's using port 8000
Get-NetTCPConnection -LocalPort 8000

# Kill the process
Stop-Process -Id <ProcessId>
```

### Database Issues
```bash
# Reset database
alembic downgrade base
alembic upgrade head
```

### Redis Not Running
```bash
# Start Redis (if installed)
redis-server
```

## 📚 More Information

- **Full Background Running Guide:** [RUNNING_IN_BACKGROUND.md](RUNNING_IN_BACKGROUND.md)
- **UI Implementation Details:** [DONOR_UI_IMPLEMENTATION_SUMMARY.md](DONOR_UI_IMPLEMENTATION_SUMMARY.md)
- **API Integration:** [UI_API_INTEGRATION_SUMMARY.md](UI_API_INTEGRATION_SUMMARY.md)
- **Setup Guide:** [SETUP_GUIDE.md](SETUP_GUIDE.md)

## 🎯 Key Features

✅ Donor registration and authentication  
✅ NGO search with ratings  
✅ Fraud detection (QR/VPA verification)  
✅ One-time and recurring donations  
✅ Automated tax receipts  
✅ Privacy controls  
✅ Dispute reporting  
✅ Transaction history  

## 🔐 Default Test Credentials

After running seed data:
- **Phone:** +919876543210
- **Password:** donor123

## 📞 Support

For issues or questions:
1. Check the troubleshooting section above
2. Review the detailed documentation
3. Check server logs for errors
4. Ensure all dependencies are installed

---

**Happy Donating! 🎉**
