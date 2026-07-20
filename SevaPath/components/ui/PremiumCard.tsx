import React from "react";
import { StyleSheet, View, ViewProps } from "react-native";
import { colors, radius, shadow, spacing } from "@/constants/sevapath-theme";

type Props = ViewProps & {
  padded?: boolean;
  raised?: boolean;
};

/** Rounded surface card used across Home, NGO, and Profile screens. */
export default function PremiumCard({ style, padded = true, raised = false, ...rest }: Props) {
  return (
    <View
      style={[
        styles.card,
        padded && styles.padded,
        raised ? shadow.raised : shadow.card,
        style,
      ]}
      {...rest}
    />
  );
}

const styles = StyleSheet.create({
  card: {
    backgroundColor: colors.surface,
    borderRadius: radius.lg,
    borderWidth: 1,
    borderColor: colors.border,
  },
  padded: {
    padding: spacing.lg,
  },
});
