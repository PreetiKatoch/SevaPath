import React, { useEffect, useState } from "react";
import { Image, ScrollView, StyleSheet, Text, TouchableOpacity, View } from "react-native";
import { LinearGradient } from "expo-linear-gradient";
import { Ionicons } from "@expo/vector-icons";
import { Stack, useLocalSearchParams, useRouter } from "expo-router";
import { useTranslation } from "react-i18next";
import AsyncStorage from "@react-native-async-storage/async-storage";

import { GRAHAS, GrahaKey } from "@/app/staticdata/aboutgrahas";
import ApiService from "@/services/api.service";
import PremiumCard from "@/components/ui/PremiumCard";
import GradientButton from "@/components/ui/GradientButton";
import PlanetGlowMotif from "@/components/illustrations/PlanetGlowMotif";
import { colors, gradients, radius, spacing } from "@/constants/sevapath-theme";

type CauseGroup = { cause: string; count: number };

/**
 * Planet Detail — the redesign's core "Planet -> Cause -> NGO -> Donation" screen.
 * Supersedes the old all-planets navgraha-remedies.tsx sticky-scroll page.
 */
export default function PlanetDetailScreen() {
  const { key } = useLocalSearchParams<{ key: string }>();
  const router = useRouter();
  const { t, i18n } = useTranslation("planet");

  const graha = GRAHAS.find((g) => g.key === key) ?? GRAHAS[0];
  const checklist = i18n.language === "hi" ? graha.checklistHi : graha.checklist;

  const [isActivePlanet, setIsActivePlanet] = useState(false);
  const [causeGroups, setCauseGroups] = useState<CauseGroup[]>([]);
  const [loadingCauses, setLoadingCauses] = useState(true);

  useEffect(() => {
    checkActivePlanet();
    loadMatchingNGOs();
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [graha.key]);

  const checkActivePlanet = async () => {
    try {
      const token = await AsyncStorage.getItem("userToken");
      if (!token) return;
      const periods: any = await ApiService.getDashaPeriods();
      setIsActivePlanet(periods?.mahadasha?.planet === graha.key);
    } catch {
      // Not logged in or no birth details yet -- fine, just skip the badge.
    }
  };

  const loadMatchingNGOs = async () => {
    try {
      setLoadingCauses(true);
      const response: any = await ApiService.searchNGOsByPlanet(graha.key);
      const list = response.results || response || [];
      const counts = new Map<string, number>();
      list.forEach((ngo: any) => {
        (ngo.causes || []).forEach((cause: string) => {
          counts.set(cause, (counts.get(cause) || 0) + 1);
        });
      });
      setCauseGroups(Array.from(counts.entries()).map(([cause, count]) => ({ cause, count })));
    } catch (error) {
      console.error("Failed to load NGOs for planet:", error);
    } finally {
      setLoadingCauses(false);
    }
  };

  return (
    <ScrollView style={styles.container} contentContainerStyle={styles.content}>
      <Stack.Screen options={{ headerTitle: `${graha.key} (${graha.englishName})` }} />

      <LinearGradient colors={gradients.planetDetail} style={styles.hero}>
        <PlanetGlowMotif size={220} color={graha.chipColor} />
        <Image source={graha.icon} style={styles.heroIcon} resizeMode="cover" />
        {isActivePlanet && (
          <View style={[styles.activeBadge, { borderColor: graha.chipColor }]}>
            <Text style={styles.activeBadgeText}>{t("activePlanet")}</Text>
          </View>
        )}
      </LinearGradient>

      <Text style={styles.sectionTitle}>{t("about", { planet: graha.key })}</Text>
      <Text style={styles.themeLine}>{graha.theme}</Text>
      <Text style={styles.bodyText}>{graha.theme}. {graha.shortRemedy}</Text>

      <PremiumCard style={styles.card}>
        <Text style={styles.cardTitle}>{t("strongWhen", { planet: graha.key })}</Text>
        {checklist.map((line, i) => (
          <View key={i} style={styles.checkRow}>
            <Ionicons name="checkmark-circle" size={16} color={colors.success} />
            <Text style={styles.checkText}>{line}</Text>
          </View>
        ))}
      </PremiumCard>

      <PremiumCard style={styles.card}>
        <Text style={styles.cardTitle}>{t("recommendedSeva")}</Text>
        {!loadingCauses && causeGroups.length === 0 && (
          <Text style={styles.bodyText}>{graha.shortRemedy}</Text>
        )}
        {causeGroups.map((group) => (
          <TouchableOpacity
            key={group.cause}
            style={styles.causeRow}
            onPress={() => router.push(`/ngos?planet=${graha.key}&cause=${encodeURIComponent(group.cause)}`)}
          >
            <View style={{ flex: 1 }}>
              <Text style={styles.causeName}>{group.cause}</Text>
              <Text style={styles.causeSub}>{t("matchingNGOs", { count: group.count, cause: group.cause })}</Text>
            </View>
            <Ionicons name="chevron-forward" size={18} color={colors.ink[300]} />
          </TouchableOpacity>
        ))}
        <GradientButton
          label={t("viewNGOsAndDonate")}
          onPress={() => router.push(`/ngos?planet=${graha.key}`)}
          style={{ marginTop: spacing.md }}
        />
      </PremiumCard>

      <PremiumCard style={styles.card}>
        <View style={styles.remediesRow}>
          <Ionicons name="book-outline" size={20} color={colors.purple[600]} />
          <View style={{ flex: 1, marginLeft: spacing.sm }}>
            <Text style={styles.cardTitle}>{t("remediesGuidance")}</Text>
            <Text style={styles.bodyText}>{t("remediesGuidanceBody", { planet: graha.key })}</Text>
          </View>
        </View>
        <Text style={styles.longRemedy}>{graha.longRemedy}</Text>
      </PremiumCard>

      <PremiumCard style={styles.card}>
        <Text style={styles.cardTitle}>{t("mantraFor", { planet: graha.key })}</Text>
        <View style={styles.mantraRow}>
          <View style={{ flex: 1 }}>
            <Text style={styles.mantraSanskrit}>{graha.mantra.sanskrit}</Text>
            <Text style={styles.mantraTransliteration}>{graha.mantra.transliteration}</Text>
          </View>
          <View style={styles.playButton}>
            <Ionicons name="play" size={18} color={colors.purple[600]} />
          </View>
        </View>
      </PremiumCard>
    </ScrollView>
  );
}

const styles = StyleSheet.create({
  container: { flex: 1, backgroundColor: colors.cream },
  content: { paddingBottom: spacing.xxxl },

  hero: {
    height: 280,
    alignItems: "center",
    justifyContent: "center",
  },
  heroIcon: {
    position: "absolute",
    width: 96,
    height: 96,
    borderRadius: 48,
  },
  activeBadge: {
    position: "absolute",
    bottom: spacing.lg,
    right: spacing.lg,
    backgroundColor: "rgba(0,0,0,0.35)",
    borderWidth: 1,
    borderRadius: radius.pill,
    paddingHorizontal: spacing.md,
    paddingVertical: spacing.xs,
  },
  activeBadgeText: { color: colors.white, fontSize: 11, fontWeight: "700" },

  sectionTitle: {
    fontSize: 18,
    fontWeight: "800",
    color: colors.ink[900],
    marginTop: spacing.xl,
    marginHorizontal: spacing.lg,
  },
  themeLine: {
    fontSize: 12,
    fontWeight: "700",
    color: colors.purple[600],
    marginHorizontal: spacing.lg,
    marginTop: 2,
  },
  bodyText: {
    fontSize: 14,
    color: colors.ink[700],
    lineHeight: 20,
    marginHorizontal: spacing.lg,
    marginTop: spacing.sm,
  },

  card: {
    marginHorizontal: spacing.lg,
    marginTop: spacing.lg,
  },
  cardTitle: {
    fontSize: 15,
    fontWeight: "700",
    color: colors.ink[900],
    marginBottom: spacing.sm,
  },
  checkRow: { flexDirection: "row", alignItems: "center", marginBottom: spacing.sm },
  checkText: { marginLeft: spacing.sm, color: colors.ink[700], fontSize: 13.5, flex: 1 },

  causeRow: {
    flexDirection: "row",
    alignItems: "center",
    paddingVertical: spacing.sm,
    borderTopWidth: 1,
    borderTopColor: colors.border,
  },
  causeName: { fontSize: 14, fontWeight: "700", color: colors.ink[900] },
  causeSub: { fontSize: 12, color: colors.ink[500], marginTop: 2 },

  remediesRow: { flexDirection: "row", alignItems: "flex-start" },
  longRemedy: {
    fontSize: 13.5,
    color: colors.ink[700],
    lineHeight: 20,
    marginTop: spacing.md,
  },

  mantraRow: { flexDirection: "row", alignItems: "center" },
  mantraSanskrit: { fontSize: 20, fontWeight: "700", color: colors.ink[900] },
  mantraTransliteration: { fontSize: 13, color: colors.ink[500], marginTop: 4, fontStyle: "italic" },
  playButton: {
    width: 40,
    height: 40,
    borderRadius: 20,
    backgroundColor: colors.purple[100],
    alignItems: "center",
    justifyContent: "center",
    marginLeft: spacing.md,
  },
});
