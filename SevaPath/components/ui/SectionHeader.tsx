import React from "react";
import { StyleSheet, Text, TouchableOpacity, View } from "react-native";
import { colors, type } from "@/constants/sevapath-theme";

type Props = {
  title: string;
  actionLabel?: string;
  onPressAction?: () => void;
};

/** "Section title ... View all" header, reused across Home's cause/NGO/planet sections. */
export default function SectionHeader({ title, actionLabel, onPressAction }: Props) {
  return (
    <View style={styles.row}>
      <Text style={styles.title}>{title}</Text>
      {actionLabel && onPressAction && (
        <TouchableOpacity onPress={onPressAction} hitSlop={8}>
          <Text style={styles.action}>{actionLabel}</Text>
        </TouchableOpacity>
      )}
    </View>
  );
}

const styles = StyleSheet.create({
  row: {
    flexDirection: "row",
    justifyContent: "space-between",
    alignItems: "center",
    marginBottom: 12,
  },
  title: {
    fontSize: type.title.fontSize - 2,
    fontWeight: "700",
    color: colors.ink[900],
  },
  action: {
    fontSize: type.caption.fontSize + 1,
    fontWeight: "600",
    color: colors.purple[600],
  },
});
