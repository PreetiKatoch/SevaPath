import React from "react";
import { ActivityIndicator, StyleSheet, Text, TouchableOpacity, ViewStyle } from "react-native";
import { LinearGradient } from "expo-linear-gradient";
import { colors, gradients, radius, spacing, type } from "@/constants/sevapath-theme";

type Variant = "cta" | "seva" | "dark" | "outline";

type Props = {
  label: string;
  onPress: () => void;
  variant?: Variant;
  loading?: boolean;
  disabled?: boolean;
  style?: ViewStyle;
};

const VARIANT_COLORS: Record<"cta" | "seva" | "dark", readonly [string, string, ...string[]]> = {
  cta: gradients.cta,
  seva: gradients.sevaCircle,
  dark: [colors.indigo[800], colors.indigo[600]],
};

/** Primary gradient CTA — used for "Donate Now", "Join Now", "Pay" actions. */
export default function GradientButton({
  label,
  onPress,
  variant = "cta",
  loading = false,
  disabled = false,
  style,
}: Props) {
  if (variant === "outline") {
    return (
      <TouchableOpacity
        activeOpacity={0.7}
        onPress={onPress}
        disabled={disabled || loading}
        style={[styles.wrapper, styles.outline, (disabled || loading) && styles.disabled, style]}
      >
        {loading ? (
          <ActivityIndicator color={colors.purple[600]} />
        ) : (
          <Text style={[styles.label, styles.outlineLabel]}>{label}</Text>
        )}
      </TouchableOpacity>
    );
  }

  return (
    <TouchableOpacity
      activeOpacity={0.85}
      onPress={onPress}
      disabled={disabled || loading}
      style={[styles.wrapper, (disabled || loading) && styles.disabled, style]}
    >
      <LinearGradient
        colors={VARIANT_COLORS[variant]}
        start={{ x: 0, y: 0 }}
        end={{ x: 1, y: 0 }}
        style={styles.gradient}
      >
        {loading ? (
          <ActivityIndicator color={colors.white} />
        ) : (
          <Text style={styles.label}>{label}</Text>
        )}
      </LinearGradient>
    </TouchableOpacity>
  );
}

const styles = StyleSheet.create({
  wrapper: {
    borderRadius: radius.pill,
    overflow: "hidden",
  },
  disabled: {
    opacity: 0.6,
  },
  gradient: {
    paddingVertical: spacing.sm + 2,
    paddingHorizontal: spacing.xl,
    alignItems: "center",
    justifyContent: "center",
  },
  outline: {
    borderWidth: 1.5,
    borderColor: colors.purple[600],
    backgroundColor: "transparent",
    paddingVertical: spacing.sm + 2,
    paddingHorizontal: spacing.lg,
    alignItems: "center",
    justifyContent: "center",
  },
  label: {
    color: colors.white,
    fontSize: type.subtitle.fontSize + 1,
    fontWeight: "700",
  },
  outlineLabel: {
    color: colors.purple[600],
  },
});
