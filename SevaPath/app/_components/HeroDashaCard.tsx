import React from "react";
import { StyleSheet, Text, View } from "react-native";
import { LinearGradient } from "expo-linear-gradient";
import { useRouter } from "expo-router";

import GradientButton from "@/components/ui/GradientButton";
import { colors, gradients, radius, spacing } from "@/constants/sevapath-theme";

export type DashaSummary = {
  mahadashaPlanet: string;
  antardashaPlanet: string;
  antardashaEndDate?: string;
  recommendation?: { cause: string; description: string } | null;
};

type Props =
  | { status: "loading" }
  | { status: "guest" }
  | { status: "needsBirthDetails" }
  | { status: "ready"; data: DashaSummary };

/**
 * Home's hero card — the screen's single primary action ("Donate Now"), communicating
 * the Planet -> Cause -> NGO -> Donation idea immediately, per the redesign brief.
 */
export default function HeroDashaCard(props: Props) {
  const router = useRouter();

  if (props.status === "loading") {
    return <LinearGradient colors={gradients.hero} style={[styles.card, styles.loadingCard]} />;
  }

  if (props.status === "guest") {
    return (
      <LinearGradient colors={gradients.hero} style={styles.card}>
        <Text style={styles.eyebrow}>Planet → Cause → NGO → Donation</Text>
        <Text style={styles.title}>Charity guided by your horoscope</Text>
        <Text style={styles.subtitle}>
          Sign in and add your birth details to see your current Mahadasha and a Seva
          recommendation made for you.
        </Text>
        <GradientButton
          label="Sign In to Start"
          onPress={() => router.push("/SignInContent")}
          style={{ marginTop: spacing.lg, alignSelf: "flex-start" }}
        />
      </LinearGradient>
    );
  }

  if (props.status === "needsBirthDetails") {
    return (
      <LinearGradient colors={gradients.hero} style={styles.card}>
        <Text style={styles.eyebrow}>One step left</Text>
        <Text style={styles.title}>Add your birth details</Text>
        <Text style={styles.subtitle}>
          We use your date, time, and place of birth to calculate your Mahadasha and
          recommend a Seva aligned with it.
        </Text>
        <GradientButton
          label="Add Birth Details"
          onPress={() => router.push("/(tabs)/profile")}
          style={{ marginTop: spacing.lg, alignSelf: "flex-start" }}
        />
      </LinearGradient>
    );
  }

  const { data } = props;

  return (
    <LinearGradient colors={gradients.hero} style={styles.card}>
      <Text style={styles.eyebrow}>Your Current Mahadasha</Text>
      <Text style={styles.planet}>{data.mahadashaPlanet}</Text>
      <Text style={styles.antardasha}>
        Antardasha: {data.mahadashaPlanet} / {data.antardashaPlanet}
        {data.antardashaEndDate ? ` · until ${data.antardashaEndDate}` : ""}
      </Text>

      {data.recommendation && (
        <View style={styles.recommendationBox}>
          <Text style={styles.recommendationLabel}>Today's Recommended Seva</Text>
          <Text style={styles.recommendationText} numberOfLines={2}>
            {data.recommendation.description}
          </Text>
        </View>
      )}

      <GradientButton
        label="Donate Now"
        onPress={() => router.push(`/ngos?planet=${data.mahadashaPlanet}`)}
        style={{ marginTop: spacing.lg, alignSelf: "flex-start" }}
      />
    </LinearGradient>
  );
}

const styles = StyleSheet.create({
  card: {
    borderRadius: radius.xl,
    padding: spacing.xl,
  },
  loadingCard: {
    minHeight: 160,
  },
  eyebrow: {
    fontSize: 12,
    fontWeight: "700",
    letterSpacing: 0.4,
    color: "rgba(255,255,255,0.7)",
    textTransform: "uppercase",
    marginBottom: spacing.xs,
  },
  title: {
    fontSize: 20,
    fontWeight: "800",
    color: colors.white,
    marginBottom: spacing.sm,
  },
  subtitle: {
    fontSize: 14,
    color: "rgba(255,255,255,0.85)",
    lineHeight: 20,
  },
  planet: {
    fontSize: 30,
    fontWeight: "800",
    color: colors.white,
  },
  antardasha: {
    fontSize: 13,
    color: "rgba(255,255,255,0.8)",
    marginTop: 4,
  },
  recommendationBox: {
    backgroundColor: "rgba(255,255,255,0.12)",
    borderRadius: radius.md,
    padding: spacing.md,
    marginTop: spacing.lg,
  },
  recommendationLabel: {
    fontSize: 12,
    fontWeight: "700",
    color: "rgba(255,255,255,0.7)",
    marginBottom: 4,
  },
  recommendationText: {
    fontSize: 13,
    color: colors.white,
    lineHeight: 18,
  },
});
