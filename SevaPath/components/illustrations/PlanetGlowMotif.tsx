import React from "react";
import Svg, { Circle } from "react-native-svg";

type Props = {
  size?: number;
  color: string;
};

// Deterministic star positions (not random per render) so the motif doesn't flicker on re-render.
const STARS = [
  { x: 0.12, y: 0.18, r: 1.6 },
  { x: 0.85, y: 0.12, r: 1.2 },
  { x: 0.92, y: 0.55, r: 1.8 },
  { x: 0.08, y: 0.62, r: 1.2 },
  { x: 0.22, y: 0.85, r: 1.5 },
  { x: 0.78, y: 0.88, r: 1.3 },
  { x: 0.5, y: 0.06, r: 1.1 },
];

/**
 * Simple coded cosmic backdrop (soft glow + star dots) behind the planet icon on
 * Planet Detail — generic across all nine grahas rather than a literal planet illustration
 * (only Saturn actually has rings), see plan's "Imagery approach".
 */
export default function PlanetGlowMotif({ size = 260, color }: Props) {
  const center = size / 2;
  return (
    <Svg width={size} height={size} viewBox={`0 0 ${size} ${size}`}>
      <Circle cx={center} cy={center} r={center * 0.98} fill={color} opacity={0.08} />
      <Circle cx={center} cy={center} r={center * 0.74} fill={color} opacity={0.12} />
      <Circle cx={center} cy={center} r={center * 0.5} fill={color} opacity={0.18} />
      {STARS.map((s, i) => (
        <Circle key={i} cx={s.x * size} cy={s.y * size} r={s.r} fill="#FFFFFF" opacity={0.7} />
      ))}
    </Svg>
  );
}
