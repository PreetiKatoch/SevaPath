import React, { useEffect, useState } from "react";
import { Image, StyleSheet, Text, TouchableOpacity, View } from "react-native";
import { Ionicons } from "@expo/vector-icons";
import { useRouter } from "expo-router";
import AsyncStorage from "@react-native-async-storage/async-storage";
import { useTranslation } from "react-i18next";

import ApiService from "@/services/api.service";
import PremiumCard from "@/components/ui/PremiumCard";
import { colors, radius, spacing } from "@/constants/sevapath-theme";
import { useHomeScale } from "@/utils/useHomeScale";

// Reuses the hands/heart illustration that used to be Seva Circle's background photo --
// it's unused now that Seva Circle is a flat lavender card, and fits an "impact" thumbnail.
const THUMBNAIL = require("@/assets/images/illustrations/SevaCircleCard-img.png");

/**
 * Home's guest-visible impact teaser. Shows a generic community message until the
 * donor has made at least one donation, then switches to the personal "impact story"
 * framing. Copy stays generic either way -- there's no backend field for a real
 * per-donor "lives reached" count (see ImpactStats), so no number is fabricated.
 */
export default function TrustSection() {
  const router = useRouter();
  const { t } = useTranslation("home");
  const scale = useHomeScale();
  const [hasDonated, setHasDonated] = useState(false);

  useEffect(() => {
    (async () => {
      const token = await AsyncStorage.getItem("userToken");
      if (!token) return;

      try {
        const response: any = await ApiService.getDonationHistory({ limit: 1 });
        const donations = Array.isArray(response) ? response : response.donations || [];
        setHasDonated(donations.length > 0);
      } catch (error) {
        console.error("Failed to check donation history:", error);
      }
    })();
  }, []);

  return (
    <PremiumCard style={{ padding: spacing.sm * scale, backgroundColor: colors.purple[100], borderColor: colors.purple[100] }}>
      <View style={styles.row}>
        <View style={[styles.iconCircle, { width: 34 * scale, height: 34 * scale, borderRadius: 17 * scale }]}>
          <Ionicons name="play" size={16 * scale} color={colors.purple[600]} />
        </View>

        <View style={styles.textCol}>
          {hasDonated ? (
            <>
              <View style={styles.titleRow}>
                <Text style={[styles.title, { fontSize: 14 * scale }]}>{t("impactStory.title")}</Text>
                <View style={styles.badge}>
                  <Text style={[styles.badgeText, { fontSize: 9.5 * scale }]}>{t("impactStory.badge")}</Text>
                </View>
              </View>
              <Text style={[styles.subtitle, { fontSize: 11.5 * scale }]} numberOfLines={2}>
                {t("impactStory.subtitle")}
              </Text>
              <TouchableOpacity onPress={() => router.push("/(tabs)/my-seva")} hitSlop={6}>
                <Text style={[styles.watchNow, { fontSize: 12 * scale }]}>{t("impactStory.watchNow")} →</Text>
              </TouchableOpacity>
            </>
          ) : (
            <>
              <Text style={[styles.title, { fontSize: 13 * scale, lineHeight: 17 * scale }]}>
                {t("impactStory.newUserMessage")}
              </Text>
              <TouchableOpacity onPress={() => router.push("/(tabs)/my-seva")} hitSlop={6}>
                <Text style={[styles.watchNow, { fontSize: 12 * scale }]}>▶️ {t("impactStory.watchStory")}</Text>
              </TouchableOpacity>
            </>
          )}
        </View>

        <View style={[styles.thumbWrap, { width: 56 * scale, height: 56 * scale }]}>
          <Image source={THUMBNAIL} style={styles.thumbImage} resizeMode="cover" />
          <View style={styles.playOverlay}>
            <Ionicons name="play" size={12 * scale} color={colors.white} />
          </View>
        </View>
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
  titleRow: {
    flexDirection: "row",
    alignItems: "center",
    gap: 6,
  },
  title: {
    fontWeight: "800",
    color: colors.ink[900],
  },
  badge: {
    backgroundColor: colors.purple[600],
    borderRadius: radius.pill,
    paddingHorizontal: 6,
    paddingVertical: 1,
  },
  badgeText: {
    color: colors.white,
    fontWeight: "700",
  },
  subtitle: {
    color: colors.ink[700],
    marginTop: 1,
  },
  watchNow: {
    color: colors.purple[600],
    fontWeight: "700",
    marginTop: 2,
  },
  thumbWrap: {
    borderRadius: radius.md,
    overflow: "hidden",
  },
  thumbImage: {
    width: "100%",
    height: "100%",
  },
  playOverlay: {
    position: "absolute",
    top: 0,
    left: 0,
    right: 0,
    bottom: 0,
    alignItems: "center",
    justifyContent: "center",
    backgroundColor: "rgba(0,0,0,0.25)",
  },
});
