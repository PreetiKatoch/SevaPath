import React, { useCallback, useState } from "react";
import {
  ActivityIndicator,
  FlatList,
  Image,
  ListRenderItemInfo,
  RefreshControl,
  StyleSheet,
  Text,
  TouchableOpacity,
  View,
} from "react-native";
import { useFocusEffect, useRouter } from "expo-router";
import { useTranslation } from "react-i18next";
import { useSafeAreaInsets } from "react-native-safe-area-context";

import ApiService from "@/services/api.service";
import RatingStars from "@/components/ui/RatingStars";
import VerifiedBadge from "@/components/ui/VerifiedBadge";
import { colors, radius, spacing } from "@/constants/sevapath-theme";
import { readNGOCache, writeNGOCache } from "@/utils/ngoCache";

const CARD_COLORS = [colors.cream, colors.purple[100], colors.saffron[100]];

function getCauseImageSource(cause: string) {
  const p = cause.toLowerCase().replace(/_/g, " ");
  if (
    p.includes("educat") ||
    p.includes("school") ||
    p.includes("vidya") ||
    p.includes("child")
  )
    return require("@/assets/images/causes/cause-education.png");
  if (
    p.includes("food") ||
    p.includes("hunger") ||
    p.includes("anna") ||
    p.includes("nutrition")
  )
    return require("@/assets/images/causes/cause-food.png");
  if (
    p.includes("elder") ||
    p.includes("senior") ||
    p.includes("health") ||
    p.includes("medic") ||
    p.includes("hospital")
  )
    return require("@/assets/images/causes/cause-health.png");
  if (
    p.includes("animal") ||
    p.includes("cow") ||
    p.includes("gau") ||
    p.includes("pashu") ||
    p.includes("wildlife")
  )
    return require("@/assets/images/causes/cause-animals.png");
  if (
    p.includes("environ") ||
    p.includes("tree") ||
    p.includes("forest") ||
    p.includes("climate")
  )
    return require("@/assets/images/causes/cause-environment.png");
  if (
    p.includes("women") ||
    p.includes("mahila") ||
    p.includes("girl") ||
    p.includes("maternal")
  )
    return require("@/assets/images/causes/cause-women-care.png");
  if (p.includes("blood") || p.includes("rakta"))
    return require("@/assets/images/causes/cause-blood.png");
  if (
    p.includes("veteran") ||
    p.includes("soldier") ||
    p.includes("military") ||
    p.includes("army") ||
    p.includes("defence") ||
    p.includes("defense")
  )
    return require("@/assets/images/causes/cause-veterans.png");
  return require("@/assets/images/causes/cause-general.png");
}

type NGO = {
  id: string;
  name: string;
  primaryCause: string;
  location: string;
  blurb: string;
  rating: number;
  verified: boolean;
};

