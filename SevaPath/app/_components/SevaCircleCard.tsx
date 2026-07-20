import { useRouter } from "expo-router";
import React from "react";
import { Image, StyleSheet, TouchableOpacity, View } from "react-native";
import { Text } from "react-native-paper";
import { useTranslation } from "react-i18next";

import { colors, radius, spacing } from "@/constants/sevapath-theme";

const SPROUT_IMAGE = require("@/assets/images/illustrations/seva-circle-sprout.png");
const SPROUT_SIZE = 92;

export default function SevaCircleCard() {
  const router = useRouter();
  const { t } = useTranslation("home");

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
    <View style={styles.card}>
      <View style={styles.textContainer}>
        <Text style={styles.title}>{t("sevaCircle.title")}</Text>
        <Text style={styles.subtitle}>{t("sevaCircle.subtitle")}</Text>
        <Text style={styles.subtitle}>{t("sevaCircle.subtitle2")}</Text>
        <Text style={styles.price}>{t("sevaCircle.priceFrom")}</Text>

        <TouchableOpacity activeOpacity={0.85} style={styles.ctaButton} onPress={handleJoinSevaCircle}>
          <Text style={styles.ctaText}>{t("sevaCircle.cta")}</Text>
        </TouchableOpacity>
      </View>

      <View style={styles.sproutWrapper}>
        <Image source={SPROUT_IMAGE} style={styles.sproutImage} resizeMode="cover" />
      </View>
    </View>
  );
}

const styles = StyleSheet.create({
  card: {
    flexDirection: "row",
    alignItems: "center",
    gap: spacing.md,
    backgroundColor: colors.saffron[100],
    borderRadius: radius.xl,
    padding: spacing.lg,
  },
  textContainer: {
    flex: 1,
  },
  title: {
    color: colors.ink[900],
    fontSize: 20,
    fontWeight: "800",
    marginBottom: 6,
  },
  subtitle: {
    color: colors.ink[700],
    fontSize: 13.5,
    lineHeight: 19,
  },
  price: {
    color: colors.purple[700],
    fontSize: 13,
    fontWeight: "700",
    marginTop: spacing.sm,
    marginBottom: spacing.md,
  },
  ctaButton: {
    backgroundColor: colors.saffron[600],
    borderRadius: radius.pill,
    paddingVertical: 10,
    paddingHorizontal: spacing.xl,
    alignSelf: "flex-start",
  },
  ctaText: {
    color: colors.white,
    fontWeight: "700",
    fontSize: 14,
  },
  sproutWrapper: {
    width: SPROUT_SIZE,
    height: SPROUT_SIZE,
    borderRadius: SPROUT_SIZE / 2,
    overflow: "hidden",
    backgroundColor: colors.saffron[100],
  },
  sproutImage: {
    width: SPROUT_SIZE,
    height: SPROUT_SIZE,
  },
});
