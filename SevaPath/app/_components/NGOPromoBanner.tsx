import React, { useEffect, useState } from "react";
import { StyleSheet, Text, TouchableOpacity, View } from "react-native";
import { useRouter } from "expo-router";
import { useTranslation } from "react-i18next";
import { Ionicons } from "@expo/vector-icons";

import ApiService from "@/services/api.service";
import { colors, radius, spacing } from "@/constants/sevapath-theme";
import { useHomeScale } from "@/utils/useHomeScale";

/** Compact Home promo linking to the full NGO list, with the real platform NGO count. */
export default function NGOPromoBanner() {
  const router = useRouter();
  const { t } = useTranslation("home");
  const scale = useHomeScale();
  const badgeSize = 32 * scale;
  const [total, setTotal] = useState<number | null>(null);

  useEffect(() => {
    ApiService.getNGOs({ limit: 1 })
      .then((response: any) => setTotal(typeof response?.total === "number" ? response.total : null))
      .catch((error) => console.error("Failed to load NGO total:", error));
  }, []);

  return (
    <TouchableOpacity
      style={[styles.card, { padding: (spacing.sm + 10) * scale }]}
      activeOpacity={0.85}
      onPress={() => router.push("/ngos")}
    >
      <View style={styles.textContainer}>
        <Text style={[styles.title, { fontSize: 13 * scale }]}>{t("ngoPromo.title")}</Text>
        <Text style={[styles.subtitle, { fontSize: 11 * scale, lineHeight: 14 * scale }]}>
          {total ? t("ngoPromo.subtitle", { count: total }) : t("ngoPromo.subtitleFallback")}
        </Text>
        <Text style={[styles.link, { fontSize: 11 * scale }]}>
          {t("ngoPromo.cta")}{" "}
          <Ionicons name="arrow-forward" size={13 * scale} color={colors.purple[600]} />
        </Text>
      </View>

      <View
        style={[
          styles.badge,
          { width: badgeSize, height: badgeSize, borderRadius: badgeSize / 2 },
        ]}
      >
        <Ionicons name="checkmark" size={16 * scale} color={colors.purple[600]} />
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
  },
  textContainer: {
    flex: 1,
  },
  title: {
    fontWeight: "800",
    color: colors.ink[900],
    marginBottom: 1,
  },
  subtitle: {
    color: colors.ink[700],
  },
  link: {
    fontWeight: "700",
    color: colors.purple[600],
    marginTop: 3,
  },
  badge: {
    backgroundColor: colors.white,
    alignItems: "center",
    justifyContent: "center",
  },
});
