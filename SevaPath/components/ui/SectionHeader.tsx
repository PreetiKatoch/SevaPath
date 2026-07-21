import React from "react";
import { StyleSheet, Text, TouchableOpacity, View } from "react-native";
import { colors, type } from "@/constants/sevapath-theme";
import { useHomeScale } from "@/utils/useHomeScale";

type Props = {
  title: string;
  actionLabel?: string;
  onPressAction?: () => void;
};

/** "Section title ... View all" header, reused across Home's cause/NGO/planet sections. */
export default function SectionHeader({ title, actionLabel, onPressAction }: Props) {
  const scale = useHomeScale();
  return (
    <View style={[styles.row, { marginBottom: 16 * scale }]}>
      <Text style={[styles.title, { fontSize: (type.title.fontSize - 4) * scale }]}>{title}</Text>
      {actionLabel && onPressAction && (
        <TouchableOpacity onPress={onPressAction} hitSlop={8}>
          <Text style={[styles.action, { fontSize: (type.caption.fontSize + 1) * scale }]}>
            {actionLabel}
          </Text>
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
  },
  title: {
    fontWeight: "700",
    color: colors.ink[900],
  },
  action: {
    fontWeight: "600",
    color: colors.purple[600],
  },
});
