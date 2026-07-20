import {
  DarkTheme,
  DefaultTheme,
  ThemeProvider,
} from "@react-navigation/native";
import { Stack } from "expo-router";
import { StatusBar } from "expo-status-bar";
import "react-native-reanimated";
import { useEffect, useState } from "react";
import { Platform } from "react-native";

import { useColorScheme } from "@/hooks/use-color-scheme";
import { initI18n } from "@/i18n";

export const unstable_settings = {
  anchor: "(tabs)",
};

export default function RootLayout() {
  const colorScheme = useColorScheme();
  const [i18nReady, setI18nReady] = useState(false);

  useEffect(() => {
    initI18n().then(() => setI18nReady(true));
  }, []);

  // On web, ensure scrollbars are always visible when content overflows
  useEffect(() => {
    if (Platform.OS === 'web' && typeof document !== 'undefined') {
      const style = document.createElement('style');
      style.textContent = `
        /* Always show scrollbars on web when content overflows */
        [data-testid="scroll-view"], [class*="r-overflow"] {
          overflow: auto !important;
        }
        /* High-contrast orange scrollbar */
        ::-webkit-scrollbar {
          width: 10px;
          height: 10px;
        }
        ::-webkit-scrollbar-track {
          background: rgba(255, 255, 255, 0.15);
          border-radius: 5px;
        }
        ::-webkit-scrollbar-thumb {
          background: #fa820b;
          border-radius: 5px;
          border: 1px solid rgba(255, 255, 255, 0.3);
        }
        ::-webkit-scrollbar-thumb:hover {
          background: #e0720a;
        }
        /* Firefox scrollbar */
        * {
          scrollbar-width: auto;
          scrollbar-color: #fa820b rgba(255, 255, 255, 0.15);
        }
        /* Ensure html/body allow scrolling */
        html, body, #root {
          overflow: auto;
        }
      `;
      document.head.appendChild(style);
      return () => { document.head.removeChild(style); };
    }
  }, []);

  if (!i18nReady) {
    // i18next resolves in a couple of ms (bundled JSON, no network); a brief blank
    // frame here is preferable to screens flashing untranslated/fallback strings.
    return null;
  }

  return (
    <ThemeProvider value={colorScheme === "dark" ? DarkTheme : DefaultTheme}>
      <Stack
        screenOptions={{
          // ✅ 1. Show Header Globally
          headerShown: true,

          // ✅ 2. Style: Dark Purple Background
          headerStyle: {
            backgroundColor: "#211b3b",
          },

          // ✅ 3. White Arrow
          headerTintColor: "#fff",

          // ✅ 4. REMOVE ALL TEXT
          headerTitle: "", // No title in center
          headerBackTitle: "", // No "Back" text next to arrow

          // Remove border line/shadow for a clean flat look
          headerShadowVisible: false,
        }}
      >
        {/* 
           (tabs) is special: It has its own internal headers/tab bar.
           We HIDE the Stack header for (tabs) so we don't get double headers 
           on Home/Profile/History screens.
        */}
        <Stack.Screen name="(tabs)" options={{ headerShown: false }} />

        {/* Modal Exception */}
        <Stack.Screen
          name="modal"
          options={{ presentation: "modal", title: "Modal" }}
        />

        {/* All other screens (donate, ngos, etc.) will inherit the Global Options above */}
      </Stack>
      <StatusBar style="light" />
    </ThemeProvider>
  );
}
