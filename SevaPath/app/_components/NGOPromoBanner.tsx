import React, { useEffect, useState } from "react";
import { StyleSheet, Text, TouchableOpacity, View } from "react-native";
import { useRouter } from "expo-router";
import { useTranslation } from "react-i18next";
import { Ionicons } from "@expo/vector-icons";

import ApiService from "@/services/api.service";
import { colors, radius, spacing, type } from "@/constants/sevapath-theme";

/** Compact Home promo linking to the full NGO list, with the real platform NGO count. */
export default function NGOPromoBanner() {
  const router = useRouter();
  const { t } = useTranslation("home");
  const [total, setTotal] = useState<number | null>(null);

  useEffect(() => {
    ApiService.getNGOs({ limit: 1 })
      .then((response: any) => setTotal(typeof response?.total === "number" ? response.total : null))
      .catch((error) => console.error("Failed to load NGO total:", error));
  }, []);

  return (
    <TouchableOpacity
      style={styles.card}
      activeOpacity={0.85}
      onPress={() => router.push("/ngos")}
    >
      <View style={styles.textContainer}>
        <Text style={styles.title}>{t("ngoPromo.title")}</Text>
        <Text style={styles.subtitle}>
          {total ? t("ngoPromo.subtitle", { count: total }) : t("ngoPromo.subtitleFallback")}
        </Text>
        <Text style={styles.link}>
          {t("ngoPromo.cta")} <Ionicons name="arrow-forward" size={13} color={colors.purple[600]} />
        </Text>
      </View>

      <View style={styles.badge}>
        <Ionicons name="checkmark" size={16} color={colors.purple[600]} />
      </View>
    </TouchableOpacity>
  );
}

const styles = StyleSheet.create({
  card: {
    flexDirection: "row",
    alignItems: "center",
    gap: spacing.sm,
    backgroundColor: colors.purple[100],
    borderRadius: radius.xl,
    padding: spacing.sm,
  },
  textContainer: {
    flex: 1,
  },
  title: {
    fontSize: 13,
    fontWeight: "800",
    color: colors.ink[900],
    marginBottom: 1,
  },
  subtitle: {
    fontSize: 11,
    color: colors.ink[700],
    lineHeight: 14,
  },
  link: {
    fontSize: 11,
    fontWeight: "700",
    color: colors.purple[600],
    marginTop: 3,
  },
  badge: {
    width: 32,
    height: 32,
    borderRadius: 16,
    backgroundColor: colors.white,
    alignItems: "center",
    justifyContent: "center",
  },
});
