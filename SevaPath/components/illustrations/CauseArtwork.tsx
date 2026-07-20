import React from "react";
import { Image, StyleSheet } from "react-native";
import CauseIcon from "./CauseIcon";

type ImageMatch = { keyword: string; source: any };

// Cause codes are admin-defined and dynamic on the backend (NGOCause.cause_code),
// so this is a best-effort keyword map -- causes with no matching illustration
// fall back to CauseIcon's coded pastel-tile treatment.
const IMAGE_BY_KEYWORD: ImageMatch[] = [
  { keyword: "educat", source: require("@/assets/images/causes/cause-education.png") },
  { keyword: "vidya", source: require("@/assets/images/causes/cause-education.png") },
  { keyword: "food", source: require("@/assets/images/causes/cause-food.png") },
  { keyword: "anna", source: require("@/assets/images/causes/cause-food.png") },
  { keyword: "health", source: require("@/assets/images/causes/cause-health.png") },
  { keyword: "medic", source: require("@/assets/images/causes/cause-health.png") },
  { keyword: "animal", source: require("@/assets/images/causes/cause-animals.png") },
  { keyword: "gau", source: require("@/assets/images/causes/cause-animals.png") },
  { keyword: "environ", source: require("@/assets/images/causes/cause-environment.png") },
  { keyword: "tree", source: require("@/assets/images/causes/cause-environment.png") },
  { keyword: "women", source: require("@/assets/images/causes/cause-women-care.png") },
];

type Props = {
  cause: string;
  size?: number;
};

/** Real illustration artwork for the "Browse by Cause" carousel, matched by keyword. */
export default function CauseArtwork({ cause, size = 60 }: Props) {
  const lower = cause.toLowerCase();
  const match = IMAGE_BY_KEYWORD.find((entry) => lower.includes(entry.keyword));

  if (!match) {
    return <CauseIcon cause={cause} size={size} />;
  }

  return (
    <Image
      source={match.source}
      style={[styles.image, { width: size, height: size, borderRadius: size * 0.28 }]}
      resizeMode="cover"
    />
  );
}

const styles = StyleSheet.create({
  image: {
    overflow: "hidden",
  },
});
