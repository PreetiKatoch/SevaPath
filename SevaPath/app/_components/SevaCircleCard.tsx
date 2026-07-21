import { useRouter } from "expo-router";
import React from "react";
import { Image, StyleSheet, TouchableOpacity, View } from "react-native";
import { Text } from "react-native-paper";
import { useTranslation } from "react-i18next";

import { colors, radius, spacing } from "@/constants/sevapath-theme";
import { useHomeScale } from "@/utils/useHomeScale";

const SPROUT_IMAGE = require("@/assets/images/illustrations/seva-circle-sprout.png");
const SPROUT_SIZE = 68;

export default function SevaCircleCard() {
  const router = useRouter();
  const { t } = useTranslation("home");
  const scale = useHomeScale();
  const sproutSize = SPROUT_SIZE * scale;

  // Navigate to Universal Donate with Seva Circle params
  const handleJoinSevaCircle = () => {
    router.push({
      pathname: "/donate",
      params: {
        ngoId: "seva-circle", // Special ID for Seva Circle
        amount: "50", // Default ₹50 monthly
        recurring: "monthly", // Pre-select recurring
        from: "seva-circle", // Track source
      },
    });
  };

  return (
    <View style={[styles.card, { padding: (spacing.sm + 10) * scale }]}>
      <View style={styles.textContainer}>
        <Text style={[styles.title, { fontSize: 15 * scale }]}>{t("sevaCircle.title")}</Text>
        <Text style={[styles.subtitle, { fontSize: 11.5 * scale, lineHeight: 14 * scale }]} numberOfLines={2}>
          {t("sevaCircle.subtitle")}
        </Text>
        <Text style={[styles.price, { fontSize: 11 * scale }]}>{t("sevaCircle.priceFrom")}</Text>

        <TouchableOpacity
          activeOpacity={0.85}
          style={[
            styles.ctaButton,
            { paddingVertical: 6 * scale, paddingHorizontal: spacing.md * scale },
          ]}
          onPress={handleJoinSevaCircle}
        >
          <Text style={[styles.ctaText, { fontSize: 12 * scale }]}>{t("sevaCircle.cta")}</Text>
        </TouchableOpacity>
      </View>

      <View
        style={[
          styles.sproutWrapper,
          { width: sproutSize, height: sproutSize, borderRadius: sproutSize / 2 },
        ]}
      >
        <Image
          source={SPROUT_IMAGE}
          style={{ width: sproutSize, height: sproutSize }}
          resizeMode="cover"
        />
      </View>
    </View>
  );
}

const styles = StyleSheet.create({
  card: {
    flexDirection: "row",
    alignItems: "center",
    gap: spacing.sm,
    backgroundColor: colors.emerald[800],
    borderRadius: radius.xl,
  },
  textContainer: {
    flex: 1,
  },
  title: {
    color: colors.white,
    fontWeight: "800",
    marginBottom: 2,
  },
  subtitle: {
    color: "rgba(255,255,255,0.85)",
  },
  price: {
    color: colors.emerald[100],
    fontWeight: "700",
    marginTop: 4,
    marginBottom: spacing.xs,
  },
  ctaButton: {
    backgroundColor: colors.saffron[600],
    borderRadius: radius.pill,
    alignSelf: "flex-start",
  },
  ctaText: {
    color: colors.white,
    fontWeight: "700",
  },
  sproutWrapper: {
    overflow: "hidden",
    backgroundColor: colors.emerald[800],
  },
});
