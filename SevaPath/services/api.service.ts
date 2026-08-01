// API Service Layer for SevaPath Mobile App
// Handles all HTTP requests to the backend API

import AsyncStorage from '@react-native-async-storage/async-storage';
import { API_ENDPOINTS } from '../constants/api';

class ApiService {
  // Get authentication token from storage
  private async getAuthToken(): Promise<string | null> {
    try {
      return await AsyncStorage.getItem('userToken');
    } catch (error) {
      console.error('Failed to get auth token:', error);
      return null;
    }
  }

  // Build headers for API requests
  private async getHeaders(includeAuth: boolean = true): Promise<HeadersInit> {
    const headers: HeadersInit = {
      'Content-Type': 'application/json',
    };

    if (includeAuth) {
      const token = await this.getAuthToken();
      if (token) {
        headers['Authorization'] = `Bearer ${token}`;
      }
    }

    return headers;
  }

  // Generic request method
  async request<T>(
    url: string,
    options: RequestInit = {},
    includeAuth: boolean = true
  ): Promise<T> {
    try {
      const headers = await this.getHeaders(includeAuth);
      
      const response = await fetch(url, {
        ...options,
        headers: {
          ...headers,
          ...options.headers,
        },
      });

      // Handle non-JSON responses (like 204 No Content)
      if (response.status === 204) {
        return {} as T;
      }

      const data = await response.json();

      if (!response.ok) {
        // Handle validation errors (422) with detailed field errors
        if (response.status === 422 && data.detail) {
          // Pydantic validation errors come as an array
          if (Array.isArray(data.detail)) {
            const errorMessages = data.detail.map((err: any) => {
              const field = err.loc ? err.loc.join('.') : 'unknown';
              return `${field}: ${err.msg}`;
            }).join(', ');
            throw new Error(errorMessages);
          }
        }
        throw new Error(data.detail || data.message || 'API request failed');
      }

      return data;
    } catch (error: any) {
      console.error('API Error:', error);
      throw error;
    }
  }

  // ==================== AUTHENTICATION ====================

