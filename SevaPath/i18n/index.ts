import i18n from "i18next";
import { initReactI18next } from "react-i18next";
import * as Localization from "expo-localization";
import AsyncStorage from "@react-native-async-storage/async-storage";

import enCommon from "./locales/en/common.json";
import enAuth from "./locales/en/auth.json";
import enMySeva from "./locales/en/mySeva.json";
import enHome from "./locales/en/home.json";
import enPlanet from "./locales/en/planet.json";
import enDonations from "./locales/en/donations.json";
import enProfile from "./locales/en/profile.json";
import enNgos from "./locales/en/ngos.json";
import enDonate from "./locales/en/donate.json";
import enFamily from "./locales/en/family.json";
import hiCommon from "./locales/hi/common.json";
import hiAuth from "./locales/hi/auth.json";
import hiMySeva from "./locales/hi/mySeva.json";
import hiHome from "./locales/hi/home.json";
import hiPlanet from "./locales/hi/planet.json";
import hiDonations from "./locales/hi/donations.json";
import hiProfile from "./locales/hi/profile.json";
import hiNgos from "./locales/hi/ngos.json";
import hiDonate from "./locales/hi/donate.json";
import hiFamily from "./locales/hi/family.json";

export const SUPPORTED_LANGUAGES = ["en", "hi"] as const;
export type SupportedLanguage = (typeof SUPPORTED_LANGUAGES)[number];

export const LANGUAGE_STORAGE_KEY = "appLanguage";

const resources = {
  en: { common: enCommon, auth: enAuth, mySeva: enMySeva, home: enHome, planet: enPlanet, donations: enDonations, profile: enProfile, ngos: enNgos, donate: enDonate, family: enFamily },
  hi: { common: hiCommon, auth: hiAuth, mySeva: hiMySeva, home: hiHome, planet: hiPlanet, donations: hiDonations, profile: hiProfile, ngos: hiNgos, donate: hiDonate, family: hiFamily },
};

function detectInitialLanguage(): SupportedLanguage {
  const deviceLocale = Localization.getLocales()[0]?.languageCode;
  return deviceLocale === "hi" ? "hi" : "en";
}

let initialized = false;

/** Initializes i18next once, restoring the persisted language choice if one exists. */
export async function initI18n(): Promise<void> {
  if (initialized) return;
  initialized = true;

  let startingLanguage: SupportedLanguage = detectInitialLanguage();
  try {
    const stored = await AsyncStorage.getItem(LANGUAGE_STORAGE_KEY);
    if (stored === "en" || stored === "hi") {
      startingLanguage = stored;
    }
  } catch {
    // AsyncStorage unavailable — fall back to device-locale detection above.
  }

  await i18n.use(initReactI18next).init({
    resources,
    lng: startingLanguage,
    fallbackLng: "en",
    ns: ["common", "auth", "mySeva", "home", "planet", "donations", "profile", "ngos", "donate", "family"],
    defaultNS: "common",
    interpolation: { escapeValue: false },
    compatibilityJSON: "v4",
  });
}

export default i18n;
