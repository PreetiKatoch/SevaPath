import React, { useEffect, useState } from "react";
import { ScrollView, StyleSheet, Text, TouchableOpacity, View } from "react-native";
import { useRouter } from "expo-router";
import { useTranslation } from "react-i18next";
import { LinearGradient } from "expo-linear-gradient";
import { MaterialCommunityIcons } from "@expo/vector-icons";

import ApiService from "@/services/api.service";
import CauseArtwork from "@/components/illustrations/CauseArtwork";
import SectionHeader from "@/components/ui/SectionHeader";
import { colors, spacing, type } from "@/constants/sevapath-theme";
import { useHomeScale } from "@/utils/useHomeScale";

type Cause = {
  id: string;
  cause_code: string;
  display_name: string;
};

/**
 * "Browse by Cause" grid — backend-driven via the existing (previously-unused-by-
 * the-frontend) GET /api/causes endpoint, replacing the old hardcoded cause list.
 * This is the corrected, correctly-named successor to the old app/_components/ImpactCard.tsx,
 * which was actually this cause carousel mislabeled under an "impact" filename.
 */
export default function CauseGrid({ title }: { title: string }) {
  const router = useRouter();
  const { t } = useTranslation("common");
  const scale = useHomeScale();
  const [causes, setCauses] = useState<Cause[]>([]);

  useEffect(() => {
    ApiService.getCauses()
      .then((data) => setCauses(data.slice(0, 8)))
      .catch((error) => console.error("Failed to load causes:", error));
  }, []);

  if (causes.length === 0) return null;

  return (
    <View>
      <SectionHeader title={title} actionLabel={t("viewAll")} onPressAction={() => router.push("/ngos")} />
      <View>
        <ScrollView
          horizontal
          showsHorizontalScrollIndicator={false}
          contentContainerStyle={[styles.row, { gap: (spacing.md + 10) * scale }]}
        >
          {causes.map((cause) => (
            <TouchableOpacity
              key={cause.id}
              style={[styles.item, { width: 60 * scale }]}
              activeOpacity={0.8}
              onPress={() => router.push(`/ngos?cause=${cause.cause_code}`)}
            >
              <CauseArtwork cause={cause.display_name} size={44 * scale} />
              <Text
                style={[styles.label, { fontSize: (type.caption.fontSize - 1) * scale }]}
                numberOfLines={2}
              >
                {cause.display_name}
              </Text>
            </TouchableOpacity>
          ))}
        </ScrollView>

        {/* Fade + chevron hint that this row scrolls -- matches PlanetRow's affordance. */}
        <LinearGradient
          colors={["transparent", colors.cream]}
          start={{ x: 0, y: 0 }}
          end={{ x: 1, y: 0 }}
          style={styles.edgeFade}
          pointerEvents="none"
        >
          <MaterialCommunityIcons name="chevron-right" size={18} color={colors.ink[500]} />
        </LinearGradient>
      </View>
    </View>
  );
}

const styles = StyleSheet.create({
  row: {
    gap: spacing.md,
    paddingRight: spacing.xxl,
  },
  edgeFade: {
    position: "absolute",
    right: 0,
    top: 0,
    bottom: 0,
    width: 36,
    alignItems: "flex-end",
    justifyContent: "center",
  },
  item: {
    alignItems: "center",
    width: 60,
  },
  label: {
    marginTop: 4,
    fontSize: type.caption.fontSize - 1,
    fontWeight: "600",
    color: colors.ink[700],
    textAlign: "center",
  },
});
