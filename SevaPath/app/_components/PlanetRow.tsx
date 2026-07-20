import React from "react";
import { ScrollView, StyleSheet, Text, TouchableOpacity, View } from "react-native";
import { useRouter } from "expo-router";
import { useTranslation } from "react-i18next";
import { MaterialCommunityIcons } from "@expo/vector-icons";
import { LinearGradient } from "expo-linear-gradient";

import PlanetAvatar from "@/components/ui/PlanetAvatar";
import SectionHeader from "@/components/ui/SectionHeader";
import { GRAHAS } from "@/app/staticdata/aboutgrahas";
import { colors, spacing, type } from "@/constants/sevapath-theme";

type Props = {
  /** Highlight the donor's current-Mahadasha planet, if known. */
  activeGraha?: string | null;
  title: string;
};

/**
 * "Explore by Planet" row on Home — a horizontally scrolling carousel of all
 * 9 grahas plus a trailing "All Planets" tile (linking to the full-list
 * screen), built on the shared PlanetAvatar primitive. A right-edge fade
 * signals there's more to scroll to, since the row is intentionally wider
 * than the screen rather than paginated.
 */
export default function PlanetRow({ activeGraha, title }: Props) {
  const router = useRouter();
  const { t } = useTranslation("home");

  return (
    <View>
      <SectionHeader title={title} />
      <View>
        <ScrollView horizontal showsHorizontalScrollIndicator={false} contentContainerStyle={styles.row}>
          {GRAHAS.map((g) => (
            <PlanetAvatar
              key={g.key}
              grahaKey={g.key}
              icon={g.icon}
              chipColor={g.chipColor}
              active={activeGraha === g.key}
              size={44}
              onPress={() => router.push(`/planet/${g.key}`)}
            />
          ))}

          <TouchableOpacity style={styles.allItem} onPress={() => router.push("/all-planets")} activeOpacity={0.8}>
            <View style={styles.allCircle}>
              <MaterialCommunityIcons name="dots-grid" size={24} color={colors.purple[600]} />
            </View>
            <Text style={styles.allLabel} numberOfLines={1}>
              {t("allPlanets")}
            </Text>
          </TouchableOpacity>
        </ScrollView>

        {/* Fade + chevron hint that this row scrolls -- it's wider than the screen. */}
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
    gap: spacing.sm,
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
  allItem: {
    alignItems: "center",
    width: 56,
  },
  allCircle: {
    width: 44,
    height: 44,
    borderRadius: 22,
    backgroundColor: colors.purple[100],
    alignItems: "center",
    justifyContent: "center",
  },
  allLabel: {
    marginTop: 4,
    fontSize: type.caption.fontSize - 1,
    fontWeight: "600",
    color: colors.ink[700],
  },
});
