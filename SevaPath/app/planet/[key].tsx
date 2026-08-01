import React, { useEffect, useState } from "react";
import { Image, ScrollView, Share, StyleSheet, Text, TouchableOpacity, View } from "react-native";
import { Ionicons, MaterialCommunityIcons } from "@expo/vector-icons";
import { Stack, useLocalSearchParams, useRouter } from "expo-router";
import { useTranslation } from "react-i18next";
import AsyncStorage from "@react-native-async-storage/async-storage";

import { GRAHAS } from "@/app/staticdata/aboutgrahas";
import ApiService from "@/services/api.service";
import PremiumCard from "@/components/ui/PremiumCard";
import GradientButton from "@/components/ui/GradientButton";
import PlanetGlowMotif from "@/components/illustrations/PlanetGlowMotif";
import { colors, radius, spacing } from "@/constants/sevapath-theme";
import { goBack } from "@/utils/navigation";

type CauseGroup = { cause: string; count: number };

function getCauseIcon(cause: string): string {
  const p = cause.toLowerCase();
  if (p.includes("educat") || p.includes("school") || p.includes("vidya")) return "school";
  if (p.includes("food") || p.includes("hunger") || p.includes("nutrition")) return "food-apple-outline";
  if (p.includes("elder")) return "account-supervisor";
  if (p.includes("child")) return "human-child";
  if (p.includes("health") || p.includes("medic")) return "heart-pulse";
  if (p.includes("women") || p.includes("girl") || p.includes("mahila")) return "gender-female";
  if (p.includes("cloth")) return "tshirt-crew";
  if (p.includes("veteran") || p.includes("soldier")) return "shield-star";
  if (p.includes("widow") || p.includes("dalit")) return "hand-heart";
  if (p.includes("skill")) return "hammer-wrench";
  if (p.includes("animal") || p.includes("cow") || p.includes("gau")) return "paw";
  if (p.includes("environ") || p.includes("tree")) return "leaf";
  if (p.includes("blood")) return "water";
  return "heart-outline";
}

function formatCauseLabel(cause: string): string {
  return cause.replace(/_/g, " ").replace(/\b\w/g, (c) => c.toUpperCase());
}

/**
 * Planet Detail — the redesign's core "Planet -> Cause -> NGO -> Donation" screen.
 */
