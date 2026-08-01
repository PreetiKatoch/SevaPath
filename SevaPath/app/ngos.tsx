import { Ionicons } from "@expo/vector-icons";
import { useLocalSearchParams, useRouter } from "expo-router";
import React, { useEffect, useState } from "react";
import {
  ActivityIndicator,
  Image,
  RefreshControl,
  ScrollView,
  StyleSheet,
  Text,
  TouchableOpacity,
  View,
} from "react-native";
import { useTranslation } from "react-i18next";

import ApiService from "@/services/api.service";

const trimNGOName = (name: string) =>
  name
    .replace(/\s+(Foundation|Trust|Society|Organisati?on)$/i, "")
    .replace(/\s*\([^)]*\)\s*$/, "")
    .trim();

const formatCause = (cause: string) =>
  cause.replace(/_/g, " ").replace(/women empowerment/i, "Women Welfare");
import RatingStars from "@/components/ui/RatingStars";
import VerifiedBadge from "@/components/ui/VerifiedBadge";
import PremiumCard from "@/components/ui/PremiumCard";
import GradientButton from "@/components/ui/GradientButton";
import { colors, radius, spacing, type } from "@/constants/sevapath-theme";

const CARD_COLORS = [colors.cream, colors.purple[100], colors.saffron[100]];

function getCauseImageSource(cause: string) {
  const p = cause.toLowerCase().replace(/_/g, " ");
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
  if (p.includes("veteran") || p.includes("soldier") || p.includes("military") || p.includes("army") || p.includes("defence") || p.includes("defense"))
    return require("@/assets/images/causes/cause-veterans.png");
  return require("@/assets/images/causes/cause-general.png");
}

type NGO = {
  id: string;
  name: string;
  cause: string;
  location: string;
  blurb: string;
  rating: number;
};

