import React from "react";
import { StyleSheet, View } from "react-native";
import { MaterialCommunityIcons } from "@expo/vector-icons";
import { colors } from "@/constants/sevapath-theme";

type CauseArt = { icon: keyof typeof MaterialCommunityIcons.glyphMap; bg: string; fg: string };

// Cause codes are admin-defined and dynamic on the backend (NGOCause.cause_code),
// so this is a best-effort keyword map with a sensible default rather than an enum.
const ICON_BY_KEYWORD: ({ keyword: string } & CauseArt)[] = [
  { keyword: "elder", icon: "hand-heart", bg: colors.purple[100], fg: colors.purple[700] },
  { keyword: "senior", icon: "hand-heart", bg: colors.purple[100], fg: colors.purple[700] },
  { keyword: "disab", icon: "wheelchair-accessibility", bg: colors.indigo[500] + "22", fg: colors.indigo[600] },
  { keyword: "shelter", icon: "home-heart", bg: colors.saffron[100], fg: colors.saffron[700] },
  { keyword: "food", icon: "food-drumstick", bg: colors.saffron[100], fg: colors.saffron[700] },
  { keyword: "anna", icon: "food-drumstick", bg: colors.saffron[100], fg: colors.saffron[700] },
  { keyword: "educat", icon: "cube-outline", bg: colors.blue[100], fg: colors.blue[700] },
  { keyword: "vidya", icon: "cube-outline", bg: colors.blue[100], fg: colors.blue[700] },
  { keyword: "health", icon: "heart-pulse", bg: colors.rose[100], fg: colors.rose[700] },
  { keyword: "medic", icon: "heart-pulse", bg: colors.rose[100], fg: colors.rose[700] },
  { keyword: "animal", icon: "paw", bg: colors.emerald[100], fg: colors.emerald[700] },
  { keyword: "gau", icon: "cow", bg: colors.emerald[100], fg: colors.emerald[700] },
  { keyword: "environ", icon: "leaf", bg: colors.emerald[100], fg: colors.emerald[700] },
  { keyword: "tree", icon: "leaf", bg: colors.emerald[100], fg: colors.emerald[700] },
  { keyword: "women", icon: "gender-female", bg: colors.rose[100], fg: colors.rose[700] },
  { keyword: "child", icon: "human-child", bg: colors.saffron[100], fg: colors.saffron[700] },
  { keyword: "cloth", icon: "tshirt-crew", bg: colors.indigo[500] + "22", fg: colors.indigo[600] },
  { keyword: "vastra", icon: "tshirt-crew", bg: colors.indigo[500] + "22", fg: colors.indigo[600] },
  { keyword: "disaster", icon: "weather-hurricane", bg: colors.rose[100], fg: colors.rose[700] },
  { keyword: "relief", icon: "weather-hurricane", bg: colors.rose[100], fg: colors.rose[700] },
];

const DEFAULT_ICON: CauseArt = { icon: "hand-heart", bg: colors.purple[100], fg: colors.purple[700] };

function resolveCauseArt(causeLabel: string): CauseArt {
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
 * Coded illustration standing in for NGO/cause photography -- a soft pastel
 * tile with a cause-matched vector icon (@expo/vector-icons), not a photo.
 * See the redesign plan's "Imagery approach".
 */
export default function CauseIcon({ cause, size = 56, iconScale = 0.5 }: Props) {
  const art = resolveCauseArt(cause);
  return (
    <View
      style={[
        styles.tile,
        { width: size, height: size, borderRadius: size * 0.28, backgroundColor: art.bg },
      ]}
    >
      <MaterialCommunityIcons name={art.icon} size={size * iconScale} color={art.fg} />
    </View>
  );
}

const styles = StyleSheet.create({
  tile: {
    alignItems: "center",
    justifyContent: "center",
    overflow: "hidden",
  },
});