export default function PlanetDetailScreen() {
  const { key } = useLocalSearchParams<{ key: string }>();
  const router = useRouter();
  const { t, i18n } = useTranslation("planet");

  const graha = GRAHAS.find((g) => g.key === key) ?? GRAHAS[0];
  const checklist = i18n.language === "hi" ? graha.checklistHi : graha.checklist;

  const [isActivePlanet, setIsActivePlanet] = useState(false);
  const [causeGroups, setCauseGroups] = useState<CauseGroup[]>([]);
  const [remediesExpanded, setRemediesExpanded] = useState(false);
  const [mantraExpanded, setMantraExpanded] = useState(false);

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
    }
  };

  const handleShare = () => {
    Share.share({
      message: `${graha.key} (${graha.englishName}) — ${graha.theme}. ${graha.significance}`,
    }).catch(() => {});
  };

  return (
    <View style={styles.container}>
      <Stack.Screen options={{ headerShown: false }} />

      <View style={styles.header}>
        <TouchableOpacity style={styles.headerBtn} onPress={() => goBack(router)} hitSlop={8}>
          <Ionicons name="chevron-back" size={22} color={colors.ink[900]} />
        </TouchableOpacity>
        <Text style={styles.headerTitle} numberOfLines={1}>
          {graha.key} ({graha.englishName})
        </Text>
        <TouchableOpacity style={styles.headerBtn} onPress={handleShare} hitSlop={8}>
          <Ionicons name="share-outline" size={19} color={colors.ink[900]} />
        </TouchableOpacity>
      </View>

      <ScrollView contentContainerStyle={styles.content} showsVerticalScrollIndicator={false}>
        <View style={styles.heroRow}>
          <View style={styles.heroIconWrap}>
            <View style={styles.heroGlow}>
              <PlanetGlowMotif size={140} color={graha.chipColor} />
            </View>
            <Image source={graha.icon} style={styles.heroIcon} resizeMode="cover" />
            {isActivePlanet && <View style={[styles.activeDot, { backgroundColor: graha.chipColor }]} />}
          </View>

          <View style={styles.heroTextCol}>
            <Text style={styles.title}>
              {graha.key} ({graha.englishName})
            </Text>
            <Text style={[styles.themeLine, { color: graha.chipColor }]}>{graha.theme}</Text>
          </View>
        </View>

        <Text style={styles.bodyText}>{graha.significance}</Text>

        <View style={styles.sectionTitleRow}>
          <Ionicons name="sparkles" size={14} color={colors.purple[600]} />
          <Text style={styles.sectionTitle}>{t("strongWhen", { planet: graha.key })}</Text>
        </View>
        <PremiumCard style={styles.card}>
          <View style={styles.checklistGrid}>
            {checklist.map((line, i) => (
              <View key={i} style={styles.checklistItem}>
                <View style={styles.checklistIconCircle}>
                  <MaterialCommunityIcons name={graha.checklistIcons[i] as any} size={20} color={colors.success} />
                </View>
                <Text style={styles.checklistText} numberOfLines={4}>
                  {line}
                </Text>
              </View>
            ))}
          </View>
        </PremiumCard>

        <PremiumCard style={[styles.card, styles.sevaCard]}>
          <View style={styles.sevaHeaderRow}>
            <MaterialCommunityIcons name="hand-heart" size={18} color={colors.saffron[700]} />
            <Text style={styles.sevaLabel}>{t("recommendedSeva")}</Text>
          </View>
          <Text style={styles.sevaTitle}>{t("causesAlignWith", { planet: graha.key })}</Text>

          {causeGroups.length > 0 ? (
            <ScrollView
              horizontal
              showsHorizontalScrollIndicator={false}
              contentContainerStyle={{ gap: spacing.md, marginTop: spacing.md }}
            >
              {causeGroups.map((group) => (
                <TouchableOpacity
                  key={group.cause}
                  style={styles.causeItem}
                  onPress={() => router.push(`/ngos?planet=${graha.key}&cause=${encodeURIComponent(group.cause)}`)}
                >
                  <View style={styles.causeIconCircle}>
                    <MaterialCommunityIcons name={getCauseIcon(group.cause) as any} size={22} color={colors.saffron[700]} />
                  </View>
                  <Text style={styles.causeLabel} numberOfLines={2}>
                    {formatCauseLabel(group.cause)}
                  </Text>
                  <Text style={styles.causeCount}>{t("ngoCount", { count: group.count })}</Text>
                </TouchableOpacity>
              ))}
            </ScrollView>
          ) : (
            <Text style={[styles.bodyText, { marginTop: spacing.md, marginHorizontal: 0 }]}>{graha.shortRemedy}</Text>
          )}

          <GradientButton
            label={t("viewNGOsForCauses")}
            onPress={() => router.push(`/ngos?planet=${graha.key}`)}
            style={{ marginTop: spacing.md }}
          />

          <View style={styles.trustRow}>
            <Ionicons name="shield-checkmark-outline" size={13} color={colors.ink[500]} />
            <Text style={styles.trustText}>{t("trustLine")}</Text>
          </View>
        </PremiumCard>

        <PremiumCard style={styles.card}>
          <TouchableOpacity style={styles.collapsibleHeader} onPress={() => setRemediesExpanded((v) => !v)}>
            <View style={styles.collapsibleIconCircle}>
              <Ionicons name="book-outline" size={18} color={colors.purple[600]} />
            </View>
            <View style={{ flex: 1 }}>
              <Text style={styles.cardTitle}>{t("remediesGuidance")}</Text>
              <Text style={styles.collapsedTeaser} numberOfLines={1}>
                {t("remediesGuidanceBody", { planet: graha.key })}
              </Text>
            </View>
            <Ionicons name={remediesExpanded ? "chevron-up" : "chevron-down"} size={18} color={colors.ink[300]} />
          </TouchableOpacity>
          {remediesExpanded && <Text style={styles.longRemedy}>{graha.longRemedy}</Text>}
        </PremiumCard>

        <PremiumCard style={styles.card}>
          <TouchableOpacity style={styles.collapsibleHeader} onPress={() => setMantraExpanded((v) => !v)}>
            <View style={styles.collapsibleIconCircle}>
              <Text style={styles.omText}>ॐ</Text>
            </View>
            <View style={{ flex: 1 }}>
              <Text style={styles.cardTitle}>{t("mantraFor", { planet: graha.key })}</Text>
              <Text style={styles.collapsedTeaser} numberOfLines={1}>
                {graha.mantra.sanskrit} · {graha.mantra.transliteration}
              </Text>
            </View>
            <Ionicons name={mantraExpanded ? "chevron-up" : "chevron-down"} size={18} color={colors.ink[300]} />
          </TouchableOpacity>
          {mantraExpanded && (
            <View style={styles.mantraRow}>
              <Text style={styles.mantraSanskrit}>{graha.mantra.sanskrit}</Text>
              <Text style={styles.mantraTransliteration}>{graha.mantra.transliteration}</Text>
            </View>
          )}
        </PremiumCard>

        <View style={styles.closingBanner}>
          <Ionicons name="shield-checkmark" size={16} color={colors.purple[600]} />
          <Text style={styles.closingBannerText}>{t("closingBanner")}</Text>
        </View>
      </ScrollView>
    </View>
  );
}

