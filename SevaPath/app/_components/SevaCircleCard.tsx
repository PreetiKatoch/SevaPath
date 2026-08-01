import { useRouter } from "expo-router";
import React from "react";
import { StyleSheet, Text, View } from "react-native";
import { Ionicons } from "@expo/vector-icons";
import { useTranslation } from "react-i18next";

import PremiumCard from "@/components/ui/PremiumCard";
import GradientButton from "@/components/ui/GradientButton";
import { colors, spacing } from "@/constants/sevapath-theme";
import { useHomeScale } from "@/utils/useHomeScale";

export default function SevaCircleCard() {
  const router = useRouter();
  const { t } = useTranslation("home");
  const scale = useHomeScale();

  const handleJoinSevaCircle = () => {
    router.push({
      pathname: "/donate",
      params: {
        ngoId: "seva-circle",
        amount: "50",
        recurring: "monthly",
        from: "seva-circle",
      },
    });
  };

  return (
    <PremiumCard style={{ padding: spacing.sm * scale, backgroundColor: colors.purple[100], borderColor: colors.purple[100] }}>
      <View style={styles.row}>
        <View style={[styles.iconCircle, { width: 34 * scale, height: 34 * scale, borderRadius: 17 * scale }]}>
          <Ionicons name="heart" size={16 * scale} color={colors.purple[600]} />
        </View>

        <View style={styles.textCol}>
          <Text style={[styles.title, { fontSize: 14 * scale }]}>{t("sevaCircle.title")}</Text>
          <Text style={[styles.subtitle, { fontSize: 11.5 * scale }]}>{t("sevaCircle.subtitle")}</Text>
          <Text style={[styles.subtitle, { fontSize: 11.5 * scale }]}>{t("sevaCircle.priceFrom")}</Text>
        </View>

        <GradientButton
          variant="outline"
          label={t("sevaCircle.cta")}
          onPress={handleJoinSevaCircle}
        />
      </View>
    </PremiumCard>
  );
}

const styles = StyleSheet.create({
  row: {
    flexDirection: "row",
    alignItems: "center",
    gap: spacing.sm,
  },
  iconCircle: {
    backgroundColor: colors.surface,
    alignItems: "center",
    justifyContent: "center",
  },
  textCol: {
    flex: 1,
  },
  title: {
    fontWeight: "800",
    color: colors.ink[900],
  },
  subtitle: {
    color: colors.ink[700],
    marginTop: 1,
  },
});
