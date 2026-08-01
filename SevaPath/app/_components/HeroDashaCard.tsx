import React from "react";
import {
  Image,
  StyleSheet,
  Text,
  useWindowDimensions,
  View,
} from "react-native";
import { LinearGradient } from "expo-linear-gradient";
import { useRouter } from "expo-router";
import { useTranslation } from "react-i18next";
import { Ionicons } from "@expo/vector-icons";

import GradientButton from "@/components/ui/GradientButton";
import { colors, gradients, radius, spacing } from "@/constants/sevapath-theme";
import { useHomeScale } from "@/utils/useHomeScale";

const HERO_GUEST_BG = require("@/assets/images/illustrations/man-meditation.png");
const GUEST_CARD_HEIGHT = 160;
const GUEST_CARD_WIDTH = 430;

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
  const { t } = useTranslation("home");
  const { width: windowWidth } = useWindowDimensions();
  const scale = useHomeScale();

  if (props.status === "loading") {
    return (
      <LinearGradient
        colors={gradients.hero}
        style={[styles.card, styles.loadingCard]}
      />
    );
  }

  if (props.status === "guest") {
    // Explicit pixel dimensions (rather than percentage/aspectRatio) avoid a
    // react-native-web quirk where a locally-required image's intrinsic size
    // overrides layout-based sizing (position:absolute + inset:0).
    const cardWidth = Math.min(
      GUEST_CARD_WIDTH * scale,
      windowWidth - spacing.lg * 2,
    );
    const cardHeight = GUEST_CARD_HEIGHT * scale;

    return (
      <View
        style={[styles.guestCard, { width: cardWidth, height: cardHeight }]}
      >
        <Image
          source={HERO_GUEST_BG}
          style={[
            styles.guestCardImage,
            { width: cardWidth, height: cardHeight },
          ]}
          resizeMode="cover"
        />
        <LinearGradient
          colors={[
            "rgba(21,17,42,0.82)",
            "rgba(21,17,42,0.5)",
            "rgba(21,17,42,0.05)",
          ]}
          start={{ x: 0, y: 0 }}
          end={{ x: 1, y: 0 }}
          style={[styles.guestOverlay, { padding: spacing.lg * scale }]}
        >
          <Text
            style={[
              styles.guestTitle,
              { fontSize: 14 * scale, lineHeight: 18 * scale },
            ]}
          >
            {t("guestHero.title")}
          </Text>
          <Text
            style={[
              styles.guestSubtitle,
              { fontSize: 12.5 * scale, lineHeight: 17 * scale },
            ]}
          >
            {t("guestHero.body")}
          </Text>
          <GradientButton
            label={t("guestHero.cta")}
            onPress={() => router.push("/guest-horoscope")}
            style={{ marginTop: spacing.md * scale, alignSelf: "flex-start" }}
          />
          <View
            style={[styles.guestTrustRow, { marginTop: spacing.sm * scale }]}
          >
            <Ionicons
              name="lock-closed"
              size={12 * scale}
              color="rgba(255,255,255,0.75)"
            />
            <Text style={[styles.guestTrustText, { fontSize: 11 * scale }]}>
              {t("guestHero.trust")}
            </Text>
          </View>
        </LinearGradient>
      </View>
    );
  }

  if (props.status === "needsBirthDetails") {
    return (
      <LinearGradient colors={gradients.hero} style={[styles.card, { padding: spacing.xl * scale }]}>
        <Text style={[styles.eyebrow, { fontSize: 12 * scale }]}>One step left</Text>
        <Text style={[styles.title, { fontSize: 14 * scale }]}>Add your birth details</Text>
        <Text style={[styles.subtitle, { fontSize: 14 * scale }]}>
          We use your date, time, and place of birth to calculate your Mahadasha
          and recommend a Seva aligned with it.
        </Text>
        <GradientButton
          label="Add Birth Details"
          onPress={() => router.push("/(tabs)/profile")}
          style={{ marginTop: spacing.lg * scale, alignSelf: "flex-start" }}
        />
      </LinearGradient>
    );
  }

  const { data } = props;

  return (
    <LinearGradient colors={gradients.hero} style={[styles.card, { padding: spacing.xl * scale }]}>
      <Text style={[styles.eyebrow, { fontSize: 12 * scale }]}>Your Current Mahadasha</Text>
      <Text style={[styles.planet, { fontSize: 30 * scale }]}>{data.mahadashaPlanet}</Text>
      <Text style={[styles.antardasha, { fontSize: 13 * scale }]}>
        Antardasha: {data.mahadashaPlanet} / {data.antardashaPlanet}
        {data.antardashaEndDate ? ` · until ${data.antardashaEndDate}` : ""}
      </Text>

      {data.recommendation && (
        <View style={[styles.recommendationBox, { padding: spacing.md * scale, marginTop: spacing.lg * scale }]}>
          <Text style={[styles.recommendationLabel, { fontSize: 12 * scale }]}>
            Today's Recommended Seva
          </Text>
          <Text style={[styles.recommendationText, { fontSize: 13 * scale, lineHeight: 18 * scale }]} numberOfLines={2}>
            {data.recommendation.description}
          </Text>
        </View>
      )}

      <GradientButton
        label="Donate Now"
        onPress={() => router.push(`/ngos?planet=${data.mahadashaPlanet}`)}
        style={{ marginTop: spacing.lg * scale, alignSelf: "flex-start" }}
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
    minHeight: 100,
  },
  guestCard: {
    borderRadius: radius.xl,
    overflow: "hidden",
    backgroundColor: colors.indigo[900],
    position: "relative",
  },
  guestCardImage: {
    position: "absolute",
    top: 0,
    left: 0,
  },
  guestOverlay: {
    flex: 1,
    padding: spacing.lg,
    justifyContent: "center",
  },
  guestTitle: {
    fontSize: 17,
    fontWeight: "800",
    color: colors.white,
    marginBottom: 2,
    maxWidth: "78%",
    lineHeight: 21,
  },
  guestSubtitle: {
    fontSize: 12.5,
    color: "rgba(255,255,255,0.85)",
    lineHeight: 17,
    maxWidth: "78%",
  },
  guestTrustRow: {
    flexDirection: "row",
    alignItems: "center",
    gap: 6,
    marginTop: spacing.sm,
  },
  guestTrustText: {
    fontSize: 11,
    color: "rgba(255,255,255,0.75)",
    fontWeight: "600",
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