export default function NGOsScreen() {
  const router = useRouter();
  const { t } = useTranslation("ngos");
  const params = useLocalSearchParams<{ cause?: string | string[]; planet?: string | string[] }>();

  const selectedCause: string | null =
    Array.isArray(params.cause) && params.cause.length > 0
      ? params.cause[0]
      : (params.cause as string) || null;

  const selectedPlanet: string | null =
    Array.isArray(params.planet) && params.planet.length > 0
      ? params.planet[0]
      : (params.planet as string) || null;

  const [ngos, setNgos] = useState<NGO[]>([]);
  const [loading, setLoading] = useState(true);
  const [refreshing, setRefreshing] = useState(false);
  // Local-only, non-persisted for now -- see the redesign plan's "favorites" decision.
  const [favorites, setFavorites] = useState<Set<string>>(new Set());

  useEffect(() => {
    loadNGOs();
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [selectedCause, selectedPlanet]);

  const loadNGOs = async () => {
    try {
      setLoading(true);

      const response: any = selectedPlanet
        ? await ApiService.searchNGOsByPlanet(selectedPlanet)
        : await ApiService.getNGOs({ limit: 50, cause: selectedCause || undefined });

      const list = response.results || response || [];
      const mapped: NGO[] = list.map((ngo: any) => ({
        id: ngo.id,
        name: ngo.name,
        cause: (ngo.causes && ngo.causes[0]) || t("generalCause"),
        location: `${ngo.city}, ${ngo.state}`,
        blurb: ngo.description ? ngo.description.substring(0, 100) + "..." : t("fallbackBlurb"),
        rating: ngo.rating?.overall ?? 0,
      }));
      setNgos(mapped);
    } catch (error: any) {
      console.error("Failed to load NGOs:", error);
    } finally {
      setLoading(false);
    }
  };

  const onRefresh = async () => {
    setRefreshing(true);
    await loadNGOs();
    setRefreshing(false);
  };

  const toggleFavorite = (id: string) => {
    setFavorites((prev) => {
      const next = new Set(prev);
      next.has(id) ? next.delete(id) : next.add(id);
      return next;
    });
  };

  const headerTitle = selectedPlanet
    ? t("titleForPlanet", { planet: selectedPlanet })
    : t("titleDefault");

  return (
    <View style={styles.container}>
      <View style={styles.header}>
        <Text style={styles.headerTitle}>{headerTitle}</Text>
      </View>

      <ScrollView
        contentContainerStyle={styles.listContent}
        refreshControl={<RefreshControl refreshing={refreshing} onRefresh={onRefresh} />}
      >
        {loading && ngos.length === 0 ? (
          <View style={styles.centerState}>
            <ActivityIndicator size="large" color={colors.saffron[600]} />
          </View>
        ) : ngos.length === 0 ? (
          <View style={styles.centerState}>
            <Ionicons name="search-outline" size={40} color={colors.ink[300]} />
            <Text style={styles.emptyText}>{t("empty")}</Text>
          </View>
        ) : (
          ngos.map((ngo, index) => (
            <PremiumCard key={ngo.id} style={[styles.card, { backgroundColor: CARD_COLORS[index % 3] }]}>
              <View style={styles.cardRow}>
                <Image
                  source={getCauseImageSource(ngo.cause)}
                  style={styles.cardImage}
                  resizeMode="cover"
                />
                <View style={styles.cardText}>
                  <View style={styles.nameRow}>
                    <Text style={styles.ngoName} numberOfLines={1}>
                      {trimNGOName(ngo.name)}
                    </Text>
                    <TouchableOpacity onPress={() => toggleFavorite(ngo.id)} hitSlop={8}>
                      <Ionicons
                        name={favorites.has(ngo.id) ? "heart" : "heart-outline"}
                        size={18}
                        color={favorites.has(ngo.id) ? colors.danger : colors.ink[300]}
                      />
                    </TouchableOpacity>
                  </View>
                  <Text style={styles.ngoBlurb} numberOfLines={2}>
                    {ngo.blurb}
                  </Text>
                  <View style={styles.metaRow}>
                    <View style={styles.causePill}>
                      <Text style={styles.causePillText}>{formatCause(ngo.cause)}</Text>
                    </View>
                    <VerifiedBadge />
                    {ngo.rating > 0 && <RatingStars value={ngo.rating} size={12} />}
                  </View>
                </View>
              </View>

              <View style={styles.actionRow}>
                <TouchableOpacity onPress={() => router.push(`/ngos/${ngo.id}`)}>
                  <Text style={styles.textLink}>{t("readMore")}</Text>
                </TouchableOpacity>
                <GradientButton
                  label={t("donate")}
                  onPress={() => router.push({ pathname: "/donate", params: { ngoId: ngo.id, cause: ngo.cause } })}
                  style={{ paddingHorizontal: spacing.lg }}
                />
              </View>
            </PremiumCard>
          ))
        )}

        <PremiumCard style={styles.suggestCard}>
          <View style={{ flex: 1 }}>
            <Text style={styles.suggestTitle}>{t("suggestTitle")}</Text>
            <Text style={styles.suggestBody}>{t("suggestBody")}</Text>
            <TouchableOpacity onPress={() => router.push("/ngos")}>
              <Text style={styles.textLink}>{t("browseAll")}</Text>
            </TouchableOpacity>
          </View>
          <Ionicons name="heart-circle-outline" size={40} color={colors.saffron[600]} />
        </PremiumCard>
      </ScrollView>
    </View>
  );
}

const styles = StyleSheet.create({
  container: { flex: 1, backgroundColor: colors.cream },

  header: { paddingTop: 20, paddingHorizontal: spacing.lg, paddingBottom: spacing.md },
  headerTitle: { fontSize: 20, fontWeight: "800", color: colors.ink[900] },

  listContent: { padding: spacing.lg },

  card: { marginBottom: spacing.lg },
  cardImage: { width: 56, height: 56, borderRadius: radius.md },
  cardRow: { flexDirection: "row", alignItems: "flex-start" },
  cardText: { flex: 1, marginLeft: spacing.md },
  nameRow: { flexDirection: "row", justifyContent: "space-between", alignItems: "center" },
  ngoName: { fontWeight: "700", color: colors.ink[900], fontSize: 16, flex: 1, marginRight: spacing.sm },
  ngoBlurb: { fontSize: 13, color: colors.ink[500], marginTop: 4, lineHeight: 18 },
  metaRow: { flexDirection: "row", alignItems: "center", gap: spacing.sm, marginTop: spacing.sm, flexWrap: "wrap" },
  causePill: { backgroundColor: colors.purple[100], borderRadius: radius.sm, paddingHorizontal: spacing.sm, paddingVertical: 3 },
  causePillText: { fontSize: 11, fontWeight: "700", color: colors.purple[700] },

  actionRow: {
    flexDirection: "row",
    justifyContent: "space-between",
    alignItems: "center",
    marginTop: spacing.md,
    paddingTop: spacing.md,
    borderTopWidth: 1,
    borderTopColor: colors.border,
  },
  textLink: { color: colors.purple[600], fontWeight: "700", fontSize: 13 },

  centerState: { alignItems: "center", justifyContent: "center", paddingVertical: 60 },
  emptyText: { marginTop: spacing.sm, fontSize: 14, color: colors.ink[500], fontWeight: "600" },

  suggestCard: { flexDirection: "row", alignItems: "center", gap: spacing.md },
  suggestTitle: { fontSize: 14, fontWeight: "700", color: colors.ink[900] },
  suggestBody: { fontSize: type.caption.fontSize, color: colors.ink[500], marginTop: 2, marginBottom: spacing.xs },
});
