import React from "react";
import { StyleSheet, Text, View } from "react-native";
import { Ionicons } from "@expo/vector-icons";
import { colors, type } from "@/constants/sevapath-theme";

type Props = {
  /** 0-5 rating, e.g. NGO.rating.overall from the backend */
  value: number;
  size?: number;
  showValue?: boolean;
};

/** Single-star + numeric rating, matching the reference NGO cards (e.g. "4.8 ★"). */
export default function RatingStars({ value, size = 14, showValue = true }: Props) {
  const rounded = Math.round(value * 10) / 10;
  return (
    <View style={styles.row}>
      <Ionicons name="star" size={size} color={colors.star} />
      {showValue && <Text style={styles.value}>{rounded.toFixed(1)}</Text>}
    </View>
  );
}

const styles = StyleSheet.create({
  row: {
    flexDirection: "row",
    alignItems: "center",
    gap: 4,
  },
  value: {
    fontSize: type.caption.fontSize,
    fontWeight: "700",
    color: colors.ink[900],
  },
});
