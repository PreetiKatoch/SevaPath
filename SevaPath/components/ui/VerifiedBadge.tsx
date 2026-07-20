import React from "react";
import { StyleSheet, Text, View } from "react-native";
import { Ionicons } from "@expo/vector-icons";
import { colors, radius, spacing, type } from "@/constants/sevapath-theme";

/** Small verified-NGO pill — only rendered when the NGO's real verified_at is set. */
export default function VerifiedBadge() {
  return (
    <View style={styles.badge}>
      <Ionicons name="shield-checkmark" size={12} color={colors.success} />
      <Text style={styles.label}>Verified</Text>
    </View>
  );
}

const styles = StyleSheet.create({
  badge: {
    flexDirection: "row",
    alignItems: "center",
    gap: 4,
    backgroundColor: colors.emerald[100],
    paddingHorizontal: spacing.sm,
    paddingVertical: 3,
    borderRadius: radius.pill,
    alignSelf: "flex-start",
  },
  label: {
    fontSize: type.caption.fontSize - 1,
    fontWeight: "700",
    color: colors.success,
  },
});
