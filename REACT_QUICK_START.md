# React Integration Quick Start

## 1. Setup (5 minutes)

```bash
# Create React app
npm create vite@latest ngo-frontend -- --template react-ts
cd ngo-frontend

# Install dependencies
npm install axios react-router-dom @tanstack/react-query
npm install react-hook-form date-fns react-hot-toast

# Create .env file
echo "REACT_APP_API_BASE_URL=http://localhost:8000" > .env
```

## 2. Copy API Client

Create `src/services/api.ts` - copy from REACT_INTEGRATION_GUIDE.md section 2

## 3. Copy Types

Create `src/types/api.ts` - copy from REACT_INTEGRATION_GUIDE.md section 7

## 4. Setup Auth Context

Create `src/contexts/AuthContext.tsx` - copy from REACT_INTEGRATION_GUIDE.md section 3

## 5. Setup React Query

In `src/main.tsx`:

```typescript
import { QueryClient, QueryClientProvider } from '@tanstack/react-query';
import { AuthProvider } from './contexts/AuthContext';

const queryClient = new QueryClient();

ReactDOM.createRoot(document.getElementById('root')!).render(
  <React.StrictMode>
    <QueryClientProvider client={queryClient}>
      <AuthProvider>
        <App />
      </AuthProvider>
    </QueryClientProvider>
  </React.StrictMode>
);
```

## 6. Example: Login Component

```typescript
import { useState } from 'react';
import { useAuth } from '../contexts/AuthContext';
import { useNavigate } from 'react-router-dom';

export const LoginPage = () => {
  const [phone, setPhone] = useState('');
  const [password, setPassword] = useState('');
  const { login } = useAuth();
  const navigate = useNavigate();

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    try {
      await login(phone, password);
      navigate('/dashboard');
    } catch (error) {
      alert('Login failed');
    }
  };

  return (
    <form onSubmit={handleSubmit}>
      <input value={phone} onChange={e => setPhone(e.target.value)} />
      <input type="password" value={password} onChange={e => setPassword(e.target.value)} />
      <button type="submit">Login</button>
    </form>
  );
};
```

## 7. Example: Fetch Donations

```typescript
import { useQuery } from '@tanstack/react-query';
import apiClient from '../services/api';

export const DonationsPage = () => {
  const { data, isLoading } = useQuery({
    queryKey: ['donations'],
    queryFn: () => apiClient.getDonationHistory(),
  });

  if (isLoading) return <div>Loading...</div>;

  return (
    <div>
      {data?.donations.map(donation => (
        <div key={donation.id}>
          <p>{donation.ngo_name}</p>
          <p>₹{donation.amount}</p>
        </div>
      ))}
    </div>
  );
};
```

## 8. Run Both Servers

**Terminal 1 (Backend):**
```bash
python -m uvicorn src.main:app --reload
```

**Terminal 2 (Frontend):**
```bash
npm run dev
```

Visit: http://localhost:5173

## Key Files Structure

```
src/
├── services/
│   └── api.ts              # API client
├── types/
│   └── api.ts              # TypeScript types
├── contexts/
│   └── AuthContext.tsx     # Auth state
├── hooks/
│   ├── useDonations.ts     # Donation hooks
│   └── useNGOs.ts          # NGO hooks
├── pages/
│   ├── LoginPage.tsx
│   ├── DashboardPage.tsx
│   └── ...
└── main.tsx                # App entry
```

## Common API Calls

```typescript
// Login
await apiClient.login(phone, password);

// Search NGOs
const ngos = await apiClient.searchNGOs({ text: 'education' });

// Create donation
const donation = await apiClient.createOneTimeDonation({
  ngo_id: 'ngo-123',
  amount: 1000,
  currency: 'INR',
  payment_method: 'UPI_VPA',
  is_anonymous: false,
});

// Get recurring donations
const recurring = await apiClient.getRecurringDonations();

// Update recurring donation
await apiClient.updateRecurringDonation('donation-id', {
  amount: 2000,
  status: 'active',
});
```

## Next Steps

1. Read full guide: `REACT_INTEGRATION_GUIDE.md`
2. Check API reference: `API_DOCUMENTATION.md`
3. Implement remaining pages
4. Add error handling
5. Style with UI library (MUI/Ant Design)
