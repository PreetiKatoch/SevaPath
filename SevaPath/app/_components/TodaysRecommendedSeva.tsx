import React, { useEffect, useState } from "react";
import { Alert, StyleSheet, Text, View } from "react-native";
import { useRouter } from "expo-router";
import { useTranslation } from "react-i18next";

import ApiService from "@/services/api.service";
import PremiumCard from "@/components/ui/PremiumCard";
import SectionHeader from "@/components/ui/SectionHeader";
import GradientButton from "@/components/ui/GradientButton";
import VerifiedBadge from "@/components/ui/VerifiedBadge";
import { colors, radius, spacing } from "@/constants/sevapath-theme";
import { useHomeScale } from "@/utils/useHomeScale";

// Traditional weekday daan (charitable-item donation) per ruling planet -- index 0 =
// Sunday, matching Date#getDay(). Saturday is cow-related, so its NGO match is
// attempted via a text search for gaushalas (cow shelters) before falling back to
// the normal planet-cause search.
const WEEKDAY_DAAN: {
  day: string;
  planetEnglish: string;
  daanName: string;
  emoji: string;
  tint: string;
  isCowRelated?: boolean;
  remedyNote: string;
}[] = [
  { day: "Sunday", planetEnglish: "Sun", daanName: "Copper & Wheat Daan", emoji: "🌾", tint: colors.saffron[100], remedyNote: "Donating wheat, jaggery, or copper items on Sunday is a traditional remedy for Surya." },
  { day: "Monday", planetEnglish: "Moon", daanName: "Rice & Milk Daan", emoji: "🍚", tint: colors.blue[100], remedyNote: "Donating rice, milk, or white cloth on Monday is a traditional remedy for Chandra." },
  { day: "Tuesday", planetEnglish: "Mars", daanName: "Red Lentil Daan", emoji: "🫘", tint: colors.rose[100], remedyNote: "Donating red lentils or red cloth on Tuesday is a traditional remedy for Mangal." },
  { day: "Wednesday", planetEnglish: "Mercury", daanName: "Green Daan", emoji: "🥦", tint: colors.emerald[100], remedyNote: "Donating green moong dal or green items on Wednesday is a traditional remedy for Budh." },
  { day: "Thursday", planetEnglish: "Jupiter", daanName: "Yellow Daan", emoji: "🍌", tint: colors.saffron[100], remedyNote: "Donating turmeric, chana dal, or yellow items on Thursday is a traditional remedy for Guru." },
  { day: "Friday", planetEnglish: "Venus", daanName: "White Daan", emoji: "🍚", tint: colors.purple[100], remedyNote: "Donating white rice, sugar, or curd on Friday is a traditional remedy for Shukra." },
  { day: "Saturday", planetEnglish: "Saturn", daanName: "Grass & Black Daan", emoji: "🐄", tint: colors.emerald[100], isCowRelated: true, remedyNote: "Feeding cows or donating black sesame on Saturday is a traditional remedy for Shani." },
];

function trimNGOName(name: string) {
  return name
    .replace(/\s+(Foundation|Trust|Society|Organisati?on)$/i, "")
    .replace(/\s*\([^)]*\)\s*$/, "")
    .trim();
}

type FeaturedNGO = { id: string; name: string };

/**
 * Home's 3rd section — a day-of-week-based Seva suggestion framed around the
 * traditional daan (charitable item) for today's ruling planet, e.g. Wednesday
 * -> Green Daan. Shown to guests and signed-in donors alike since it doesn't
 * depend on anyone's personal Mahadasha. Kept deliberately compact so Home
 * fits without scrolling.
 */
export default function TodaysRecommendedSeva() {
  const router = useRouter();
  const { t } = useTranslation("home");
  const scale = useHomeScale();

  const todaysDaan = WEEKDAY_DAAN[new Date().getDay()];
  const [ngo, setNgo] = useState<FeaturedNGO | null>(null);

  useEffect(() => {
    let cancelled = false;

    const fetchNgo = async () => {
      try {
        if (todaysDaan.isCowRelated) {
          const gaushalaRes: any = await ApiService.searchNGOs("gaushala");
          const gaushalaList: any[] = gaushalaRes.results ?? gaushalaRes ?? [];
          if (gaushalaList.length > 0) {
            if (!cancelled) setNgo({ id: gaushalaList[0].id, name: gaushalaList[0].name });
            return;
          }
        }

        const res: any = await ApiService.searchNGOsByPlanet(todaysDaan.planetEnglish);
        const list: any[] = res.results ?? res ?? [];
        if (list.length > 0 && !cancelled) {
          setNgo({ id: list[0].id, name: list[0].name });
        }
      } catch (err) {
        console.error("Today's Recommended Seva:", err);
      }
    };

    fetchNgo();
    return () => {
      cancelled = true;
    };
  }, [todaysDaan.day, todaysDaan.planetEnglish, todaysDaan.isCowRelated]);

  if (!ngo) return null;

  return (
    <View>
      <PremiumCard style={{ padding: spacing.sm * scale }}>
        <SectionHeader
          title={t("todaysSeva.title")}
          actionLabel={t("todaysSeva.whyThisSeva")}
          onPressAction={() => Alert.alert(todaysDaan.daanName, todaysDaan.remedyNote)}
        />

        <View style={styles.row}>
          <View
            style={[
              styles.iconCircle,
              { width: 56 * scale, height: 56 * scale, backgroundColor: todaysDaan.tint },
            ]}
          >
            <Text style={[styles.emoji, { fontSize: 26 * scale }]}>{todaysDaan.emoji}</Text>
          </View>
          <View style={styles.textCol}>
            <Text style={[styles.causeTitle, { fontSize: 14 * scale }]} numberOfLines={1}>
              {todaysDaan.daanName}
            </Text>
            <Text style={[styles.recommendedBy, { fontSize: 10.5 * scale }]} numberOfLines={1}>
              {todaysDaan.day} ({todaysDaan.planetEnglish})
            </Text>
            <View style={[styles.supportsRow, { marginTop: 3 * scale }]}>
              <Text style={[styles.supportsText, { fontSize: 11.5 * scale }]} numberOfLines={1}>
                {t("todaysSeva.supports")} {trimNGOName(ngo.name)}
              </Text>
              <VerifiedBadge />
            </View>
          </View>
        </View>

        <GradientButton
          label={t("todaysSeva.donateNow")}
          onPress={() =>
            router.push({
              pathname: "/donate",
              params: { ngoId: ngo.id, graha: todaysDaan.planetEnglish },
            })
          }
          style={{ marginTop: spacing.sm * scale, alignSelf: "flex-start" }}
        />
      </PremiumCard>
    </View>
  );
}

const styles = StyleSheet.create({
  row: { flexDirection: "row", alignItems: "center" },
  iconCircle: { borderRadius: radius.md, alignItems: "center", justifyContent: "center" },
  emoji: {},
  textCol: { flex: 1, marginLeft: spacing.sm + 2 },
  causeTitle: { fontWeight: "800", color: colors.ink[900] },
  recommendedBy: { color: colors.ink[500], marginTop: 1 },
  supportsRow: { flexDirection: "row", alignItems: "center", gap: 6 },
  supportsText: { color: colors.ink[700], fontWeight: "600", flexShrink: 1 },
});