export default function OurNGOsScreen() {
  const router = useRouter();
  const { t } = useTranslation("ngos");
  const insets = useSafeAreaInsets();
  const [ngos, setNgos] = useState<NGO[]>([]);
  const [loading, setLoading] = useState(true);
  const [refreshing, setRefreshing] = useState(false);

  const mapList = (list: any[]): NGO[] =>
    list.map((ngo: any) => ({
      id: ngo.id,
      name: ngo.name,
      primaryCause: ngo.causes?.[0] ?? t("generalCause"),
      location:
        ngo.city && ngo.state
          ? `${ngo.city}, ${ngo.state}`
          : (ngo.city ?? ngo.state ?? ""),
      blurb: ngo.description
        ? ngo.description.substring(0, 90) + "…"
        : t("fallbackBlurb"),
      rating: ngo.rating_overall ?? ngo.rating?.overall ?? 0,
      verified: !!ngo.verified_at,
    }));

  const loadNGOs = useCallback(async () => {
    // 1. Show cached data immediately — no spinner if we already have something
    const cached = await readNGOCache();
    if (cached?.length) {
      setNgos(mapList(cached));
      setLoading(false);
    }

    // 2. Always fetch fresh data in the background
    try {
      const response: any = await ApiService.getNGOs({ limit: 100 });
      const list =
        response.results ??
        response.ngos ??
        (Array.isArray(response) ? response : []);
      if (list.length) {
        setNgos(mapList(list));
        writeNGOCache(list); // fire-and-forget
      }
    } catch (err) {
      // Silently ignore if cached data is already showing
      if (!cached?.length) console.error("Failed to load NGOs:", err);
    } finally {
      setLoading(false);
      setRefreshing(false);
    }
  }, []);

  useFocusEffect(
    useCallback(() => {
      loadNGOs();
    }, [loadNGOs]),
  );

  const onRefresh = () => {
    setRefreshing(true);
    loadNGOs();
  };

  const renderNGO = ({ item, index }: ListRenderItemInfo<NGO>) => (
    <TouchableOpacity
      style={[styles.card, { backgroundColor: CARD_COLORS[index % 3] }]}
      activeOpacity={0.85}
      onPress={() => router.push(`/ngos/${item.id}`)}
    >
      <Image
        source={getCauseImageSource(item.primaryCause)}
        style={styles.cardImage}
        resizeMode="cover"
      />

      <View style={styles.info}>
        <View style={styles.nameRow}>
          <Text style={styles.name} numberOfLines={1}>
            {item.name}
          </Text>
          {item.verified && <VerifiedBadge />}
        </View>
        <Text style={styles.cause} numberOfLines={1}>
          {item.primaryCause}
        </Text>
        <Text style={styles.location} numberOfLines={1}>
          {item.location}
        </Text>
        {item.rating > 0 && <RatingStars value={item.rating} size={11} />}
      </View>

      <TouchableOpacity
        style={styles.donateBtn}
        activeOpacity={0.85}
        onPress={() =>
          router.push(
            `/donate?ngo_id=${item.id}&ngo_name=${encodeURIComponent(item.name)}`,
          )
        }
      >
        <Text style={styles.donateBtnText}>
          {t("donateNow", { ns: "common" })}
        </Text>
      </TouchableOpacity>
    </TouchableOpacity>
  );

  return (
    <View style={styles.container}>
      <View style={[styles.header, { paddingTop: insets.top + spacing.md }]}>
        <Text style={styles.title}>{t("titleDefault")}</Text>
        <Text style={styles.subtitle}>{t("suggestBody")}</Text>
      </View>

      {loading ? (
        <View style={styles.center}>
          <ActivityIndicator size="large" color={colors.purple[600]} />
        </View>
      ) : (
        <FlatList
          data={ngos}
          keyExtractor={(item) => item.id}
          renderItem={renderNGO}
          contentContainerStyle={styles.list}
          showsVerticalScrollIndicator={false}
          refreshControl={
            <RefreshControl
              refreshing={refreshing}
              onRefresh={onRefresh}
              tintColor={colors.purple[600]}
            />
          }
          ItemSeparatorComponent={() => <View style={styles.separator} />}
          ListEmptyComponent={
            <View style={styles.center}>
              <Text style={styles.emptyText}>{t("empty")}</Text>
            </View>
          }
        />
      )}
    </View>
  );
}

const styles = StyleSheet.create({
  container: { flex: 1, backgroundColor: colors.cream },
  center: {
    flex: 1,
    justifyContent: "center",
    alignItems: "center",
    paddingTop: 48,
  },
  header: {
    paddingHorizontal: spacing.lg,
    paddingBottom: spacing.md,
    backgroundColor: colors.cream,
  },
  title: {
    fontSize: 22,
    fontWeight: "800",
    color: colors.ink[900],
  },
  subtitle: {
    fontSize: 13,
    color: colors.ink[500],
    marginTop: 2,
  },
  list: {
    paddingHorizontal: spacing.lg,
    paddingBottom: spacing.xxxl,
  },
  separator: { height: 6 },
  card: {
    flexDirection: "row",
    alignItems: "center",
    borderRadius: radius.xl,
    padding: spacing.md,
    gap: spacing.md,
  },
  cardImage: {
    width: 72,
    height: 72,
    borderRadius: 36,
  },
  info: {
    flex: 1,
    gap: 3,
  },
  nameRow: {
    flexDirection: "row",
    alignItems: "center",
    gap: 4,
  },
  name: {
    fontSize: 18,
    fontWeight: "700",
    color: colors.ink[900],
    flex: 1,
  },
  cause: {
    fontSize: 14,
    color: colors.purple[600],
    fontWeight: "600",
    textTransform: "capitalize",
  },
  location: {
    fontSize: 13,
    color: colors.ink[500],
  },
  donateBtn: {
    backgroundColor: colors.purple[600],
    paddingVertical: 10,
    paddingHorizontal: 16,
    borderRadius: radius.lg,
  },
  donateBtnText: {
    color: colors.white,
    fontSize: 13,
    fontWeight: "700",
  },
  emptyText: {
    color: colors.ink[500],
    fontSize: 14,
  },
});
