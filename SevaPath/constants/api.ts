// API Configuration for SevaPath Mobile App
// This file contains all API endpoint configurations

// Determine API base URL based on environment
// For web: use localhost
// For mobile: use computer's IP address (192.168.1.107)
const API_BASE_URL = __DEV__ 
  ? 'http://localhost:8000'  // Development - localhost for web testing
  : 'https://your-production-api.com';  // Production - update with actual URL

// Export API endpoints
export const API_ENDPOINTS = {
  // Authentication
  LOGIN: `${API_BASE_URL}/auth/donor/login`,
  REGISTER: `${API_BASE_URL}/donors/register`,
  LOGOUT: `${API_BASE_URL}/auth/logout`,
  REFRESH_TOKEN: `${API_BASE_URL}/auth/refresh`,
  
  // Donors
  DONOR_PROFILE: `${API_BASE_URL}/donors/me`,
  UPDATE_DONOR: `${API_BASE_URL}/donors/me`,
  DONOR_PRIVACY: `${API_BASE_URL}/donors/me/privacy`,
  DEACTIVATE_DONOR: `${API_BASE_URL}/donors/me`,
  VERIFY_DONOR: `${API_BASE_URL}/donors/verify`,
  
  // NGOs
  NGOS_LIST: `${API_BASE_URL}/ngos`,
  NGO_DETAIL: (id: string) => `${API_BASE_URL}/ngo/${id}`,
  NGO_SEARCH: `${API_BASE_URL}/search/ngos`,
  NGO_DASHA_TAGS: (id: string) => `${API_BASE_URL}/ngo/${id}/dasha-tags`,

  // Causes (admin-defined, used for "Browse by Cause")
  CAUSES: `${API_BASE_URL}/api/causes`,
  
  // Donations
  CREATE_DONATION: `${API_BASE_URL}/api/donations/one-time`,
  CREATE_RECURRING_DONATION: `${API_BASE_URL}/api/donations/recurring`,
  DONATION_HISTORY: `${API_BASE_URL}/api/donations/history`,
  DONATION_DETAIL: (id: string) => `${API_BASE_URL}/api/donations/${id}`,
  
  // Payments
  CONFIRM_PAYMENT: `${API_BASE_URL}/api/payments/confirm`,
  
  // Receipts
  RECEIPTS: `${API_BASE_URL}/receipts/donor/me`,
  RECEIPT_DOWNLOAD: (id: string) => `${API_BASE_URL}/receipts/${id}/download`,
  RECEIPT_DOWNLOAD_BY_DONATION: (donationId: string) => `${API_BASE_URL}/api/receipts/donation/${donationId}/download`,
  
  // Family Members
  FAMILY_MEMBERS: `${API_BASE_URL}/api/family-members`,
  FAMILY_MEMBER_DETAIL: (id: string) => `${API_BASE_URL}/api/family-members/${id}`,
  FAMILY_MEMBER_REMEDIES: (id: string) => `${API_BASE_URL}/api/family-members/${id}/remedies`,
  
  // Vedic Astrology
  BIRTH_DETAILS: `${API_BASE_URL}/api/donors/me/birth-details`,
  DASHA_INFO: `${API_BASE_URL}/api/donors/me/dasha`,
  RECOMMENDATIONS: `${API_BASE_URL}/api/dasha/recommendations`,
  NAVGRAHA_NGOS: `${API_BASE_URL}/api/dasha/ngos`,
  
  // Calendar
  HINDU_DATES: `${API_BASE_URL}/api/calendar/hindu-dates`,
  
  // Health Check
  HEALTH: `${API_BASE_URL}/health`,
  API_ROOT: `${API_BASE_URL}/api`,
};

// Export base URL for custom requests
export default API_BASE_URL;

// Platform-specific configuration
export const getPlatformSpecificURL = () => {
  if (!__DEV__) {
    return API_BASE_URL;
  }
  
  // For Android emulator, use 10.0.2.2 instead of localhost
  // For iOS simulator, localhost works fine
  // For physical device, use your computer's IP address
  
  // You can detect platform and return appropriate URL
  // For now, return default localhost
  return API_BASE_URL;
};
