import { MaterialCommunityIcons } from "@expo/vector-icons";
import { Tabs } from "expo-router";
import { useTranslation } from "react-i18next";

import { colors } from "@/constants/sevapath-theme";

// app/(tabs)/_layout.tsx — Home / My Seva / My Donations / Profile
export default function TabsLayout() {
  const { t } = useTranslation("common");

  return (
    <Tabs
      screenOptions={{
        headerShown: false,
        tabBarActiveTintColor: colors.purple[600],
        tabBarInactiveTintColor: colors.ink[500],
        tabBarLabelStyle: { fontSize: 14 },
      }}
    >
      <Tabs.Screen
        name="index"
        options={{
          title: t("tabs.home"),
          tabBarIcon: ({ color }) => (
            <MaterialCommunityIcons
              name="home-variant"
              size={28}
              color={color}
            />
          ),
        }}
      />
      <Tabs.Screen
        name="my-seva"
        options={{
          title: t("tabs.ourNGOs"),
          tabBarIcon: ({ color }) => (
            <MaterialCommunityIcons name="charity" size={28} color={color} />
          ),
        }}
      />
      <Tabs.Screen
        name="history"
        options={{
          title: t("tabs.mySeva"),
          tabBarIcon: ({ color }) => (
            <MaterialCommunityIcons name="hand-coin" size={28} color={color} />
          ),
        }}
      />
      <Tabs.Screen
        name="profile"
        options={{
          title: t("tabs.profile"),
          tabBarIcon: ({ color }) => (
            <MaterialCommunityIcons
              name="account-circle"
              size={28}
              color={color}
            />
          ),
        }}
      />
    </Tabs>
  );
}
