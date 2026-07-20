import React from "react";
import { View, StyleSheet } from "react-native";
import { MaterialCommunityIcons } from "@expo/vector-icons";
import { colors } from "@/constants/sevapath-theme";

type Props = {
  size?: number;
};

/** Coded illustration for the Seva Circle card — a sprout in a soft circle with a heart badge. */
export default function SproutMotif({ size = 90 }: Props) {
  return (
    <View style={[styles.circle, { width: size, height: size, borderRadius: size / 2 }]}>
      <MaterialCommunityIcons name="sprout" size={size * 0.5} color={colors.emerald[700]} />
      <View style={styles.heartBadge}>
        <MaterialCommunityIcons name="heart" size={size * 0.22} color={colors.saffron[600]} />
      </View>
    </View>
  );
}

const styles = StyleSheet.create({
  circle: {
    backgroundColor: colors.emerald[100],
    alignItems: "center",
    justifyContent: "center",
  },
  heartBadge: {
    position: "absolute",
    top: "8%",
    right: "8%",
  },
});
