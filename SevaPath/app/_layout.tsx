import {
  DarkTheme,
  DefaultTheme,
  ThemeProvider,
} from "@react-navigation/native";
import { Stack } from "expo-router";
import { StatusBar } from "expo-status-bar";
import "react-native-reanimated";

import { useColorScheme } from "@/hooks/use-color-scheme";

export const unstable_settings = {
  anchor: "(tabs)",
};

export default function RootLayout() {
  const colorScheme = useColorScheme();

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