const styles = StyleSheet.create({
  container: { flex: 1, backgroundColor: colors.cream },
  header: {
    flexDirection: "row",
    alignItems: "center",
    justifyContent: "space-between",
    paddingHorizontal: spacing.lg,
    paddingTop: spacing.lg,
    paddingBottom: spacing.sm,
  },
  headerBtn: {
    width: 36,
    height: 36,
    borderRadius: 18,
    backgroundColor: colors.surface,
    alignItems: "center",
    justifyContent: "center",
  },
  headerTitle: { flex: 1, textAlign: "center", fontSize: 16, fontWeight: "800", color: colors.ink[900], marginHorizontal: spacing.sm },

  content: { paddingHorizontal: spacing.lg, paddingBottom: spacing.xxxl },

  heroRow: { flexDirection: "row", alignItems: "center", marginTop: spacing.sm },
  heroIconWrap: { width: 100, height: 100, alignItems: "center", justifyContent: "center" },
  heroGlow: { position: "absolute" },
  heroIcon: { width: 72, height: 72, borderRadius: 36 },
  activeDot: {
    position: "absolute",
    bottom: 2,
    right: 2,
    width: 16,
    height: 16,
    borderRadius: 8,
    borderWidth: 2,
    borderColor: colors.cream,
  },
  heroTextCol: { flex: 1, marginLeft: spacing.md },
  title: { fontSize: 22, fontWeight: "800", color: colors.ink[900] },
  themeLine: { fontSize: 13, fontWeight: "700", marginTop: 2 },

  bodyText: { fontSize: 14, color: colors.ink[700], lineHeight: 20, marginTop: spacing.md },

  sectionTitleRow: { flexDirection: "row", alignItems: "center", gap: 6, marginTop: spacing.xl, marginBottom: spacing.sm },
  sectionTitle: { fontSize: 15, fontWeight: "800", color: colors.ink[900] },

  card: { marginBottom: spacing.lg },
  cardTitle: { fontSize: 14.5, fontWeight: "700", color: colors.ink[900] },

  checklistGrid: { flexDirection: "row", flexWrap: "wrap" },
  checklistItem: { width: "50%", alignItems: "center", paddingHorizontal: spacing.xs, paddingVertical: spacing.sm },
  checklistIconCircle: {
    width: 44,
    height: 44,
    borderRadius: 22,
    backgroundColor: colors.emerald[100],
    alignItems: "center",
    justifyContent: "center",
    marginBottom: spacing.xs,
  },
  checklistText: { fontSize: 12, color: colors.ink[700], textAlign: "center", lineHeight: 16 },

  sevaCard: { backgroundColor: colors.saffron[100], borderColor: colors.saffron[100] },
  sevaHeaderRow: { flexDirection: "row", alignItems: "center", gap: 6 },
  sevaLabel: { fontSize: 11, fontWeight: "800", color: colors.saffron[700], textTransform: "uppercase", letterSpacing: 0.3 },
  sevaTitle: { fontSize: 17, fontWeight: "800", color: colors.ink[900], marginTop: 4 },

  causeItem: { width: 76, alignItems: "center" },
  causeIconCircle: {
    width: 52,
    height: 52,
    borderRadius: 26,
    backgroundColor: "rgba(255,255,255,0.6)",
    alignItems: "center",
    justifyContent: "center",
  },
  causeLabel: { fontSize: 11, fontWeight: "700", color: colors.ink[900], textAlign: "center", marginTop: 6, lineHeight: 14 },
  causeCount: { fontSize: 10.5, color: colors.ink[500], marginTop: 2 },

  trustRow: { flexDirection: "row", alignItems: "center", gap: 6, justifyContent: "center", marginTop: spacing.sm },
  trustText: { fontSize: 11, color: colors.ink[500], fontWeight: "600" },

  collapsibleHeader: { flexDirection: "row", alignItems: "center", gap: spacing.sm },
  collapsibleIconCircle: {
    width: 36,
    height: 36,
    borderRadius: 18,
    backgroundColor: colors.purple[100],
    alignItems: "center",
    justifyContent: "center",
  },
  omText: { fontSize: 16, fontWeight: "800", color: colors.purple[600] },
  collapsedTeaser: { fontSize: 12.5, color: colors.ink[500], marginTop: 2 },
  longRemedy: { fontSize: 13.5, color: colors.ink[700], lineHeight: 20, marginTop: spacing.md },

  mantraRow: { marginTop: spacing.md },
  mantraSanskrit: { fontSize: 20, fontWeight: "700", color: colors.ink[900] },
  mantraTransliteration: { fontSize: 13, color: colors.ink[500], marginTop: 4, fontStyle: "italic" },

  closingBanner: {
    flexDirection: "row",
    alignItems: "center",
    gap: spacing.sm,
    backgroundColor: colors.purple[100],
    borderRadius: radius.md,
    padding: spacing.md,
    marginTop: spacing.sm,
  },
  closingBannerText: { flex: 1, fontSize: 12.5, color: colors.purple[700], fontWeight: "600", lineHeight: 17 },
});
