import React from "react";
import { StyleSheet, Text, View } from "react-native";
import { colors, type } from "@/constants/sevapath-theme";

type Props = {
  value: string | number;
  label: string;
};

/** Single stat in Home's "Impact so far" row — value must come from real data (0 if unavailable). */
export default function StatPill({ value, label }: Props) {
  return (
    <View style={styles.item}>
      <Text style={styles.value}>{value}</Text>
      <Text style={styles.label}>{label}</Text>
    </View>
  );
}

const styles = StyleSheet.create({
  item: {
    alignItems: "center",
    flex: 1,
  },
  value: {
    fontSize: type.title.fontSize,
    fontWeight: "800",
    color: colors.ink[900],
  },
  label: {
    fontSize: type.caption.fontSize - 1,
    color: colors.ink[500],
    marginTop: 2,
    textAlign: "center",
  },
});
