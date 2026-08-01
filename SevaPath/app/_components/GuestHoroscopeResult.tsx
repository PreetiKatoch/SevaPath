import React, { useEffect, useState } from "react";
import { Alert, Image, ScrollView, Share, StyleSheet, Text, TouchableOpacity, View } from "react-native";
import { Ionicons } from "@expo/vector-icons";
import { useRouter } from "expo-router";
import { useTranslation } from "react-i18next";

import ApiService from "@/services/api.service";
import { GRAHAS } from "@/app/staticdata/aboutgrahas";
import PremiumCard from "@/components/ui/PremiumCard";
import VerifiedBadge from "@/components/ui/VerifiedBadge";
import { colors, radius, spacing } from "@/constants/sevapath-theme";

type GuestDashaResult = {
  name: string;
  mahadasha: { planet: string; start_date: string; end_date: string };
  antardasha: { planet: string; start_date: string; end_date: string };
  mahadasha_description: string;
  antardasha_description: string;
  recommended_cause: string | null;
  calculated_at: string;
};

type RecommendedNGO = {
  id: string;
  name: string;
  description: string;
  cause: string;
  rating: number;
  verified: boolean;
};

// Classical astrological glyphs -- avoids depending on an illustrated icon per planet.
const PLANET_SYMBOLS: Record<string, string> = {
  Sun: "☉",
  Moon: "☽",
  Mars: "♂",
  Mercury: "☿",
  Jupiter: "♃",
  Venus: "♀",
  Saturn: "♄",
  Rahu: "☊",
  Ketu: "☋",
};

const CAUSE_TAG_GROUPS: { keyword: string; tags: [string, string] }[] = [
  { keyword: "educat", tags: ["Education", "Children"] },
  { keyword: "school", tags: ["Education", "Children"] },
  { keyword: "vidya", tags: ["Education", "Children"] },
  { keyword: "food", tags: ["Nutrition", "Relief"] },
  { keyword: "hunger", tags: ["Nutrition", "Relief"] },
  { keyword: "health", tags: ["Health", "Care"] },
  { keyword: "medic", tags: ["Health", "Care"] },
  { keyword: "animal", tags: ["Animals", "Kindness"] },
  { keyword: "environ", tags: ["Nature", "Sustainability"] },
  { keyword: "tree", tags: ["Nature", "Sustainability"] },
  { keyword: "women", tags: ["Women", "Empowerment"] },
  { keyword: "blood", tags: ["Health", "Life-Saving"] },
  { keyword: "veteran", tags: ["Service", "Honor"] },
];
const DEFAULT_TAGS: { tags: [string, string] } = { tags: ["Seva", "Impact"] };

function getCauseTagGroup(cause: string) {
  const p = cause.toLowerCase();
  return CAUSE_TAG_GROUPS.find(({ keyword }) => p.includes(keyword)) ?? { ...DEFAULT_TAGS, keyword: "" };
}

function getCauseImageSource(cause: string) {
  const p = (cause ?? "").toLowerCase().replace(/_/g, " ");
  if (p.includes("educat") || p.includes("school") || p.includes("vidya") || p.includes("child"))
    return require("@/assets/images/causes/cause-education.png");
  if (p.includes("food") || p.includes("hunger") || p.includes("anna") || p.includes("nutrition"))
    return require("@/assets/images/causes/cause-food.png");
  if (p.includes("elder") || p.includes("senior") || p.includes("health") || p.includes("medic") || p.includes("hospital"))
    return require("@/assets/images/causes/cause-health.png");
  if (p.includes("animal") || p.includes("cow") || p.includes("gau") || p.includes("pashu") || p.includes("wildlife"))
    return require("@/assets/images/causes/cause-animals.png");
  if (p.includes("environ") || p.includes("tree") || p.includes("forest") || p.includes("climate"))
    return require("@/assets/images/causes/cause-environment.png");
  if (p.includes("women") || p.includes("mahila") || p.includes("girl") || p.includes("maternal"))
    return require("@/assets/images/causes/cause-women-care.png");
  if (p.includes("blood") || p.includes("rakta"))
    return require("@/assets/images/causes/cause-blood.png");
  if (p.includes("veteran") || p.includes("soldier") || p.includes("military") || p.includes("army"))
    return require("@/assets/images/causes/cause-veterans.png");
  return require("@/assets/images/causes/cause-general.png");
}

function trimNGOName(name: string) {
  return name
    .replace(/\s+(Foundation|Trust|Society|Organisati?on)$/i, "")
    .replace(/\s*\([^)]*\)\s*$/, "")
    .trim();
}

function formatMonthYear(dateStr: string) {
  const d = new Date(dateStr);
  if (isNaN(d.getTime())) return dateStr;
  return d.toLocaleDateString("en-US", { month: "short", year: "numeric" });
}

