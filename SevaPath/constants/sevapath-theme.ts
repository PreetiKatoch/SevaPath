// SevaPath design system tokens.
// Single source of truth for color, spacing, radius, and type — replaces the
// hardcoded hex literals (#fa820b, #211b3b, ...) previously repeated across components.
// Not to be confused with constants/theme.ts, which is the unrelated Expo-template
// light/dark Colors used by components/ui/collapsible.tsx — left untouched.

export const colors = {
  // Deep indigo — hero cards, Planet Detail background, dark surfaces
  indigo: {
    900: "#15112A",
    800: "#1B1533",
    700: "#211B3B", // existing brand navy, kept as the mid tone
    600: "#332A5C",
    500: "#483B81",
  },

  // Purple — My Seva accent, active chips, NGO "Donate" buttons
  purple: {
    700: "#4C3B8C",
    600: "#6C4FD6",
    500: "#7C5CF0",
    100: "#EFE9FE",
  },

  // Saffron/gold — primary CTA gradient ("Donate Now")
  saffron: {
    700: "#E0720A",
    600: "#FA820B", // existing brand orange, kept as the base
    500: "#FFA940",
    200: "#FFE1BA", // Seva Circle card background, a shade darker than 100
    100: "#FFEFDD",
  },

  // Emerald — Seva Circle monthly-giving cards
  emerald: {
    800: "#0F2A12",
    700: "#1E5E28",
    500: "#4CAF50",
    100: "#E3F5E5",
  },

  // Blue and rose — additional cause-tile tones (Education, Health/Women Care)
  blue: {
    700: "#2563A8",
    600: "#3B82C6",
    100: "#E3EFFB",
  },
  rose: {
    700: "#B8256F",
    600: "#DB4C8F",
    100: "#FBE4EF",
  },

  // Warm neutrals — page backgrounds and surfaces
  cream: "#FBF8F3",
  surface: "#FFFFFF",
  surfaceMuted: "#F5F2EA",

  ink: {
    900: "#1F1B2E",
    700: "#4A4560",
    500: "#7A7690",
    300: "#C7C3D6",
  },

  border: "#EDE8DC",

  // Semantic
  success: "#2E9E5B",
  warning: "#D97706",
  danger: "#DC2626",
  star: "#F5A623",

  white: "#FFFFFF",
} as const;

export const gradients = {
  hero: [colors.indigo[800], colors.indigo[600], colors.purple[700]] as const,
  cta: [colors.saffron[600], colors.saffron[500]] as const,
  sevaCircle: [colors.emerald[800], colors.emerald[700], colors.emerald[500]] as const,
  planetDetail: [colors.indigo[900], colors.indigo[700], colors.purple[700]] as const,
  // Saffron -> purple diagonal, used for the sign-in gate's badge and CTA button.
  guestGate: [colors.saffron[600], colors.purple[600]] as const,
};

export const spacing = {
  xs: 4,
  sm: 8,
  md: 12,
  lg: 16,
  xl: 20,
  xxl: 24,
  xxxl: 32,
} as const;

export const radius = {
  sm: 8,
  md: 12,
  lg: 16,
  xl: 20,
  xxl: 24,
  pill: 999,
} as const;

export const type = {
  display: { fontSize: 28, fontWeight: "800" as const, letterSpacing: -0.3 },
  title: { fontSize: 20, fontWeight: "700" as const },
  subtitle: { fontSize: 15, fontWeight: "600" as const },
  body: { fontSize: 14, fontWeight: "400" as const },
  caption: { fontSize: 12, fontWeight: "500" as const },
  label: { fontSize: 11, fontWeight: "700" as const, letterSpacing: 0.4, textTransform: "uppercase" as const },
};

export const shadow = {
  card: {
    shadowColor: colors.indigo[900],
    shadowOffset: { width: 0, height: 4 },
    shadowOpacity: 0.08,
    shadowRadius: 12,
    elevation: 3,
  },
  raised: {
    shadowColor: colors.indigo[900],
    shadowOffset: { width: 0, height: 8 },
    shadowOpacity: 0.16,
    shadowRadius: 20,
    elevation: 8,
  },
};

export const sevaTheme = { colors, gradients, spacing, radius, type, shadow };
export default sevaTheme;
