import { useWindowDimensions } from "react-native";

const BASELINE_HEIGHT = 812;
const MAX_SCALE = 1.35;
export const TABLET_BREAKPOINT = 600;

/**
 * Full responsive context: height-based scale + tablet detection.
 * Use this in screens/components that need tablet layouts or width awareness.
 */
export function useResponsive() {
  const { width, height } = useWindowDimensions();
  const isTablet = width >= TABLET_BREAKPOINT;
  const scale = Math.min(Math.max(height / BASELINE_HEIGHT, 1), MAX_SCALE);
  // On tablets cap content width so it doesn't stretch wall-to-wall.
  const contentMaxWidth = isTablet ? 600 : width;
  return { scale, isTablet, width, height, contentMaxWidth };
}

/** Backwards-compatible: returns the height-based scale factor only. */
export function useHomeScale(): number {
  const { height } = useWindowDimensions();
  return Math.min(Math.max(height / BASELINE_HEIGHT, 1), MAX_SCALE);
}