type Props = {
  result: GuestDashaResult;
  onStartOver: () => void;
};

/**
 * Result view of the guest "Discover Your Personalized Seva" flow. No "Your
 * Impact So Far" / per-NGO "lives impacted" stats here on purpose -- a
 * first-time guest has no real donation history, and there's no backend field
 * for NGO impact counts, so this screen never shows an invented number.
 */
export default function GuestHoroscopeResult({ result, onStartOver }: Props) {
  const router = useRouter();
  const { t } = useTranslation("home");

  const [recommendedNGOs, setRecommendedNGOs] = useState<RecommendedNGO[]>([]);
  const [favorites, setFavorites] = useState<Set<string>>(new Set());

  useEffect(() => {
    ApiService.searchNGOsByPlanet(result.mahadasha.planet)
      .then((response: any) => {
        const list: any[] = response.results ?? response ?? [];
        setRecommendedNGOs(
          list.slice(0, 6).map((ngo: any) => ({
            id: ngo.id,
            name: ngo.name,
            description: ngo.description ?? "",
            cause: (ngo.causes && ngo.causes[0]) || "",
            rating: ngo.rating_overall ?? ngo.rating?.overall ?? 0,
            verified: !!ngo.verified_at,
          })),
        );
      })
      .catch((err) => console.error("Recommended NGOs:", err));
  }, [result.mahadasha.planet]);

  const mahaGraha = GRAHAS.find((g) => g.englishName === result.mahadasha.planet);
  const cause = result.recommended_cause;
  const tagGroup = cause ? getCauseTagGroup(cause) : null;

  const goToNGOs = () => router.push(`/ngos?planet=${result.mahadasha.planet}`);

  const toggleFavorite = (id: string) => {
    setFavorites((prev) => {
      const next = new Set(prev);
      next.has(id) ? next.delete(id) : next.add(id);
      return next;
    });
  };

  const handleShare = () => {
    Share.share({
      message: `My current Mahadasha is ${result.mahadasha.planet} (Antardasha: ${result.antardasha.planet}), calculated on SevaPath. Discover your own Seva path!`,
    }).catch(() => {});
  };

  const showInfo = () =>
    Alert.alert(
      "Your Current Planetary Influence",
      "Mahadasha is the major planetary period currently active in your chart, and Antardasha is the sub-period within it -- both from Vimshottari Dasha, the classical Vedic timing system.",
    );

  return (
    <View style={styles.container}>
      <View style={styles.header}>
        <TouchableOpacity onPress={onStartOver} hitSlop={8} style={{ padding: 4 }}>
          <Ionicons name="chevron-back" size={24} color={colors.ink[900]} />
        </TouchableOpacity>
        <View style={styles.wordmarkRow}>
          <Ionicons name="flower-outline" size={18} color={colors.saffron[600]} />
          <Text style={styles.headerWordmark}>SevaPath</Text>
        </View>
        <TouchableOpacity onPress={handleShare} hitSlop={8} style={{ padding: 4 }}>
          <Ionicons name="share-outline" size={22} color={colors.ink[900]} />
        </TouchableOpacity>
      </View>

      <ScrollView contentContainerStyle={styles.content} showsVerticalScrollIndicator={false}>
        <View style={styles.greetingRow}>
          <View style={{ flex: 1 }}>
            <Text style={styles.greetingTitle}>Namaste, {result.name} 🙏</Text>
            <Text style={styles.greetingSubtitle}>Here's your personalized Seva guidance</Text>
          </View>
          {mahaGraha && (
            <View style={styles.greetingPlanetWrap}>
              <Image source={mahaGraha.icon} style={styles.greetingPlanet} resizeMode="contain" />
            </View>
          )}
        </View>

        <PremiumCard style={styles.periodCard}>
          <View style={styles.periodHeaderRow}>
            <Text style={styles.periodTitle}>Your Current Planetary Influence</Text>
            <TouchableOpacity onPress={showInfo} hitSlop={8}>
              <Ionicons name="information-circle-outline" size={16} color={colors.ink[500]} />
            </TouchableOpacity>
          </View>

          <View style={styles.periodRow}>
            <View style={styles.periodCol}>
              <Text style={[styles.periodLabel, styles.periodLabelMaha]}>Mahadasha</Text>
              <View style={styles.periodPlanetRow}>
                <View style={[styles.symbolCircle, styles.symbolCircleMaha]}>
                  <Text style={styles.symbolText}>{PLANET_SYMBOLS[result.mahadasha.planet] ?? "✦"}</Text>
                </View>
                <View style={{ flex: 1 }}>
                  <Text style={styles.periodPlanetName} numberOfLines={1}>
                    {result.mahadasha.planet}
                  </Text>
                  <Text style={styles.periodDates} numberOfLines={1}>
                    {formatMonthYear(result.mahadasha.start_date)} - {formatMonthYear(result.mahadasha.end_date)}
                  </Text>
                </View>
              </View>
            </View>

            <View style={styles.periodDivider} />

            <View style={styles.periodCol}>
              <Text style={[styles.periodLabel, styles.periodLabelAntar]}>Antardasha</Text>
              <View style={styles.periodPlanetRow}>
                <View style={[styles.symbolCircle, styles.symbolCircleAntar]}>
                  <Text style={styles.symbolText}>{PLANET_SYMBOLS[result.antardasha.planet] ?? "✦"}</Text>
                </View>
                <View style={{ flex: 1 }}>
                  <Text style={styles.periodPlanetName} numberOfLines={1}>
                    {result.antardasha.planet}
                  </Text>
                  <Text style={styles.periodDates} numberOfLines={1}>
                    {formatMonthYear(result.antardasha.start_date)} - {formatMonthYear(result.antardasha.end_date)}
                  </Text>
                </View>
              </View>
            </View>
          </View>

          {tagGroup && (
            <View style={styles.summaryBox}>
              <Ionicons name="sparkles" size={16} color={colors.purple[600]} style={{ marginTop: 2 }} />
              <Text style={styles.summaryText}>
                You are currently in <Text style={styles.summaryBold}>{result.mahadasha.planet} (Mahadasha)</Text> and{" "}
                <Text style={styles.summaryBold}>{result.antardasha.planet} (Antardasha)</Text> phase. This period favors
                kindness in areas of{" "}
                <Text style={styles.summaryBold}>
                  {tagGroup.tags[0].toLowerCase()}, {tagGroup.tags[1].toLowerCase()}
                </Text>{" "}
                and creating lasting impact.
              </Text>
            </View>
          )}
        </PremiumCard>

        {recommendedNGOs.length > 0 && (
          <View style={{ marginTop: spacing.lg }}>
            <View style={styles.ngoHeaderRow}>
              <View style={{ flex: 1 }}>
                <Text style={styles.ngoHeaderTitle}>Choose Your Own NGOs</Text>
                <Text style={styles.ngoHeaderSubtitle}>Select an NGO you trust. Your donation will be sent directly to them.</Text>
              </View>
              <TouchableOpacity onPress={goToNGOs} hitSlop={6}>
                <Text style={styles.viewAllLink}>View all →</Text>
              </TouchableOpacity>
            </View>

            <ScrollView horizontal showsHorizontalScrollIndicator={false} contentContainerStyle={{ gap: spacing.md }}>
              {recommendedNGOs.map((ngo) => (
                <TouchableOpacity
                  key={ngo.id}
                  style={styles.ngoCard}
                  activeOpacity={0.85}
                  onPress={() => router.push(`/ngos/${ngo.id}`)}
                >
                  <View>
                    <Image source={getCauseImageSource(ngo.cause)} style={styles.ngoImage} resizeMode="cover" />
                    <TouchableOpacity style={styles.ngoFavoriteBtn} onPress={() => toggleFavorite(ngo.id)} hitSlop={6}>
                      <Ionicons
                        name={favorites.has(ngo.id) ? "heart" : "heart-outline"}
                        size={14}
                        color={favorites.has(ngo.id) ? colors.danger : colors.ink[500]}
                      />
                    </TouchableOpacity>
                  </View>
                  <Text style={styles.ngoName} numberOfLines={1}>
                    {trimNGOName(ngo.name)}
                  </Text>
                  <Text style={styles.ngoDesc} numberOfLines={2}>
                    {ngo.description}
                  </Text>
                  <View style={styles.ngoMetaRow}>
                    {ngo.verified && <VerifiedBadge />}
                    {ngo.rating > 0 && (
                      <View style={styles.ngoRatingRow}>
                        <Ionicons name="star" size={12} color={colors.star} />
                        <Text style={styles.ngoRatingText}>{ngo.rating.toFixed(1)}</Text>
                      </View>
                    )}
                  </View>
                </TouchableOpacity>
              ))}
            </ScrollView>
          </View>
        )}

        <View style={styles.trustFooter}>
          <Ionicons name="shield-checkmark" size={16} color={colors.success} />
          <Text style={styles.trustFooterText}>100% secure payments · 100% transparency in impact</Text>
          <Ionicons name="chevron-forward" size={14} color={colors.ink[500]} />
        </View>

        <TouchableOpacity style={styles.startOverLink} onPress={onStartOver}>
          <Text style={styles.startOverText}>{t("guestHoroscope.startOver")}</Text>
        </TouchableOpacity>
        <Text style={styles.noAccountNote}>{t("guestHoroscope.noAccountNote")}</Text>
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
  wordmarkRow: { flexDirection: "row", alignItems: "center", gap: 6 },
  headerWordmark: { fontSize: 17, fontWeight: "800", color: colors.saffron[600] },

  content: { padding: spacing.lg, paddingBottom: spacing.xxxl },

  greetingRow: { flexDirection: "row", alignItems: "center", marginBottom: spacing.lg },
  greetingTitle: { fontSize: 19, fontWeight: "800", color: colors.ink[900] },
  greetingSubtitle: { fontSize: 12.5, color: colors.ink[500], marginTop: 4, lineHeight: 17, maxWidth: "90%" },
  greetingPlanetWrap: {
    width: 60,
    height: 60,
    borderRadius: radius.md,
    backgroundColor: colors.indigo[900],
    alignItems: "center",
    justifyContent: "center",
    marginLeft: spacing.sm,
  },
  greetingPlanet: { width: 40, height: 40 },

  periodCard: { marginBottom: spacing.lg },
  periodHeaderRow: { flexDirection: "row", alignItems: "center", justifyContent: "space-between", marginBottom: spacing.md },
  periodTitle: { fontSize: 14, fontWeight: "800", color: colors.ink[900], flexShrink: 1 },
  periodRow: { flexDirection: "row", alignItems: "center" },
  periodCol: { flex: 1 },
  periodLabel: { fontSize: 11, fontWeight: "700", marginBottom: 6, textTransform: "uppercase" },
  periodLabelMaha: { color: colors.purple[600] },
  periodLabelAntar: { color: "#C0247E" },
  periodPlanetRow: { flexDirection: "row", alignItems: "center", gap: spacing.sm },
  symbolCircle: { width: 32, height: 32, borderRadius: 16, alignItems: "center", justifyContent: "center" },
  symbolCircleMaha: { backgroundColor: colors.purple[600] },
  symbolCircleAntar: { backgroundColor: "#C0247E" },
  symbolText: { fontSize: 16, color: colors.white, fontWeight: "700" },
  periodPlanetName: { fontSize: 15, fontWeight: "800", color: colors.ink[900] },
  periodDates: { fontSize: 11, color: colors.ink[500], marginTop: 1 },
  periodDivider: { width: 1, alignSelf: "stretch", backgroundColor: colors.border, marginHorizontal: spacing.md },

  summaryBox: {
    flexDirection: "row",
    gap: spacing.sm,
    backgroundColor: colors.purple[100],
    borderRadius: radius.md,
    padding: spacing.md,
    marginTop: spacing.md,
  },
  summaryText: { flex: 1, fontSize: 12.5, color: colors.ink[700], lineHeight: 18 },
  summaryBold: { fontWeight: "800", color: colors.purple[700] },

  ngoHeaderRow: { flexDirection: "row", alignItems: "flex-start", justifyContent: "space-between", marginBottom: spacing.sm, gap: spacing.sm },
  ngoHeaderTitle: { fontSize: 14, fontWeight: "800", color: colors.ink[900] },
  ngoHeaderSubtitle: { fontSize: 11.5, color: colors.ink[500], marginTop: 2 },
  viewAllLink: { fontSize: 12.5, fontWeight: "700", color: colors.purple[600] },
  ngoCard: { width: 150, backgroundColor: colors.surface, borderRadius: radius.md, borderWidth: 1, borderColor: colors.border, padding: spacing.sm, overflow: "hidden" },
  ngoImage: { width: "100%", height: 84, borderRadius: radius.sm, marginBottom: spacing.sm },
  ngoFavoriteBtn: {
    position: "absolute",
    top: 6,
    right: 6,
    width: 24,
    height: 24,
    borderRadius: 12,
    backgroundColor: colors.surface,
    alignItems: "center",
    justifyContent: "center",
  },
  ngoName: { fontSize: 13, fontWeight: "700", color: colors.ink[900] },
  ngoDesc: { fontSize: 11, color: colors.ink[500], marginTop: 2, lineHeight: 14 },
  ngoMetaRow: { flexDirection: "row", alignItems: "center", justifyContent: "space-between", marginTop: spacing.sm },
  ngoRatingRow: { flexDirection: "row", alignItems: "center", gap: 3 },
  ngoRatingText: { fontSize: 11, fontWeight: "700", color: colors.ink[700] },

  trustFooter: {
    flexDirection: "row",
    alignItems: "center",
    gap: spacing.sm,
    backgroundColor: colors.emerald[100],
    borderRadius: radius.md,
    padding: spacing.md,
    marginTop: spacing.lg,
  },
  trustFooterText: { flex: 1, fontSize: 12, fontWeight: "600", color: colors.ink[700] },

  startOverLink: { marginTop: spacing.xl, alignItems: "center" },
  startOverText: { fontSize: 14, fontWeight: "600", color: colors.ink[500] },
  noAccountNote: { fontSize: 12, color: colors.ink[300], textAlign: "center", marginTop: spacing.sm },
});
