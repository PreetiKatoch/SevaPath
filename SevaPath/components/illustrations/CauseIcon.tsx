import React from "react";
import { StyleSheet, View } from "react-native";
import { LinearGradient } from "expo-linear-gradient";
import { MaterialCommunityIcons } from "@expo/vector-icons";
import { colors, radius } from "@/constants/sevapath-theme";

// Cause codes are admin-defined and dynamic on the backend (NGOCause.cause_code),
// so this is a best-effort keyword map with a sensible default rather than an enum.
const ICON_BY_KEYWORD: { keyword: string; icon: keyof typeof MaterialCommunityIcons.glyphMap; colors: readonly [string, string] }[] = [
  { keyword: "elder", icon: "hand-heart", colors: [colors.purple[600], colors.purple[700]] },
  { keyword: "senior", icon: "hand-heart", colors: [colors.purple[600], colors.purple[700]] },
  { keyword: "disab", icon: "wheelchair-accessibility", colors: [colors.indigo[600], colors.indigo[700]] },
  { keyword: "shelter", icon: "home-heart", colors: [colors.saffron[600], colors.saffron[700]] },
  { keyword: "food", icon: "food-drumstick", colors: [colors.saffron[600], colors.saffron[700]] },
  { keyword: "anna", icon: "food-drumstick", colors: [colors.saffron[600], colors.saffron[700]] },
  { keyword: "educat", icon: "book-open-page-variant", colors: [colors.emerald[700], colors.emerald[500]] },
  { keyword: "vidya", icon: "book-open-page-variant", colors: [colors.emerald[700], colors.emerald[500]] },
  { keyword: "health", icon: "medical-bag", colors: [colors.danger, "#F87171"] },
  { keyword: "medic", icon: "medical-bag", colors: [colors.danger, "#F87171"] },
  { keyword: "animal", icon: "paw", colors: [colors.emerald[700], colors.emerald[500]] },
  { keyword: "gau", icon: "cow", colors: [colors.emerald[700], colors.emerald[500]] },
  { keyword: "environ", icon: "leaf", colors: [colors.emerald[700], colors.emerald[500]] },
  { keyword: "tree", icon: "leaf", colors: [colors.emerald[700], colors.emerald[500]] },
  { keyword: "women", icon: "human-female", colors: [colors.purple[600], colors.purple[700]] },
  { keyword: "child", icon: "human-child", colors: [colors.saffron[600], colors.saffron[700]] },
  { keyword: "cloth", icon: "tshirt-crew", colors: [colors.indigo[600], colors.indigo[700]] },
  { keyword: "vastra", icon: "tshirt-crew", colors: [colors.indigo[600], colors.indigo[700]] },
  { keyword: "disaster", icon: "weather-hurricane", colors: [colors.danger, "#F87171"] },
  { keyword: "relief", icon: "weather-hurricane", colors: [colors.danger, "#F87171"] },
];

const DEFAULT_ICON: { icon: keyof typeof MaterialCommunityIcons.glyphMap; colors: readonly [string, string] } = {
  icon: "hand-heart",
  colors: [colors.purple[600], colors.purple[700]],
};

function resolveCauseArt(causeLabel: string) {
  const lower = causeLabel.toLowerCase();
  const match = ICON_BY_KEYWORD.find((entry) => lower.includes(entry.keyword));
  return match ?? DEFAULT_ICON;
}

type Props = {
  cause: string;
  size?: number;
  iconScale?: number;
};

/**
 * Coded illustration standing in for NGO/cause photography — a gradient tile with a
 * cause-matched vector icon (@expo/vector-icons), not a photo. See plan's "Imagery approach".
 */
export default function CauseIcon({ cause, size = 56, iconScale = 0.5 }: Props) {
  const art = resolveCauseArt(cause);
  return (
    <LinearGradient
      colors={art.colors}
      start={{ x: 0, y: 0 }}
      end={{ x: 1, y: 1 }}
      style={[styles.tile, { width: size, height: size, borderRadius: size * 0.28 }]}
    >
      <MaterialCommunityIcons name={art.icon} size={size * iconScale} color={colors.white} />
    </LinearGradient>
  );
}

const styles = StyleSheet.create({
  tile: {
    alignItems: "center",
    justifyContent: "center",
    overflow: "hidden",
  },
});
