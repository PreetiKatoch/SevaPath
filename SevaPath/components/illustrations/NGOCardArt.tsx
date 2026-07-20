import React from "react";
import { StyleSheet, View } from "react-native";
import { LinearGradient } from "expo-linear-gradient";
import { MaterialCommunityIcons } from "@expo/vector-icons";
import CauseIcon from "./CauseIcon";
import { colors, radius } from "@/constants/sevapath-theme";

type Props = {
  cause: string;
  variant?: "thumbnail" | "banner";
};

/** NGO card/detail visual — cause-illustration art in place of a photo (no NGO image field exists). */
export default function NGOCardArt({ cause, variant = "thumbnail" }: Props) {
  if (variant === "thumbnail") {
    return <CauseIcon cause={cause} size={56} iconScale={0.5} />;
  }

  return (
    <View style={styles.banner}>
      <CauseIcon cause={cause} size={200} iconScale={0.32} />
    </View>
  );
}

const styles = StyleSheet.create({
  banner: {
    width: "100%",
    height: 220,
    borderRadius: radius.lg,
    overflow: "hidden",
    alignItems: "center",
    justifyContent: "center",
    backgroundColor: colors.surfaceMuted,
  },
});
