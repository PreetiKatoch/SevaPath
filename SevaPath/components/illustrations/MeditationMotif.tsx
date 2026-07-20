import React from "react";
import { View } from "react-native";
import Svg, { Circle } from "react-native-svg";
import { MaterialCommunityIcons } from "@expo/vector-icons";

type Props = {
  size?: number;
  color: string;
};

/**
 * Coded hero illustration for the guest Home state — a glowing zodiac-style
 * backdrop behind a meditation glyph, standing in for the reference mockup's
 * photo-style illustration (no image-generation tool available, see the
 * redesign plan's "Imagery approach").
 */
export default function MeditationMotif({ size = 120, color }: Props) {
  const center = size / 2;
  return (
    <View style={{ width: size, height: size, alignItems: "center", justifyContent: "center" }}>
      <Svg width={size} height={size} viewBox={`0 0 ${size} ${size}`} style={{ position: "absolute" }}>
        <Circle cx={center} cy={center} r={center * 0.98} fill={color} opacity={0.1} />
        <Circle cx={center} cy={center} r={center * 0.8} stroke={color} strokeWidth={1} strokeDasharray="4 5" fill="none" opacity={0.5} />
        <Circle cx={center} cy={center} r={center * 0.55} fill={color} opacity={0.18} />
      </Svg>
      <MaterialCommunityIcons name="meditation" size={size * 0.4} color={color} />
    </View>
  );
}
