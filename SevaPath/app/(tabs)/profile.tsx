import { Ionicons, MaterialCommunityIcons } from "@expo/vector-icons";
import AsyncStorage from "@react-native-async-storage/async-storage";
import { useFocusEffect, useRouter } from "expo-router";
import React, { useCallback, useState } from "react";
import { ActivityIndicator, Alert, ScrollView, StyleSheet, Text, TouchableOpacity, View } from "react-native";
import { useTranslation } from "react-i18next";
import { useSafeAreaInsets } from "react-native-safe-area-context";

import ApiService from "../../services/api.service";
import PremiumCard from "@/components/ui/PremiumCard";
import GuestGate from "@/components/ui/GuestGate";
import { colors, radius, spacing } from "@/constants/sevapath-theme";

const PROFILE_GUEST_BG = require("@/assets/images/illustrations/man-meditation.png");
const PROFILE_GUEST_ASPECT_RATIO = 1.78;

type MenuItem = {
  key: string;
  icon: keyof typeof MaterialCommunityIcons.glyphMap;
  onPress: () => void;
};

export default function ProfileScreen() {
  const router = useRouter();
  const { t } = useTranslation("profile");
  const insets = useSafeAreaInsets();

  const [loading, setLoading] = useState(true);
  const [hasToken, setHasToken] = useState(false);
  const [name, setName] = useState("");
  const [email, setEmail] = useState<string | null>(null);

  useFocusEffect(
    useCallback(() => {
      checkAuth();
      // eslint-disable-next-line react-hooks/exhaustive-deps
    }, [])
  );

  const checkAuth = async () => {
    try {
      const token = await AsyncStorage.getItem("userToken");
      setHasToken(!!token);
      if (token) await loadProfile();
    } finally {
      setLoading(false);
    }
  };

  const loadProfile = async () => {
    try {
      const profileData: any = await ApiService.getDonorProfile();
      setName(profileData.name || "");
      setEmail(profileData.email || null);
    } catch (error) {
      console.error("Failed to load profile:", error);
      const storedEmail = await AsyncStorage.getItem("userEmail");
      setEmail(storedEmail);
    }
  };

  const handleLogout = async () => {
    try {
      await ApiService.logout();
    } catch (error) {
      console.error("Logout error:", error);
    } finally {
      setHasToken(false);
      setName("");
      setEmail(null);
    }
  };

  if (loading) {
    return (
      <View style={styles.center}>
        <ActivityIndicator size="large" color={colors.saffron[600]} />
      </View>
    );
  }

  if (!hasToken) {
    return (
      <GuestGate
        image={PROFILE_GUEST_BG}
        imageAspectRatio={PROFILE_GUEST_ASPECT_RATIO}
        icon="account-circle"
        title={t("guest.title")}
        description={t("guest.description")}
      />
    );
  }

  const menuItems: MenuItem[] = [
    { key: "editProfile", icon: "account-edit-outline", onPress: () => router.push("/edit-profile") },
    { key: "birthDetails", icon: "star-outline", onPress: () => router.push("/birth-details") },
    { key: "myFamily", icon: "account-group-outline", onPress: () => router.push("/family-members") },
    {
      key: "paymentMethods",
      icon: "credit-card-outline",
      onPress: () =>
        Alert.alert(t("menu.paymentMethodsComingSoonTitle"), t("menu.paymentMethodsComingSoonBody")),
    },
    { key: "settings", icon: "cog-outline", onPress: () => router.push("/settings") },
    { key: "helpSupport", icon: "help-circle-outline", onPress: () => router.push("/help-support") },
    { key: "aboutSevaPath", icon: "information-outline", onPress: () => router.push("/about-sevapath") },
  ];

  return (
    <ScrollView style={styles.container} contentContainerStyle={[styles.content, { paddingTop: insets.top + spacing.lg }]}>
      <Text style={styles.headerTitle}>{t("title")}</Text>

      <PremiumCard style={styles.userCard}>
        <View style={styles.avatar}>
          <Text style={styles.avatarText}>{(name || email || "S").charAt(0).toUpperCase()}</Text>
        </View>
        <View style={{ flex: 1 }}>
          <Text style={styles.userName}>{name || "Sevak"}</Text>
          {email && <Text style={styles.userEmail}>{email}</Text>}
        </View>
        <TouchableOpacity onPress={() => router.push("/edit-profile")}>
          <Text style={styles.editLink}>{t("menu.editProfile")} ›</Text>
        </TouchableOpacity>
      </PremiumCard>

      <PremiumCard style={styles.menuCard} padded={false}>
        {menuItems.map((item, i) => (
          <TouchableOpacity
            key={item.key}
            style={[styles.menuRow, i < menuItems.length - 1 && styles.menuRowBorder]}
            onPress={item.onPress}
          >
            <View style={styles.menuIconWrap}>
              <MaterialCommunityIcons name={item.icon} size={20} color={colors.purple[600]} />
            </View>
            <View style={{ flex: 1 }}>
              <Text style={styles.menuLabel}>{t(`menu.${item.key}`)}</Text>
              <Text style={styles.menuSub}>{t(`menu.${item.key}Sub`)}</Text>
            </View>
            <Ionicons name="chevron-forward" size={18} color={colors.ink[300]} />
          </TouchableOpacity>
        ))}
      </PremiumCard>

      <TouchableOpacity style={styles.logoutButton} onPress={handleLogout}>
        <Text style={styles.logoutText}>{t("menu.logout")}</Text>
      </TouchableOpacity>
    </ScrollView>
  );
}

const styles = StyleSheet.create({
  container: { flex: 1, backgroundColor: colors.cream },
  center: { flex: 1, justifyContent: "center", alignItems: "center", backgroundColor: colors.cream },
  content: { padding: spacing.lg, paddingBottom: spacing.xxxl },

  headerTitle: { fontSize: 24, fontWeight: "800", color: colors.ink[900], marginBottom: spacing.lg },

  userCard: { flexDirection: "row", alignItems: "center", marginBottom: spacing.lg },
  avatar: {
    width: 56,
    height: 56,
    borderRadius: 28,
    backgroundColor: colors.saffron[600],
    alignItems: "center",
    justifyContent: "center",
    marginRight: spacing.md,
  },
  avatarText: { color: colors.white, fontSize: 22, fontWeight: "800" },
  userName: { fontSize: 17, fontWeight: "700", color: colors.ink[900] },
  userEmail: { fontSize: 13, color: colors.ink[500], marginTop: 2 },
  editLink: { fontSize: 12, fontWeight: "700", color: colors.purple[600] },

  menuCard: { marginBottom: spacing.xl, overflow: "hidden" },
  menuRow: { flexDirection: "row", alignItems: "center", padding: spacing.lg },
  menuRowBorder: { borderBottomWidth: 1, borderBottomColor: colors.border },
  menuIconWrap: {
    width: 40,
    height: 40,
    borderRadius: radius.md,
    backgroundColor: colors.purple[100],
    alignItems: "center",
    justifyContent: "center",
    marginRight: spacing.md,
  },
  menuLabel: { fontSize: 14.5, fontWeight: "700", color: colors.ink[900] },
  menuSub: { fontSize: 12, color: colors.ink[500], marginTop: 2 },

  logoutButton: {
    borderWidth: 1,
    borderColor: colors.danger,
    borderRadius: radius.lg,
    paddingVertical: spacing.md,
    alignItems: "center",
  },
  logoutText: { color: colors.danger, fontSize: 15, fontWeight: "700" },
});