  async login(phoneNumber: string, password: string) {
    // Backend expects JSON with phone_number and password
    const response = await fetch(API_ENDPOINTS.LOGIN, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
      },
      body: JSON.stringify({
        phone_number: phoneNumber,
        password: password,
      }),
    });

    if (!response.ok) {
      const error = await response.json();
      throw new Error(error.detail || 'Login failed');
    }

    const data = await response.json();
    
    // Store token first so we can make authenticated requests
    await AsyncStorage.setItem('userToken', data.access_token);
    
    // Fetch donor profile to get name
    try {
      const profile: any = await this.getDonorProfile();
      
      // Store all user data including name
      await AsyncStorage.multiSet([
        ['userToken', data.access_token],
        ['userPhone', phoneNumber],
        ['userId', data.user_id],
        ['userName', profile.name || ''],
      ]);
    } catch (error) {
      console.error('Failed to fetch profile after login:', error);
      // Still store basic info even if profile fetch fails
      await AsyncStorage.multiSet([
        ['userToken', data.access_token],
        ['userPhone', phoneNumber],
        ['userId', data.user_id],
      ]);
    }
    
    return data;
  }

  async register(donorData: {
    name: string;
    email: string;
    phone_number: string;
    password: string;
    pan: string;
    aadhaar: string;
    address?: string;
    preferred_language?: string;
    privacy_settings?: {
      share_contact_with_ngos: boolean;
      share_contact_with_third_parties: boolean;
      allow_marketing_communications: boolean;
    };
  }) {
    return this.request(API_ENDPOINTS.REGISTER, {
      method: 'POST',
      body: JSON.stringify(donorData),
    }, false);
  }

  async verifyOTP(phone_number: string, otp: string) {
    return this.request(API_ENDPOINTS.VERIFY_DONOR, {
      method: 'POST',
      body: JSON.stringify({ phone_number, otp }),
    }, false);
  }

  async logout() {
    try {
      // Call backend logout endpoint
      await this.request(API_ENDPOINTS.LOGOUT, {
        method: 'POST',
      });
    } catch (error) {
      console.error('Logout API error:', error);
    } finally {
      // Clear local storage regardless of API call result
      await AsyncStorage.multiRemove([
        'userToken',
        'userPhone',
        'userId',
        'userName',
        'userWants80G',
        'userPanName',
        'userPanNumber',
      ]);
    }
  }

  // ==================== DONORS ====================

  async getDonorProfile() {
    return this.request(API_ENDPOINTS.DONOR_PROFILE);
  }

  async updateDonorProfile(data: {
    name?: string;
    email?: string;
    phone_number?: string;
    address?: string;
    preferred_language?: string;
  }) {
    return this.request(API_ENDPOINTS.UPDATE_DONOR, {
      method: 'PUT',
      body: JSON.stringify(data),
    });
  }

  async getPrivacySettings() {
    return this.request(API_ENDPOINTS.DONOR_PRIVACY);
  }

  async updatePrivacySettings(settings: {
    share_contact_with_ngos: boolean;
    share_contact_with_third_parties: boolean;
    allow_marketing_communications: boolean;
  }) {
    return this.request(API_ENDPOINTS.DONOR_PRIVACY, {
      method: 'PUT',
      body: JSON.stringify(settings),
    });
  }

  async deactivateAccount() {
    return this.request(API_ENDPOINTS.DEACTIVATE_DONOR, {
      method: 'DELETE',
    });
  }

  // ==================== CAUSES ====================

  async getCauses() {
    return this.request<{
      id: string;
      cause_code: string;
      display_name: string;
      description: string | null;
      display_order: number;
    }[]>(API_ENDPOINTS.CAUSES, {}, false);
  }

  // ==================== NGOs ====================

  async getNGOs(params?: {
    limit?: number;
    offset?: number;
    cause?: string;
    city?: string;
    state?: string;
  }) {
    // Use search endpoint instead of list endpoint
    const searchParams: any = {};
    if (params) {
      if (params.limit) searchParams.limit = params.limit;
      if (params.offset) searchParams.offset = params.offset;
      if (params.cause) searchParams.causes = params.cause;
      if (params.city) searchParams.city = params.city;
      if (params.state) searchParams.state = params.state;
    }
    const queryString = new URLSearchParams(searchParams);
    return this.request(`${API_ENDPOINTS.NGO_SEARCH}?${queryString}`);
  }

  async getNGODetail(id: string) {
    return this.request(API_ENDPOINTS.NGO_DETAIL(id));
  }

  async searchNGOs(query?: string, filters?: {
    cause?: string;
    city?: string;
    state?: string;
    min_rating?: number;
    dasha_planet?: string;
    has_dasha_tags?: boolean;
  }) {
    const params: any = {};
    if (query) params.text = query;
    if (filters) {
      Object.entries(filters).forEach(([key, value]) => {
        if (value !== undefined && value !== null) {
          params[key] = value;
        }
      });
    }
    const queryString = new URLSearchParams(params);
    return this.request(`${API_ENDPOINTS.NGO_SEARCH}?${queryString}`);
  }

  async searchNGOsByPlanet(planet: string, filters?: {
    city?: string;
    state?: string;
    min_rating?: number;
  }) {
    const params: any = { dasha_planet: planet };
    if (filters) {
      Object.entries(filters).forEach(([key, value]) => {
        if (value !== undefined && value !== null) {
          params[key] = value;
        }
      });
    }
    const queryString = new URLSearchParams(params);
    return this.request(`${API_ENDPOINTS.NGO_SEARCH}?${queryString}`);
  }

  async getNGODashaTags(ngoId: string) {
    return this.request(API_ENDPOINTS.NGO_DASHA_TAGS(ngoId));
  }

  // ==================== FAMILY MEMBERS ====================

  async createFamilyMember(familyMemberData: {
    name: string;
    relationship_type: 'Child' | 'Spouse' | 'Parent' | 'Sibling' | 'Grandparent' | 'Grandchild' | 'Other';
    birth_date: string;  // YYYY-MM-DD format
    birth_time: string;  // HH:MM:SS format
    birth_place: string;
  }) {
    return this.request(API_ENDPOINTS.FAMILY_MEMBERS, {
      method: 'POST',
      body: JSON.stringify(familyMemberData),
    });
  }

  async getFamilyMembers(params?: {
    include_deleted?: boolean;
    limit?: number;
    offset?: number;
  }) {
    const queryString = params ? `?${new URLSearchParams(params as any)}` : '';
    return this.request(`${API_ENDPOINTS.FAMILY_MEMBERS}${queryString}`);
  }

  async getFamilyMemberById(id: string) {
    return this.request(API_ENDPOINTS.FAMILY_MEMBER_DETAIL(id));
  }

  async updateFamilyMember(id: string, updateData: {
    name?: string;
    relationship_type?: 'Child' | 'Spouse' | 'Parent' | 'Sibling' | 'Grandparent' | 'Grandchild' | 'Other';
    birth_date?: string;  // YYYY-MM-DD format
    birth_time?: string;  // HH:MM:SS format
    birth_place?: string;
  }) {
    return this.request(API_ENDPOINTS.FAMILY_MEMBER_DETAIL(id), {
      method: 'PUT',
      body: JSON.stringify(updateData),
    });
  }

  async deleteFamilyMember(id: string) {
    return this.request(API_ENDPOINTS.FAMILY_MEMBER_DETAIL(id), {
      method: 'DELETE',
    });
  }

  async getFamilyMemberRemedies(id: string) {
    return this.request(API_ENDPOINTS.FAMILY_MEMBER_REMEDIES(id));
  }

  // ==================== DONATIONS ====================

  async createDonation(donationData: {
    donor_id: string;
    ngo_id: string;
    amount: number;
    currency: string;
    payment_method: string;
    campaign_id?: string;
    is_anonymous?: boolean;
    dasha_planet?: string;
    is_dasha_remedy?: boolean;
    remedy_item_name?: string;
    recurring_donation_id?: string;  // 🔗 Link to recurring setup
    family_member_id?: string;  // 🆕 Optional beneficiary
  }) {
    console.log('🔵 API: Creating one-time donation:', donationData);
    try {
      const result = await this.request(API_ENDPOINTS.CREATE_DONATION, {
        method: 'POST',
        body: JSON.stringify(donationData),
      });
      console.log('✅ API: One-time donation created:', result);
      return result;
    } catch (error) {
      console.error('❌ API: Failed to create one-time donation:', error);
      throw error;
    }
  }

  async createRecurringDonation(donationData: {
    donor_id: string;
    ngo_id: string;
    amount: number;
    currency: string;
    frequency: string;  // 'daily', 'weekly', 'monthly', 'yearly'
    payment_method: string;
    campaign_id?: string;
    start_date?: string;  // ISO date string
    scheduling_type?: string;  // 'simple', 'day_of_month', 'day_of_week', 'specific_dates'
    calendar_system?: string;  // 'gregorian', 'hindu'
    scheduling_config?: any;
    dasha_planet?: string;
    is_dasha_remedy?: boolean;
  }) {
    console.log('🔵 API: Creating recurring donation setup:', donationData);
    try {
      const result = await this.request(API_ENDPOINTS.CREATE_RECURRING_DONATION, {
        method: 'POST',
        body: JSON.stringify(donationData),
      });
      console.log('✅ API: Recurring donation setup created:', result);
      return result;
    } catch (error) {
      console.error('❌ API: Failed to create recurring donation:', error);
      throw error;
    }
  }

  async getDonationHistory(params?: {
    limit?: number;
    offset?: number;
    start_date?: string;
    end_date?: string;
    family_member_id?: string;  // 🆕 Optional filter by family member
  }) {
    const queryString = params ? `?${new URLSearchParams(params as any)}` : '';
    return this.request(`${API_ENDPOINTS.DONATION_HISTORY}${queryString}`);
  }

  async getDonationDetail(id: string) {
    return this.request(API_ENDPOINTS.DONATION_DETAIL(id));
  }

  // ==================== PAYMENTS ====================

  async confirmPayment(data: {
    session_id: string;
    payment_gateway_response: {
      razorpay_order_id: string;
      razorpay_payment_id: string;
      razorpay_signature: string;
    };
  }) {
    console.log('🔵 API: Confirming payment:', data);
    try {
      const result = await this.request(API_ENDPOINTS.CONFIRM_PAYMENT, {
        method: 'POST',
        body: JSON.stringify(data),
      });
      console.log('✅ API: Payment confirmed:', result);
      return result;
    } catch (error) {
      console.error('❌ API: Failed to confirm payment:', error);
      throw error;
    }
  }

  // ==================== RECEIPTS ====================

  async getReceipts(params?: {
    limit?: number;
    offset?: number;
    year?: number;
  }) {
    const queryString = params ? `?${new URLSearchParams(params as any)}` : '';
    return this.request(`${API_ENDPOINTS.RECEIPTS}${queryString}`);
  }

  async downloadReceipt(id: string) {
    // For PDF download, we need to handle binary data differently
    const token = await this.getAuthToken();
    const headers: HeadersInit = {};
    
    if (token) {
      headers['Authorization'] = `Bearer ${token}`;
    }

    const response = await fetch(API_ENDPOINTS.RECEIPT_DOWNLOAD(id), {
      method: 'GET',
      headers,
    });

    if (!response.ok) {
      throw new Error('Failed to download receipt');
    }

    return response.blob();
  }

  async downloadReceiptByDonation(donationId: string) {
    // Download receipt by donation ID (generates if doesn't exist)
    const token = await this.getAuthToken();
    const headers: HeadersInit = {};
    
    if (token) {
      headers['Authorization'] = `Bearer ${token}`;
    }

    const response = await fetch(API_ENDPOINTS.RECEIPT_DOWNLOAD_BY_DONATION(donationId), {
      method: 'GET',
      headers,
    });

    if (!response.ok) {
      const error = await response.json().catch(() => ({ detail: 'Failed to download receipt' }));
      throw new Error(error.detail || 'Failed to download receipt');
    }

    return response.blob();
  }

  // ==================== VEDIC ASTROLOGY ====================

  async saveBirthDetails(birthData: {
    date_of_birth: string;  // YYYY-MM-DD format
    time_of_birth: string;  // HH:MM:SS format
    place_of_birth: string;
  }) {
    return this.request(API_ENDPOINTS.BIRTH_DETAILS, {
      method: 'PUT',  // Backend uses PUT for update
      body: JSON.stringify(birthData),
    });
  }

  async getBirthDetails() {
    return this.request(API_ENDPOINTS.BIRTH_DETAILS);
  }

  async getDashaPeriods() {
    return this.request(API_ENDPOINTS.DASHA_INFO);
  }

  async getRecommendations() {
    return this.request(API_ENDPOINTS.RECOMMENDATIONS);
  }

  // Stateless, no-account horoscope calculation -- nothing is saved server-side.
  async calculateGuestDasha(birthData: {
    name: string;
    date_of_birth: string;  // YYYY-MM-DD format
    time_of_birth: string;  // HH:MM:SS format
    place_of_birth: string;
  }) {
    return this.request(
      API_ENDPOINTS.GUEST_DASHA_CALCULATE,
      { method: 'POST', body: JSON.stringify(birthData) },
      false,
    );
  }

  async getNavagrahaNGOs(planet?: string) {
    const params = planet ? `?planet=${planet}` : '';
    return this.request(`${API_ENDPOINTS.NAVGRAHA_NGOS}${params}`);
  }

  // Place-of-birth autocomplete -- public, no auth needed.
  async searchPlaces(query: string) {
    return this.request(
      `${API_ENDPOINTS.SEARCH_PLACES}?q=${encodeURIComponent(query)}`,
      {},
      false,
    );
  }

  // ==================== CALENDAR ====================

  async getHinduDates(params: {
    start_date: string;
    end_date: string;
  }) {
    const queryString = new URLSearchParams(params);
    return this.request(`${API_ENDPOINTS.HINDU_DATES}?${queryString}`);
  }

  // ==================== HEALTH CHECK ====================

  async checkHealth() {
    return this.request(API_ENDPOINTS.HEALTH, {}, false);
  }

  async getAPIRoot() {
    return this.request(API_ENDPOINTS.API_ROOT, {}, false);
  }
}

// Export singleton instance
export default new ApiService();
