import React from "react";
import { StyleSheet, Text, TouchableOpacity, View } from "react-native";
import { useRouter } from "expo-router";
import { useTranslation } from "react-i18next";
import { MaterialCommunityIcons } from "@expo/vector-icons";

import PlanetAvatar from "@/components/ui/PlanetAvatar";
import SectionHeader from "@/components/ui/SectionHeader";
import { GRAHAS } from "@/app/staticdata/aboutgrahas";
import { colors, spacing, type } from "@/constants/sevapath-theme";

type Props = {
  /** Highlight the donor's current-Mahadasha planet, if known. */
  activeGraha?: string | null;
  title: string;
};

const VISIBLE_COUNT = 5;

/**
 * "Explore by Planet" row on Home — supersedes the old NavagrahaCard carousel with a
 * simpler icon row built on the shared PlanetAvatar primitive, routing to the
 * dedicated Planet Detail screen. Shows the first 5 grahas plus an "All Planets"
 * tile linking to the full list, rather than a long horizontal scroll.
 */
export default function PlanetRow({ activeGraha, title }: Props) {
  const router = useRouter();
  const { t } = useTranslation("home");

  return (
    <View>
      <SectionHeader title={title} />
      <View style={styles.row}>
        {GRAHAS.slice(0, VISIBLE_COUNT).map((g) => (
          <PlanetAvatar
            key={g.key}
            grahaKey={g.key}
            icon={g.icon}
            chipColor={g.chipColor}
            active={activeGraha === g.key}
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
      </View>
    </View>
  );
}

const styles = StyleSheet.create({
  row: {
    flexDirection: "row",
    flexWrap: "wrap",
    gap: spacing.md,
  },
  allItem: {
    alignItems: "center",
    width: 72,
  },
  allCircle: {
    width: 60,
    height: 60,
    borderRadius: 30,
    backgroundColor: colors.purple[100],
    alignItems: "center",
    justifyContent: "center",
  },
  allLabel: {
    marginTop: 6,
    fontSize: type.caption.fontSize,
    fontWeight: "600",
    color: colors.ink[700],
  },
});
