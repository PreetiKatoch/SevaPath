import { useWindowDimensions } from "react-native";

// Home's sizing was tuned to fit one screen (no scroll) on a 375x812 viewport
// (iPhone 13 mini-ish). On taller phones (iPhone 14/15 Pro Max, etc.) that
// tuned size looks cramped/tiny relative to the extra screen real estate, so
// this scales Home's fonts/icons/spacing up proportionally to the actual
// window height -- never below the tuned baseline (1x), so it still fits
// without scrolling on the smallest supported screens.
const BASELINE_HEIGHT = 812;
const MAX_SCALE = 1.35;

export function useHomeScale(): number {
  const { height } = useWindowDimensions();
  const scale = height / BASELINE_HEIGHT;
  return Math.min(Math.max(scale, 1), MAX_SCALE);
}
