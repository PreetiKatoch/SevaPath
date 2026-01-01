# 🚀 Start Here: SevaPath Integration

## What We've Done

You asked to integrate the SevaPath React Native mobile app with your FastAPI backend. Here's what's been completed:

### ✅ Phase 1: Backend Ready (COMPLETE)
- Backend is now API-only (no HTML pages)
- CORS configured for mobile app
- All API endpoints working
- Docker simplified (removed nginx)

### ✅ Phase 2: API Configuration (COMPLETE)
- Created `SevaPath/constants/api.ts` with all API endpoints
- Created `SevaPath/services/api.service.ts` with complete API service
- Token management with AsyncStorage
- OAuth2 authentication flow
- Error handling

---

## What's Next: Phase 3

Update SevaPath screens to use the API service instead of dummy data.

**Recommended Order:**
1. Authentication (SignInContent.tsx)
2. NGO List (ngos.tsx)
3. Donations (donate.tsx)
4. History ((tabs)/history.tsx)
5. Profile ((tabs)/profile.tsx)
6. Astro Seva (AstroSeva.tsx)

---

## Quick Start

### 1. Start Backend

```powershell
# Make sure Docker is running
docker compose up -d

# Check status
docker compose ps

# Should see: backend, postgres, redis running
```

### 2. Test Backend

```powershell
# Health check
curl http://localhost:8000/health

# Should return: {"status":"healthy",...}
```

### 3. Start SevaPath

```powershell
cd SevaPath
npm install
npm start
```

### 4. Test on Device

**iOS Simulator:** Use `http://localhost:8000`

**Android Emulator:** Update `SevaPath/constants/api.ts`:
```typescript
const API_BASE_URL = 'http://10.0.2.2:8000';
```

**Physical Device:** Update with your computer's IP:
```typescript
const API_BASE_URL = 'http://192.168.x.x:8000';
```

Find your IP:
```powershell
ipconfig
```

---

## Example: Update Authentication Screen

Here's how to update `SevaPath/app/SignInContent.tsx`:

### Before (Dummy API):
```typescript
const signInApi = async (email: string, password: string) => {
  await new Promise((resolve) => setTimeout(resolve, 1500));
  // Fake implementation
};
```

### After (Real API):
```typescript
import ApiService from '../services/api.service';

const handleSignIn = async () => {
  try {
    const result = await ApiService.login(email.trim(), password.trim());
    // Token is automatically stored
    setIsLoggedIn(true);
    setUserEmail(result.user.email);
    router.replace("/(tabs)");
  } catch (error: any) {
    Alert.alert("Sign in failed", error.message);
  }
};
```

---

## Example: Update NGO List Screen

Here's how to update `SevaPath/app/ngos.tsx`:

### Before (Hardcoded Data):
```typescript
const NGOS: NGO[] = [
  { id: "gau1", name: "GauSeva Foundation", ... },
  // ...
];
```

### After (Real API):
```typescript
import ApiService from '../services/api.service';

const [ngos, setNgos] = useState([]);
const [loading, setLoading] = useState(true);

useEffect(() => {
  loadNGOs();
}, []);

const loadNGOs = async () => {
  try {
    setLoading(true);
    const data = await ApiService.getNGOs({
      limit: 20,
      cause: selectedCause === 'all' ? undefined : selectedCause
    });
    setNgos(data);
  } catch (error) {
    console.error('Failed to load NGOs:', error);
    Alert.alert('Error', 'Failed to load NGOs');
  } finally {
    setLoading(false);
  }
};
```

---

## API Service Methods Available

### Authentication
```typescript
ApiService.login(email, password)
ApiService.register(donorData)
ApiService.verifyOTP(phone_number, otp)
ApiService.logout()
```

### NGOs
```typescript
ApiService.getNGOs(params)
ApiService.getNGODetail(id)
ApiService.searchNGOs(query, filters)
ApiService.getNGODashaTags(ngoId)
```

### Donations
```typescript
ApiService.createDonation(donationData)
ApiService.getDonationHistory(params)
ApiService.getDonationDetail(id)
```

### Receipts
```typescript
ApiService.getReceipts(params)
ApiService.downloadReceipt(id)
```

### Profile
```typescript
ApiService.getDonorProfile()
ApiService.updateDonorProfile(data)
ApiService.getPrivacySettings()
ApiService.updatePrivacySettings(settings)
```

### Vedic Astrology
```typescript
ApiService.saveBirthDetails(birthData)
ApiService.getBirthDetails()
ApiService.getDashaPeriods()
ApiService.getRecommendations()
ApiService.getNavagraha NGOs(planet)
```

---

## Testing Tips

### 1. Test Backend First
```powershell
# Test health
curl http://localhost:8000/health

# Test NGO list
curl http://localhost:8000/ngos

# Test login (should fail without credentials)
curl -X POST http://localhost:8000/auth/login
```

### 2. Test API Service
Create `SevaPath/test-api.ts`:
```typescript
import ApiService from './services/api.service';

async function test() {
  try {
    const health = await ApiService.checkHealth();
    console.log('✅ Health:', health);
    
    const ngos = await ApiService.getNGOs({ limit: 5 });
    console.log('✅ NGOs:', ngos.length);
  } catch (error) {
    console.error('❌ Error:', error);
  }
}

test();
```

### 3. Test in App
Add console logs to see API responses:
```typescript
const loadNGOs = async () => {
  try {
    const data = await ApiService.getNGOs();
    console.log('NGOs loaded:', data);
    setNgos(data);
  } catch (error) {
    console.error('Error:', error);
  }
};
```

---

## Common Issues

### Issue: "Network request failed"
**Solution:** Check API_BASE_URL in `SevaPath/constants/api.ts`
- iOS Simulator: `http://localhost:8000`
- Android Emulator: `http://10.0.2.2:8000`
- Physical Device: `http://YOUR_IP:8000`

### Issue: "CORS error"
**Solution:** Backend CORS is already configured. Make sure backend is running.

### Issue: "401 Unauthorized"
**Solution:** Token expired or not stored. Check AsyncStorage:
```typescript
const token = await AsyncStorage.getItem('userToken');
console.log('Token:', token);
```

### Issue: Backend not responding
**Solution:** Check Docker containers:
```powershell
docker compose ps
docker compose logs backend
```

---

## Documentation

- **`SEVAPATH_INTEGRATION_STATUS.md`** - Overall progress tracker
- **`PHASE1_BACKEND_CHANGES_COMPLETE.md`** - Backend changes details
- **`PHASE2_SEVAPATH_CONFIGURATION_COMPLETE.md`** - API configuration details
- **`SEVAPATH_INTEGRATION_PLAN.md`** - Complete integration plan
- **`API_DOCUMENTATION.md`** - Backend API reference

---

## Need Help?

1. Check the documentation files above
2. Look at the example code in this file
3. Test backend endpoints with curl first
4. Add console.log() to debug API calls
5. Check Docker logs for backend errors

---

## Summary

✅ Backend is ready (API-only, CORS configured)
✅ API configuration created (endpoints defined)
✅ API service created (methods ready to use)
🔄 Next: Update SevaPath screens to use ApiService

**Start with authentication (SignInContent.tsx) and work your way through the screens!**

