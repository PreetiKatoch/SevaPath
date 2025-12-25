# React Frontend Integration Guide

## Overview

This guide shows how to integrate a React frontend application with the NGO Donation Platform backend APIs. The backend is a FastAPI application with JWT authentication.

## Table of Contents

1. [Project Setup](#project-setup)
2. [API Client Setup](#api-client-setup)
3. [Authentication](#authentication)
4. [API Integration Examples](#api-integration-examples)
5. [State Management](#state-management)
6. [Error Handling](#error-handling)
7. [TypeScript Types](#typescript-types)

---

## 1. Project Setup

### Create React App

```bash
# Using Create React App with TypeScript
npx create-react-app ngo-donation-frontend --template typescript

# Or using Vite (recommended for better performance)
npm create vite@latest ngo-donation-frontend -- --template react-ts

cd ngo-donation-frontend
```

### Install Dependencies

```bash
# Core dependencies
npm install axios react-router-dom

# State management (choose one)
npm install @tanstack/react-query  # Recommended for API state
# OR
npm install zustand  # For global state

# UI libraries (optional)
npm install @mui/material @emotion/react @emotion/styled
# OR
npm install antd

# Form handling
npm install react-hook-form

# Date handling
npm install date-fns

# TypeScript types
npm install -D @types/node
```

### Environment Configuration

Create `.env` file in your React project root:

```env
# Development
REACT_APP_API_BASE_URL=http://localhost:8000

# Production
# REACT_APP_API_BASE_URL=https://api.yourngodomain.com
```

---

## 2. API Client Setup

### Create API Client (`src/services/api.ts`)

```typescript
import axios, { AxiosInstance, AxiosRequestConfig, AxiosError } from 'axios';

const API_BASE_URL = process.env.REACT_APP_API_BASE_URL || 'http://localhost:8000';

class APIClient {
  private client: AxiosInstance;
  private token: string | null = null;

  constructor() {
    this.client = axios.create({
      baseURL: API_BASE_URL,
      headers: {
        'Content-Type': 'application/json',
      },
    });

    // Load token from localStorage
    this.token = localStorage.getItem('auth_token');
    
    // Request interceptor to add auth token
    this.client.interceptors.request.use(
      (config) => {
        if (this.token) {
          config.headers.Authorization = `Bearer ${this.token}`;
        }
        return config;
      },
      (error) => Promise.reject(error)
    );

    // Response interceptor for error handling

    this.client.interceptors.response.use(
      (response) => response,
      (error: AxiosError) => {
        if (error.response?.status === 401) {
          // Token expired or invalid
          this.clearToken();
          window.location.href = '/login';
        }
        return Promise.reject(error);
      }
    );
  }

  setToken(token: string | null) {
    this.token = token;
    if (token) {
      localStorage.setItem('auth_token', token);
    } else {
      localStorage.removeItem('auth_token');
    }
  }

  clearToken() {
    this.setToken(null);
  }

  getToken() {
    return this.token;
  }

  // Generic request method
  async request<T>(config: AxiosRequestConfig): Promise<T> {
    const response = await this.client.request<T>(config);
    return response.data;
  }

  // Authentication
  async login(phoneNumber: string, password: string) {
    const response = await this.client.post('/auth/donor/login', {
      phone_number: phoneNumber,
      password: password,
    });
    this.setToken(response.data.access_token);
    return response.data;
  }

  async register(data: RegisterData) {
    return this.request({
      method: 'POST',
      url: '/donors/register',
      data,
    });
  }

  logout() {
    this.clearToken();
  }

  async getCurrentUser() {
    return this.request<DonorProfile>({
      method: 'GET',
      url: '/donors/me',
    });
  }


  // NGO Search & Discovery
  async searchNGOs(params: SearchParams) {
    return this.request<SearchResponse>({
      method: 'GET',
      url: '/search/ngos',
      params,
    });
  }

  async getNGO(ngoId: string) {
    return this.request<NGO>({
      method: 'GET',
      url: `/ngo/${ngoId}`,
    });
  }

  async getNGORating(ngoId: string) {
    return this.request<NGORating>({
      method: 'GET',
      url: `/api/ratings/ngo/${ngoId}`,
    });
  }

  // Donations
  async createOneTimeDonation(data: OneTimeDonationRequest) {
    return this.request<Donation>({
      method: 'POST',
      url: '/api/donations/one-time',
      data,
    });
  }

  async createScheduledDonation(data: ScheduledDonationRequest) {
    return this.request<ScheduledDonation>({
      method: 'POST',
      url: '/api/donations/scheduled',
      data,
    });
  }

  async createRecurringDonation(data: RecurringDonationRequest) {
    return this.request<RecurringDonation>({
      method: 'POST',
      url: '/api/donations/recurring',
      data,
    });
  }

  async getDonationHistory(params?: DonationHistoryParams) {
    return this.request<DonationHistoryResponse>({
      method: 'GET',
      url: '/api/donations',
      params,
    });
  }

  async getScheduledDonations() {
    return this.request<ScheduledDonation[]>({
      method: 'GET',
      url: '/api/donations/scheduled',
    });
  }


  async getRecurringDonations() {
    return this.request<RecurringDonation[]>({
      method: 'GET',
      url: '/api/donations/recurring',
    });
  }

  async updateRecurringDonation(id: string, data: UpdateRecurringDonationRequest) {
    return this.request<RecurringDonation>({
      method: 'PUT',
      url: `/api/donations/recurring/${id}`,
      data,
    });
  }

  async cancelRecurringDonation(id: string) {
    return this.request<RecurringDonation>({
      method: 'DELETE',
      url: `/api/donations/recurring/${id}`,
    });
  }

  async cancelScheduledDonation(id: string) {
    return this.request<ScheduledDonation>({
      method: 'DELETE',
      url: `/api/donations/scheduled/${id}`,
    });
  }

  // Calendar Conversion
  async convertHinduToGregorian(month: number, day: number, year?: number) {
    return this.request<HinduToGregorianResponse>({
      method: 'POST',
      url: '/api/calendar/hindu-to-gregorian',
      data: { month, day, year },
    });
  }

  async convertGregorianToHindu(date: string) {
    return this.request<GregorianToHinduResponse>({
      method: 'POST',
      url: '/api/calendar/gregorian-to-hindu',
      data: { date },
    });
  }

  // Payment
  async initiatePayment(donationId: string) {
    return this.request<PaymentSession>({
      method: 'POST',
      url: `/api/payments/initiate/${donationId}`,
    });
  }


  // Receipts
  async getReceipts(params?: ReceiptParams) {
    return this.request<Receipt[]>({
      method: 'GET',
      url: '/api/receipts',
      params,
    });
  }

  async downloadReceipt(receiptId: string) {
    const response = await this.client.get(`/api/receipts/${receiptId}/download`, {
      responseType: 'blob',
    });
    
    // Create download link
    const url = window.URL.createObjectURL(new Blob([response.data]));
    const link = document.createElement('a');
    link.href = url;
    link.setAttribute('download', `receipt_${receiptId}.pdf`);
    document.body.appendChild(link);
    link.click();
    link.remove();
    window.URL.revokeObjectURL(url);
  }

  // Privacy Settings
  async updatePrivacySettings(settings: PrivacySettings) {
    return this.request<PrivacySettings>({
      method: 'PUT',
      url: '/donors/me/privacy',
      data: settings,
    });
  }

  async getPrivacySettings() {
    return this.request<PrivacySettings>({
      method: 'GET',
      url: '/donors/me/privacy',
    });
  }

  // Fraud Detection
  async verifyQRCode(qrData: string) {
    return this.request<QRVerificationResponse>({
      method: 'POST',
      url: '/fraud/verify-qr',
      data: { qr_data: qrData },
    });
  }

  async verifyVPA(vpa: string) {
    return this.request<VPAVerificationResponse>({
      method: 'POST',
      url: '/fraud/verify-vpa',
      data: { vpa },
    });
  }
}

// Export singleton instance
export const apiClient = new APIClient();
export default apiClient;
```

---

## 3. Authentication

### Auth Context (`src/contexts/AuthContext.tsx`)

```typescript
import React, { createContext, useContext, useState, useEffect } from 'react';
import apiClient from '../services/api';

interface AuthContextType {
  user: DonorProfile | null;
  isAuthenticated: boolean;
  isLoading: boolean;
  login: (phoneNumber: string, password: string) => Promise<void>;
  register: (data: RegisterData) => Promise<void>;
  logout: () => void;
}

const AuthContext = createContext<AuthContextType | undefined>(undefined);

export const AuthProvider: React.FC<{ children: React.ReactNode }> = ({ children }) => {
  const [user, setUser] = useState<DonorProfile | null>(null);
  const [isLoading, setIsLoading] = useState(true);

  useEffect(() => {
    // Check if user is already logged in
    const initAuth = async () => {
      const token = apiClient.getToken();
      if (token) {
        try {
          const userData = await apiClient.getCurrentUser();
          setUser(userData);
        } catch (error) {
          console.error('Failed to fetch user:', error);
          apiClient.clearToken();
        }
      }
      setIsLoading(false);
    };

    initAuth();
  }, []);

  const login = async (phoneNumber: string, password: string) => {
    const response = await apiClient.login(phoneNumber, password);
    const userData = await apiClient.getCurrentUser();
    setUser(userData);
  };

  const register = async (data: RegisterData) => {
    await apiClient.register(data);
    // Auto-login after registration
    await login(data.phone_number, data.password);
  };

  const logout = () => {
    apiClient.logout();
    setUser(null);
  };

  return (
    <AuthContext.Provider
      value={{
        user,
        isAuthenticated: !!user,
        isLoading,
        login,
        register,
        logout,
      }}
    >
      {children}
    </AuthContext.Provider>
  );
};

export const useAuth = () => {
  const context = useContext(AuthContext);
  if (!context) {
    throw new Error('useAuth must be used within AuthProvider');
  }
  return context;
};
```


### Protected Route Component

```typescript
import { Navigate } from 'react-router-dom';
import { useAuth } from '../contexts/AuthContext';

export const ProtectedRoute: React.FC<{ children: React.ReactNode }> = ({ children }) => {
  const { isAuthenticated, isLoading } = useAuth();

  if (isLoading) {
    return <div>Loading...</div>;
  }

  if (!isAuthenticated) {
    return <Navigate to="/login" replace />;
  }

  return <>{children}</>;
};
```

---

## 4. API Integration Examples

### Login Component

```typescript
import React, { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { useAuth } from '../contexts/AuthContext';

export const LoginPage: React.FC = () => {
  const [phoneNumber, setPhoneNumber] = useState('');
  const [password, setPassword] = useState('');
  const [error, setError] = useState('');
  const [loading, setLoading] = useState(false);
  
  const { login } = useAuth();
  const navigate = useNavigate();

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setError('');
    setLoading(true);

    try {
      await login(phoneNumber, password);
      navigate('/dashboard');
    } catch (err: any) {
      setError(err.response?.data?.detail || 'Login failed');
    } finally {
      setLoading(false);
    }
  };

  return (
    <form onSubmit={handleSubmit}>
      <input
        type="tel"
        placeholder="Phone Number"
        value={phoneNumber}
        onChange={(e) => setPhoneNumber(e.target.value)}
        required
      />
      <input
        type="password"
        placeholder="Password"
        value={password}
        onChange={(e) => setPassword(e.target.value)}
        required
      />
      {error && <div className="error">{error}</div>}
      <button type="submit" disabled={loading}>
        {loading ? 'Logging in...' : 'Login'}
      </button>
    </form>
  );
};
```


### NGO Search Component with React Query

```typescript
import { useQuery } from '@tanstack/react-query';
import apiClient from '../services/api';

export const NGOSearchPage: React.FC = () => {
  const [searchText, setSearchText] = useState('');
  const [causes, setCauses] = useState<string[]>([]);

  const { data, isLoading, error } = useQuery({
    queryKey: ['ngos', searchText, causes],
    queryFn: () => apiClient.searchNGOs({
      text: searchText,
      causes: causes,
      page: 1,
      page_size: 20,
    }),
    enabled: true, // Always fetch
  });

  return (
    <div>
      <input
        type="text"
        placeholder="Search NGOs..."
        value={searchText}
        onChange={(e) => setSearchText(e.target.value)}
      />
      
      {isLoading && <div>Loading...</div>}
      {error && <div>Error: {error.message}</div>}
      
      {data?.results.map((ngo) => (
        <div key={ngo.id}>
          <h3>{ngo.name}</h3>
          <p>{ngo.description}</p>
        </div>
      ))}
    </div>
  );
};
```

### Create Donation Component

```typescript
import { useState } from 'react';
import { useMutation } from '@tanstack/react-query';
import { useNavigate } from 'react-router-dom';
import apiClient from '../services/api';

export const CreateDonationPage: React.FC = () => {
  const navigate = useNavigate();
  const [formData, setFormData] = useState({
    ngo_id: '',
    amount: 0,
    payment_method: 'UPI_VPA',
    is_anonymous: false,
  });

  const createDonationMutation = useMutation({
    mutationFn: (data: OneTimeDonationRequest) => 
      apiClient.createOneTimeDonation(data),
    onSuccess: async (donation) => {
      // Initiate payment
      const paymentSession = await apiClient.initiatePayment(donation.id);
      window.location.href = paymentSession.payment_url;
    },
    onError: (error: any) => {
      alert(error.response?.data?.detail || 'Failed to create donation');
    },
  });

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    createDonationMutation.mutate(formData);
  };

  return (
    <form onSubmit={handleSubmit}>
      <input
        type="number"
        placeholder="Amount"
        value={formData.amount}
        onChange={(e) => setFormData({ ...formData, amount: Number(e.target.value) })}
        required
      />
      <select
        value={formData.payment_method}
        onChange={(e) => setFormData({ ...formData, payment_method: e.target.value })}
      >
        <option value="UPI_VPA">UPI</option>
        <option value="CREDIT_CARD">Credit Card</option>
        <option value="DEBIT_CARD">Debit Card</option>
      </select>
      <button type="submit" disabled={createDonationMutation.isPending}>
        {createDonationMutation.isPending ? 'Processing...' : 'Donate Now'}
      </button>
    </form>
  );
};
```


### Recurring Donations List Component

```typescript
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query';
import apiClient from '../services/api';

export const RecurringDonationsPage: React.FC = () => {
  const queryClient = useQueryClient();

  const { data: donations, isLoading } = useQuery({
    queryKey: ['recurring-donations'],
    queryFn: () => apiClient.getRecurringDonations(),
  });

  const cancelMutation = useMutation({
    mutationFn: (id: string) => apiClient.cancelRecurringDonation(id),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['recurring-donations'] });
      alert('Recurring donation cancelled successfully');
    },
  });

  if (isLoading) return <div>Loading...</div>;

  return (
    <div>
      <h2>Recurring Donations</h2>
      {donations?.map((donation) => (
        <div key={donation.id}>
          <h3>{donation.ngo_name}</h3>
          <p>Amount: ₹{donation.amount}</p>
          <p>Frequency: {donation.frequency}</p>
          <p>Next Payment: {donation.next_payment_date}</p>
          <p>Status: {donation.status}</p>
          <button
            onClick={() => cancelMutation.mutate(donation.id)}
            disabled={cancelMutation.isPending}
          >
            Cancel
          </button>
        </div>
      ))}
    </div>
  );
};
```

### Hindu Calendar Date Picker Component

```typescript
import { useState, useEffect } from 'react';
import apiClient from '../services/api';

export const HinduCalendarPicker: React.FC<{
  onDateSelect: (gregorianDate: string) => void;
}> = ({ onDateSelect }) => {
  const [hinduMonth, setHinduMonth] = useState(1);
  const [hinduDay, setHinduDay] = useState(1);
  const [gregorianPreview, setGregorianPreview] = useState('');

  useEffect(() => {
    const convertDate = async () => {
      try {
        const result = await apiClient.convertHinduToGregorian(hinduMonth, hinduDay);
        setGregorianPreview(result.gregorian_date);
        onDateSelect(result.gregorian_date);
      } catch (error) {
        console.error('Failed to convert date:', error);
      }
    };

    convertDate();
  }, [hinduMonth, hinduDay]);

  const hinduMonths = [
    'Chaitra', 'Vaishakha', 'Jyeshtha', 'Ashadha',
    'Shravana', 'Bhadrapada', 'Ashwin', 'Kartika',
    'Margashirsha', 'Pausha', 'Magha', 'Phalguna'
  ];

  return (
    <div>
      <select value={hinduMonth} onChange={(e) => setHinduMonth(Number(e.target.value))}>
        {hinduMonths.map((month, index) => (
          <option key={index} value={index + 1}>
            {month}
          </option>
        ))}
      </select>
      
      <select value={hinduDay} onChange={(e) => setHinduDay(Number(e.target.value))}>
        {Array.from({ length: 30 }, (_, i) => i + 1).map((day) => (
          <option key={day} value={day}>
            {day}
          </option>
        ))}
      </select>

      {gregorianPreview && (
        <p>Gregorian Date: {gregorianPreview}</p>
      )}
    </div>
  );
};
```


---

## 5. State Management

### React Query Setup (`src/main.tsx` or `src/App.tsx`)

```typescript
import { QueryClient, QueryClientProvider } from '@tanstack/react-query';
import { ReactQueryDevtools } from '@tanstack/react-query-devtools';

const queryClient = new QueryClient({
  defaultOptions: {
    queries: {
      staleTime: 5 * 60 * 1000, // 5 minutes
      retry: 1,
      refetchOnWindowFocus: false,
    },
  },
});

function App() {
  return (
    <QueryClientProvider client={queryClient}>
      <AuthProvider>
        {/* Your app routes */}
      </AuthProvider>
      <ReactQueryDevtools initialIsOpen={false} />
    </QueryClientProvider>
  );
}
```

### Custom Hooks for API Calls

```typescript
// src/hooks/useDonations.ts
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query';
import apiClient from '../services/api';

export const useDonationHistory = (params?: DonationHistoryParams) => {
  return useQuery({
    queryKey: ['donations', params],
    queryFn: () => apiClient.getDonationHistory(params),
  });
};

export const useCreateDonation = () => {
  const queryClient = useQueryClient();
  
  return useMutation({
    mutationFn: (data: OneTimeDonationRequest) => 
      apiClient.createOneTimeDonation(data),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['donations'] });
    },
  });
};

export const useRecurringDonations = () => {
  return useQuery({
    queryKey: ['recurring-donations'],
    queryFn: () => apiClient.getRecurringDonations(),
  });
};

export const useUpdateRecurringDonation = () => {
  const queryClient = useQueryClient();
  
  return useMutation({
    mutationFn: ({ id, data }: { id: string; data: UpdateRecurringDonationRequest }) =>
      apiClient.updateRecurringDonation(id, data),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['recurring-donations'] });
    },
  });
};
```

```typescript
// src/hooks/useNGOs.ts
import { useQuery } from '@tanstack/react-query';
import apiClient from '../services/api';

export const useNGOSearch = (params: SearchParams) => {
  return useQuery({
    queryKey: ['ngos', params],
    queryFn: () => apiClient.searchNGOs(params),
    enabled: !!params.text || !!params.causes?.length,
  });
};

export const useNGO = (ngoId: string) => {
  return useQuery({
    queryKey: ['ngo', ngoId],
    queryFn: () => apiClient.getNGO(ngoId),
    enabled: !!ngoId,
  });
};

export const useNGORating = (ngoId: string) => {
  return useQuery({
    queryKey: ['ngo-rating', ngoId],
    queryFn: () => apiClient.getNGORating(ngoId),
    enabled: !!ngoId,
  });
};
```

---

## 6. Error Handling

### Global Error Handler

```typescript
// src/utils/errorHandler.ts
import { AxiosError } from 'axios';

export interface APIError {
  detail?: string;
  message?: string;
  error?: string;
}

export const handleAPIError = (error: unknown): string => {
  if (error instanceof AxiosError) {
    const apiError = error.response?.data as APIError;
    return apiError?.detail || apiError?.message || apiError?.error || 'An error occurred';
  }
  
  if (error instanceof Error) {
    return error.message;
  }
  
  return 'An unexpected error occurred';
};

export const getErrorMessage = (error: unknown): string => {
  return handleAPIError(error);
};
```

### Error Boundary Component

```typescript
import React, { Component, ErrorInfo, ReactNode } from 'react';

interface Props {
  children: ReactNode;
}

interface State {
  hasError: boolean;
  error?: Error;
}

export class ErrorBoundary extends Component<Props, State> {
  public state: State = {
    hasError: false,
  };

  public static getDerivedStateFromError(error: Error): State {
    return { hasError: true, error };
  }

  public componentDidCatch(error: Error, errorInfo: ErrorInfo) {
    console.error('Uncaught error:', error, errorInfo);
  }

  public render() {
    if (this.state.hasError) {
      return (
        <div>
          <h1>Something went wrong</h1>
          <p>{this.state.error?.message}</p>
          <button onClick={() => window.location.reload()}>
            Reload Page
          </button>
        </div>
      );
    }

    return this.props.children;
  }
}
```

### Toast Notifications (using react-hot-toast)

```bash
npm install react-hot-toast
```

```typescript
// src/utils/toast.ts
import toast from 'react-hot-toast';
import { getErrorMessage } from './errorHandler';

export const showSuccess = (message: string) => {
  toast.success(message);
};

export const showError = (error: unknown) => {
  const message = getErrorMessage(error);
  toast.error(message);
};

export const showInfo = (message: string) => {
  toast(message);
};
```

Usage in components:

```typescript
import { showSuccess, showError } from '../utils/toast';

const handleDonation = async () => {
  try {
    await apiClient.createOneTimeDonation(data);
    showSuccess('Donation created successfully!');
  } catch (error) {
    showError(error);
  }
};
```

---

## 7. TypeScript Types

### Create Types File (`src/types/api.ts`)

```typescript
// Authentication
export interface RegisterData {
  name: string;
  email: string;
  phone_number: string;
  password: string;
}

export interface LoginResponse {
  access_token: string;
  token_type: string;
  role: string;
}

export interface DonorProfile {
  id: string;
  name: string;
  email: string;
  phone_number: string;
  created_at: string;
}

// NGO
export interface NGO {
  id: string;
  name: string;
  description: string;
  causes: string[];
  location: string;
  registration_number: string;
  website?: string;
  contact_email: string;
  contact_phone: string;
  status: 'PENDING' | 'APPROVED' | 'REJECTED' | 'SUSPENDED';
}

export interface NGORating {
  ngo_id: string;
  overall_rating: number;
  transparency_score: number;
  impact_score: number;
  financial_health_score: number;
  last_updated: string;
}

export interface SearchParams {
  text?: string;
  causes?: string[];
  location?: string;
  min_rating?: number;
  sort_by?: string;
  sort_order?: 'asc' | 'desc';
  page?: number;
  page_size?: number;
}

export interface SearchResponse {
  results: NGO[];
  total: number;
  page: number;
  page_size: number;
}

// Donations
export type PaymentMethod = 
  | 'UPI_VPA' 
  | 'GOOGLE_PAY' 
  | 'PHONE_PE' 
  | 'PAYTM' 
  | 'CREDIT_CARD' 
  | 'DEBIT_CARD';

export interface OneTimeDonationRequest {
  ngo_id: string;
  amount: number;
  currency: string;
  payment_method: PaymentMethod;
  campaign_id?: string;
  is_anonymous: boolean;
}

export interface Donation {
  id: string;
  donor_id: string;
  ngo_id: string;
  ngo_name: string;
  amount: number;
  currency: string;
  payment_method: PaymentMethod;
  status: 'PENDING' | 'COMPLETED' | 'FAILED' | 'REFUNDED';
  is_anonymous: boolean;
  created_at: string;
  completed_at?: string;
}


// Scheduled Donations
export type CalendarSystem = 'gregorian' | 'hindu';

export interface ScheduledDonationRequest {
  ngo_id: string;
  amount: number;
  currency: string;
  payment_method: PaymentMethod;
  scheduled_date: string; // YYYY-MM-DD
  calendar_system: CalendarSystem;
}

export interface ScheduledDonation {
  id: string;
  donor_id: string;
  ngo_id: string;
  ngo_name: string;
  amount: number;
  currency: string;
  payment_method: PaymentMethod;
  scheduled_date: string;
  calendar_system: CalendarSystem;
  status: 'scheduled' | 'processed' | 'cancelled';
  created_at: string;
}

// Recurring Donations
export type DonationFrequency = 'monthly' | 'quarterly' | 'yearly';
export type SchedulingType = 'simple' | 'day_of_month' | 'day_of_week' | 'specific_dates';

export interface SchedulingConfig {
  days_of_month?: number[];
  days_of_week?: number[];
  specific_dates?: Array<{ month: number; day: number }>;
  hindu_dates?: Array<{ month: number; day: number }>;
}

export interface RecurringDonationRequest {
  ngo_id: string;
  amount: number;
  currency: string;
  frequency: DonationFrequency;
  payment_method: PaymentMethod;
  scheduling_type: SchedulingType;
  calendar_system: CalendarSystem;
  scheduling_config?: SchedulingConfig;
}

export interface RecurringDonation {
  id: string;
  donor_id: string;
  ngo_id: string;
  ngo_name: string;
  amount: number;
  currency: string;
  frequency: DonationFrequency;
  payment_method: PaymentMethod;
  scheduling_type: SchedulingType;
  calendar_system: CalendarSystem;
  scheduling_config?: SchedulingConfig;
  status: 'active' | 'paused' | 'cancelled';
  next_payment_date: string;
  last_payment_date?: string;
  created_at: string;
}

export interface UpdateRecurringDonationRequest {
  amount?: number;
  frequency?: DonationFrequency;
  status?: 'active' | 'paused';
  scheduling_type?: SchedulingType;
  calendar_system?: CalendarSystem;
  scheduling_config?: SchedulingConfig;
}

export interface DonationHistoryParams {
  ngo_id?: string;
  start_date?: string;
  end_date?: string;
  status?: string;
  page?: number;
  page_size?: number;
}

export interface DonationHistoryResponse {
  donations: Donation[];
  total: number;
  page: number;
  page_size: number;
}


// Calendar Conversion
export interface HinduToGregorianResponse {
  gregorian_date: string;
  hindu_month_name: string;
}

export interface GregorianToHinduResponse {
  year: number;
  month: number;
  day: number;
  month_name: string;
}

// Payment
export interface PaymentSession {
  session_id: string;
  payment_url: string;
  expires_at: string;
}

// Receipts
export interface Receipt {
  id: string;
  donation_id: string;
  donor_id: string;
  ngo_id: string;
  ngo_name: string;
  amount: number;
  currency: string;
  receipt_number: string;
  issued_date: string;
  financial_year: string;
}

export interface ReceiptParams {
  ngo_id?: string;
  start_date?: string;
  end_date?: string;
  page?: number;
  page_size?: number;
}

// Privacy Settings
export interface PrivacySettings {
  show_name_on_donations: boolean;
  allow_ngo_contact: boolean;
  share_email_with_ngos: boolean;
}

// Fraud Detection
export interface QRVerificationResponse {
  is_valid: boolean;
  ngo_id?: string;
  message: string;
}

export interface VPAVerificationResponse {
  is_valid: boolean;
  ngo_id?: string;
  message: string;
}
```

---

## 8. Routing Setup

### App Router (`src/App.tsx`)

```typescript
import { BrowserRouter, Routes, Route, Navigate } from 'react-router-dom';
import { AuthProvider } from './contexts/AuthContext';
import { ProtectedRoute } from './components/ProtectedRoute';

// Pages
import { LoginPage } from './pages/LoginPage';
import { RegisterPage } from './pages/RegisterPage';
import { DashboardPage } from './pages/DashboardPage';
import { NGOSearchPage } from './pages/NGOSearchPage';
import { NGODetailPage } from './pages/NGODetailPage';
import { CreateDonationPage } from './pages/CreateDonationPage';
import { DonationHistoryPage } from './pages/DonationHistoryPage';
import { RecurringDonationsPage } from './pages/RecurringDonationsPage';
import { ScheduledDonationsPage } from './pages/ScheduledDonationsPage';
import { ReceiptsPage } from './pages/ReceiptsPage';
import { PrivacySettingsPage } from './pages/PrivacySettingsPage';

function App() {
  return (
    <BrowserRouter>
      <AuthProvider>
        <Routes>
          {/* Public routes */}
          <Route path="/login" element={<LoginPage />} />
          <Route path="/register" element={<RegisterPage />} />
          
          {/* Protected routes */}
          <Route path="/dashboard" element={
            <ProtectedRoute>
              <DashboardPage />
            </ProtectedRoute>
          } />
          
          <Route path="/ngos" element={
            <ProtectedRoute>
              <NGOSearchPage />
            </ProtectedRoute>
          } />
          
          <Route path="/ngos/:id" element={
            <ProtectedRoute>
              <NGODetailPage />
            </ProtectedRoute>
          } />
          
          <Route path="/donate/:ngoId" element={
            <ProtectedRoute>
              <CreateDonationPage />
            </ProtectedRoute>
          } />
          
          <Route path="/donations" element={
            <ProtectedRoute>
              <DonationHistoryPage />
            </ProtectedRoute>
          } />
          
          <Route path="/recurring-donations" element={
            <ProtectedRoute>
              <RecurringDonationsPage />
            </ProtectedRoute>
          } />
          
          <Route path="/scheduled-donations" element={
            <ProtectedRoute>
              <ScheduledDonationsPage />
            </ProtectedRoute>
          } />
          
          <Route path="/receipts" element={
            <ProtectedRoute>
              <ReceiptsPage />
            </ProtectedRoute>
          } />
          
          <Route path="/settings/privacy" element={
            <ProtectedRoute>
              <PrivacySettingsPage />
            </ProtectedRoute>
          } />
          
          {/* Default redirect */}
          <Route path="/" element={<Navigate to="/dashboard" replace />} />
        </Routes>
      </AuthProvider>
    </BrowserRouter>
  );
}

export default App;
```

---

## 9. CORS Configuration

### Backend CORS Setup (Already configured in your FastAPI app)

Your backend should have CORS middleware configured. Verify in `src/main.py`:

```python
from fastapi.middleware.cors import CORSMiddleware

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://localhost:5173"],  # React dev servers
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
```

---

## 10. Development Workflow

### Running Both Servers

**Terminal 1 - Backend:**
```bash
# In your backend directory
python -m uvicorn src.main:app --reload --port 8000
```

**Terminal 2 - Frontend:**
```bash
# In your React project directory
npm run dev  # For Vite
# OR
npm start    # For Create React App
```

### Environment Variables

**Backend (.env):**
```env
DATABASE_URL=sqlite:///./ngo_donation.db
SECRET_KEY=your-secret-key
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=1440
```

**Frontend (.env):**
```env
REACT_APP_API_BASE_URL=http://localhost:8000
```

---

## 11. Testing

### API Client Tests

```typescript
// src/services/__tests__/api.test.ts
import { describe, it, expect, beforeEach } from 'vitest';
import { apiClient } from '../api';

describe('API Client', () => {
  beforeEach(() => {
    apiClient.clearToken();
  });

  it('should set and get token', () => {
    const token = 'test-token';
    apiClient.setToken(token);
    expect(apiClient.getToken()).toBe(token);
  });

  it('should clear token', () => {
    apiClient.setToken('test-token');
    apiClient.clearToken();
    expect(apiClient.getToken()).toBeNull();
  });
});
```

### Component Tests with React Testing Library

```bash
npm install -D @testing-library/react @testing-library/jest-dom vitest
```

```typescript
// src/components/__tests__/LoginPage.test.tsx
import { render, screen, fireEvent, waitFor } from '@testing-library/react';
import { BrowserRouter } from 'react-router-dom';
import { QueryClient, QueryClientProvider } from '@tanstack/react-query';
import { LoginPage } from '../LoginPage';

const queryClient = new QueryClient();

const wrapper = ({ children }: { children: React.ReactNode }) => (
  <BrowserRouter>
    <QueryClientProvider client={queryClient}>
      {children}
    </QueryClientProvider>
  </BrowserRouter>
);

describe('LoginPage', () => {
  it('renders login form', () => {
    render(<LoginPage />, { wrapper });
    
    expect(screen.getByPlaceholderText('Phone Number')).toBeInTheDocument();
    expect(screen.getByPlaceholderText('Password')).toBeInTheDocument();
    expect(screen.getByRole('button', { name: /login/i })).toBeInTheDocument();
  });
});
```

---

## 12. Production Deployment

### Build React App

```bash
npm run build
```

This creates an optimized production build in the `build` or `dist` directory.

### Serve React from FastAPI (Option 1)

Update your FastAPI `main.py` to serve React build:

```python
from fastapi.staticfiles import StaticFiles

# Mount React build directory
app.mount("/static", StaticFiles(directory="frontend/build/static"), name="static")

# Serve React index.html for all non-API routes
@app.get("/{full_path:path}")
async def serve_react_app(full_path: str):
    if full_path.startswith("api/") or full_path.startswith("auth/"):
        raise HTTPException(status_code=404)
    return FileResponse("frontend/build/index.html")
```

### Deploy Separately (Option 2 - Recommended)

**Backend:** Deploy to services like:
- AWS EC2 / ECS
- Google Cloud Run
- Heroku
- DigitalOcean

**Frontend:** Deploy to:
- Vercel (recommended for React)
- Netlify
- AWS S3 + CloudFront
- GitHub Pages

Update production `.env`:
```env
REACT_APP_API_BASE_URL=https://api.yourngodomain.com
```

---

## 13. Best Practices

### 1. API Request Optimization

```typescript
// Debounce search requests
import { useDeferredValue } from 'react';

const [searchText, setSearchText] = useState('');
const deferredSearchText = useDeferredValue(searchText);

const { data } = useQuery({
  queryKey: ['ngos', deferredSearchText],
  queryFn: () => apiClient.searchNGOs({ text: deferredSearchText }),
});
```

### 2. Loading States

```typescript
const { data, isLoading, isFetching } = useQuery({
  queryKey: ['donations'],
  queryFn: () => apiClient.getDonationHistory(),
});

if (isLoading) return <Spinner />;
if (isFetching) return <div>Updating... <Spinner size="small" /></div>;
```

### 3. Error Retry Logic

```typescript
const { data, error, refetch } = useQuery({
  queryKey: ['ngo', ngoId],
  queryFn: () => apiClient.getNGO(ngoId),
  retry: 3,
  retryDelay: (attemptIndex) => Math.min(1000 * 2 ** attemptIndex, 30000),
});

if (error) {
  return (
    <div>
      <p>Failed to load NGO</p>
      <button onClick={() => refetch()}>Retry</button>
    </div>
  );
}
```

### 4. Optimistic Updates

```typescript
const updateRecurringMutation = useMutation({
  mutationFn: ({ id, data }: { id: string; data: UpdateRecurringDonationRequest }) =>
    apiClient.updateRecurringDonation(id, data),
  onMutate: async ({ id, data }) => {
    // Cancel outgoing refetches
    await queryClient.cancelQueries({ queryKey: ['recurring-donations'] });
    
    // Snapshot previous value
    const previous = queryClient.getQueryData(['recurring-donations']);
    
    // Optimistically update
    queryClient.setQueryData(['recurring-donations'], (old: RecurringDonation[]) =>
      old.map((donation) => 
        donation.id === id ? { ...donation, ...data } : donation
      )
    );
    
    return { previous };
  },
  onError: (err, variables, context) => {
    // Rollback on error
    queryClient.setQueryData(['recurring-donations'], context?.previous);
  },
  onSettled: () => {
    queryClient.invalidateQueries({ queryKey: ['recurring-donations'] });
  },
});
```

### 5. Request Cancellation

```typescript
import { useEffect } from 'react';

useEffect(() => {
  const controller = new AbortController();
  
  const fetchData = async () => {
    try {
      const data = await apiClient.request({
        url: '/api/donations',
        signal: controller.signal,
      });
      setData(data);
    } catch (error) {
      if (error.name !== 'AbortError') {
        console.error(error);
      }
    }
  };
  
  fetchData();
  
  return () => controller.abort();
}, []);
```

---

## 14. Common Issues & Solutions

### Issue 1: CORS Errors

**Solution:** Ensure backend CORS middleware includes your React dev server URL:
```python
allow_origins=["http://localhost:3000", "http://localhost:5173"]
```

### Issue 2: 401 Unauthorized After Token Expiry

**Solution:** Implement token refresh or redirect to login:
```typescript
this.client.interceptors.response.use(
  (response) => response,
  (error) => {
    if (error.response?.status === 401) {
      apiClient.clearToken();
      window.location.href = '/login';
    }
    return Promise.reject(error);
  }
);
```

### Issue 3: Array Query Parameters Not Working

**Solution:** Use proper URLSearchParams handling:
```typescript
const params = new URLSearchParams();
causes.forEach(cause => params.append('causes', cause));
```

### Issue 4: File Download Not Working

**Solution:** Use blob response type:
```typescript
const response = await axios.get(url, { responseType: 'blob' });
const blob = new Blob([response.data]);
```

---

## 15. Additional Resources

- [React Query Documentation](https://tanstack.com/query/latest)
- [Axios Documentation](https://axios-http.com/)
- [React Router Documentation](https://reactrouter.com/)
- [FastAPI CORS Documentation](https://fastapi.tiangolo.com/tutorial/cors/)
- [TypeScript Handbook](https://www.typescriptlang.org/docs/)

---

## Summary

This guide provides a complete setup for integrating a React frontend with your NGO Donation Platform backend. Key points:

1. **API Client**: Centralized axios-based client with authentication
2. **Auth Context**: React context for managing user authentication state
3. **React Query**: For efficient API state management and caching
4. **TypeScript**: Full type safety for API requests and responses
5. **Error Handling**: Comprehensive error handling with user-friendly messages
6. **Protected Routes**: Route guards for authenticated pages
7. **Best Practices**: Optimistic updates, request cancellation, debouncing

The backend APIs are well-documented in `API_DOCUMENTATION.md`, making integration straightforward.
