// API Configuration for SevaPath Mobile App
// This file contains all API endpoint configurations

import { Platform } from 'react-native';
import Constants from 'expo-constants';

// On a physical phone (Expo Go or a dev build), "localhost" means the phone
// itself, not your computer -- so dev builds on native platforms need your
// computer's LAN IP instead. That IP changes every time DHCP reassigns it
// (different WiFi, router reboot, etc.), so instead of hardcoding it, derive
// it from Constants.expoConfig.hostUri -- the same host:port Expo Go is
// already using to talk to Metro, which is guaranteed reachable since the
// app just loaded through it. Falls back to FALLBACK_LAN_IP only if that's
// ever unavailable (e.g. a non-Expo-CLI dev flow).
const FALLBACK_LAN_IP = '192.168.0.100';

function getDevServerHost(): string {
  const hostUri = Constants.expoConfig?.hostUri;
  const host = hostUri?.split(':')[0];
  return host || FALLBACK_LAN_IP;
}

const API_BASE_URL = __DEV__
  ? Platform.OS === 'web'
    ? 'http://localhost:8000' // Web dev server runs on the same machine as the backend
    : `http://${getDevServerHost()}:8000` // Physical device / native build
  : 'https://your-production-api.com'; // Production - update with actual URL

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
  GUEST_DASHA_CALCULATE: `${API_BASE_URL}/api/dasha/guest-calculate`,
  
  // Calendar
  HINDU_DATES: `${API_BASE_URL}/api/calendar/hindu-dates`,

  // Geocoding
  SEARCH_PLACES: `${API_BASE_URL}/api/geo/search-places`,
  
  // Health Check
  HEALTH: `${API_BASE_URL}/health`,
  API_ROOT: `${API_BASE_URL}/api`,
};

// Export base URL for custom requests
export default API_BASE_URL;
