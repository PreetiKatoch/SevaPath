import React, { useEffect, useState } from "react";
import { ScrollView, StyleSheet, Text, TouchableOpacity, View } from "react-native";
import { useRouter } from "expo-router";
import { useTranslation } from "react-i18next";

import ApiService from "@/services/api.service";
import CauseIcon from "@/components/illustrations/CauseIcon";
import RatingStars from "@/components/ui/RatingStars";
import SectionHeader from "@/components/ui/SectionHeader";
import VerifiedBadge from "@/components/ui/VerifiedBadge";
import { colors, radius, spacing, type } from "@/constants/sevapath-theme";

type FeaturedNGO = {
  id: string;
  name: string;
  cause: string;
  rating: number;
};

/** Home's "Featured NGOs" — real NGOs from the search endpoint, sorted by real rating. */
export default function FeaturedNGOs({ title }: { title: string }) {
  const router = useRouter();
  const { t } = useTranslation("common");
  const [ngos, setNgos] = useState<FeaturedNGO[]>([]);

  useEffect(() => {
    ApiService.getNGOs({ limit: 20 })
      .then((response: any) => {
        const list = response.results || response || [];
        const mapped: FeaturedNGO[] = list.map((ngo: any) => ({
          id: ngo.id,
          name: ngo.name,
          cause: (ngo.causes && ngo.causes[0]) || "General",
          rating: ngo.rating?.overall ?? 0,
        }));
        mapped.sort((a, b) => b.rating - a.rating);
        setNgos(mapped.slice(0, 6));
      })
      .catch((error) => console.error("Failed to load featured NGOs:", error));
  }, []);

  if (ngos.length === 0) return null;

  return (
    <View>
      <SectionHeader title={title} actionLabel={t("viewAll")} onPressAction={() => router.push("/ngos")} />
      <ScrollView horizontal showsHorizontalScrollIndicator={false} contentContainerStyle={styles.row}>
        {ngos.map((ngo) => (
          <TouchableOpacity
            key={ngo.id}
            style={styles.card}
            activeOpacity={0.85}
            onPress={() => router.push(`/ngos/${ngo.id}`)}
          >
            <View style={styles.artWrapper}>
              <View style={styles.art}>
                <CauseIcon cause={ngo.cause} size={64} iconScale={0.42} />
              </View>
              <View style={styles.badgeOverlay}>
                <VerifiedBadge />
              </View>
            </View>
            <View style={styles.textWrapper}>
              <Text style={styles.name} numberOfLines={1}>
                {ngo.name}
              </Text>
              <Text style={styles.cause} numberOfLines={1}>
                {ngo.cause}
              </Text>
              {ngo.rating > 0 && <RatingStars value={ngo.rating} size={12} />}
            </View>
          </TouchableOpacity>
        ))}
      </ScrollView>
    </View>
  );
}

const styles = StyleSheet.create({
  row: {
    gap: spacing.md,
    paddingRight: spacing.lg,
  },
  card: {
    width: 156,
    backgroundColor: colors.surface,
    borderRadius: radius.lg,
    borderWidth: 1,
    borderColor: colors.border,
    overflow: "hidden",
  },
  artWrapper: {
    position: "relative",
  },
  art: {
    height: 96,
    alignItems: "center",
    justifyContent: "center",
    backgroundColor: colors.surfaceMuted,
  },
  badgeOverlay: {
    position: "absolute",
    bottom: spacing.xs,
    left: spacing.xs,
  },
  textWrapper: {
    padding: spacing.sm + 2,
    gap: 4,
  },
  name: {
    fontSize: type.caption.fontSize + 1,
    fontWeight: "700",
    color: colors.ink[900],
  },
  cause: {
    fontSize: type.caption.fontSize - 1,
    color: colors.ink[500],
  },
});
