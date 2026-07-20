import React from "react";
import { Image, StyleSheet, Text, TouchableOpacity, View } from "react-native";
import { colors, type } from "@/constants/sevapath-theme";
import type { GrahaKey } from "@/app/staticdata/aboutgrahas";

type Props = {
  grahaKey: GrahaKey;
  icon: any;
  chipColor: string;
  active?: boolean;
  size?: number;
  onPress?: () => void;
};

/** Circular planet icon used in Home's "Explore by Planet" row and Planet Detail's chip row. */
export default function PlanetAvatar({ grahaKey, icon, chipColor, active, size = 60, onPress }: Props) {
  return (
    <TouchableOpacity activeOpacity={0.8} onPress={onPress} style={styles.item}>
      <View
        style={[
          styles.circle,
          {
            width: size,
            height: size,
            borderRadius: size / 2,
            borderColor: active ? chipColor : colors.border,
            borderWidth: active ? 2 : 1,
          },
        ]}
      >
        <Image source={icon} style={styles.image} resizeMode="cover" />
      </View>
      <Text style={styles.label} numberOfLines={1}>
        {grahaKey}
      </Text>
    </TouchableOpacity>
  );
}

const styles = StyleSheet.create({
  item: {
    alignItems: "center",
    width: 72,
  },
  circle: {
    overflow: "hidden",
    backgroundColor: colors.surfaceMuted,
    alignItems: "center",
    justifyContent: "center",
  },
  image: {
    width: "100%",
    height: "100%",
  },
  label: {
    marginTop: 6,
    fontSize: type.caption.fontSize,
    fontWeight: "600",
    color: colors.ink[700],
  },
});
