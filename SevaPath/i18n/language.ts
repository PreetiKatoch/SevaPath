import AsyncStorage from "@react-native-async-storage/async-storage";
import i18n, { LANGUAGE_STORAGE_KEY, SupportedLanguage } from "./index";
import ApiService from "@/services/api.service";

/**
 * Switches the app language: updates i18next immediately, persists locally, and
 * — when the donor is logged in — syncs to the real backend `preferred_language`
 * field (Donor.preferred_language) so the choice round-trips across devices.
 * Wired into the Profile → Settings language switcher (Phase 9).
 */
export async function setAppLanguage(language: SupportedLanguage): Promise<void> {
  await i18n.changeLanguage(language);
  await AsyncStorage.setItem(LANGUAGE_STORAGE_KEY, language);

  try {
    const token = await AsyncStorage.getItem("userToken");
    if (token) {
      await ApiService.updateDonorProfile({ preferred_language: language });
    }
  } catch (error) {
    // Non-fatal: the local switch already succeeded, backend sync can retry later.
    console.warn("Failed to sync preferred_language to backend:", error);
  }
}

export function getCurrentLanguage(): SupportedLanguage {
  return (i18n.language as SupportedLanguage) === "hi" ? "hi" : "en";
}
