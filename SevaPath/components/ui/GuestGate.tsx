import React from "react";
import {
  Image,
  ScrollView,
  StyleSheet,
  Text,
  TouchableOpacity,
  useWindowDimensions,
  View,
} from "react-native";
import { useRouter } from "expo-router";
import { useTranslation } from "react-i18next";
import { LinearGradient } from "expo-linear-gradient";
import { Ionicons, MaterialCommunityIcons } from "@expo/vector-icons";

import { colors, gradients, radius, spacing } from "@/constants/sevapath-theme";

const BADGE_SIZE = 84;
const LOCK_SIZE = 30;

type Props = {
  /** Local require()'d image, e.g. hero-guest-bg.png or seva-circle-sprout.png. */
  image: any;
  /** image width / image height, so the banner sizes itself without distortion. */
  imageAspectRatio: number;
  /** MaterialCommunityIcons name shown in the badge and the divider -- matches the tab's own icon. */
  icon: keyof typeof MaterialCommunityIcons.glyphMap;
  title: string;
  description: string;
};

/**
 * Full-screen "sign in to unlock this tab" gate shown on My Seva, Donations,
 * and Profile when signed out -- an image banner, a lock badge, title,
 * description, and Sign In / Create Account actions.
 */
export default function GuestGate({ image, imageAspectRatio, icon, title, description }: Props) {
  const router = useRouter();
  const { t } = useTranslation("common");
  const { width: windowWidth } = useWindowDimensions();

  const imageWidth = windowWidth - spacing.lg * 2;
  const imageHeight = imageWidth / imageAspectRatio;

  return (
    <ScrollView
      style={styles.scrollContainer}
      contentContainerStyle={styles.container}
      showsVerticalScrollIndicator={false}
    >
      <View style={[styles.imageWrapper, { width: imageWidth, height: imageHeight }]}>
        <Image
          source={image}
          style={{ width: imageWidth, height: imageHeight }}
          resizeMode="cover"
        />
        <LinearGradient
          colors={["transparent", colors.cream]}
          style={styles.imageFade}
          pointerEvents="none"
        />

        <View style={styles.badge}>
          <LinearGradient colors={gradients.guestGate} style={styles.badgeGradient}>
            <MaterialCommunityIcons name={icon} size={BADGE_SIZE * 0.46} color={colors.white} />
          </LinearGradient>
          <View style={styles.lockBadge}>
            <Ionicons name="lock-closed" size={14} color={colors.purple[600]} />
          </View>
        </View>
      </View>

      <View style={styles.content}>
        <Text style={styles.title}>{title}</Text>

        <View style={styles.divider}>
          <View style={styles.dividerLine} />
          <MaterialCommunityIcons name={icon} size={14} color={colors.saffron[600]} />
          <View style={styles.dividerLine} />
        </View>

        <Text style={styles.description}>{description}</Text>

        <TouchableOpacity
          activeOpacity={0.85}
          style={styles.ctaWrapper}
          onPress={() => router.push("/SignInContent")}
        >
          <LinearGradient
            colors={gradients.guestGate}
            start={{ x: 0, y: 0 }}
            end={{ x: 1, y: 0 }}
            style={styles.cta}
          >
            <Ionicons name="lock-closed" size={16} color={colors.white} />
            <Text style={styles.ctaText}>{t("guestGate.signInCta")}</Text>
          </LinearGradient>
        </TouchableOpacity>

        <View style={styles.createAccountRow}>
          <Text style={styles.createAccountPrompt}>{t("guestGate.newHere")} </Text>
          <TouchableOpacity onPress={() => router.push("/register")}>
            <Text style={styles.createAccountLink}>{t("guestGate.createAccount")}</Text>
          </TouchableOpacity>
        </View>
      </View>
    </ScrollView>
  );
}

const styles = StyleSheet.create({
  scrollContainer: {
    flex: 1,
    backgroundColor: colors.cream,
  },
  container: {
    alignItems: "center",
    paddingTop: 48,
    paddingBottom: spacing.xxxl,
  },
  imageWrapper: {
    borderRadius: radius.xl,
    overflow: "hidden",
    position: "relative",
  },
  imageFade: {
    position: "absolute",
    left: 0,
    right: 0,
    bottom: 0,
    height: "35%",
  },
  badge: {
    position: "absolute",
    bottom: -BADGE_SIZE / 2,
    alignSelf: "center",
  },
  badgeGradient: {
    width: BADGE_SIZE,
    height: BADGE_SIZE,
    borderRadius: BADGE_SIZE / 2,
    alignItems: "center",
    justifyContent: "center",
    borderWidth: 4,
    borderColor: colors.cream,
  },
  lockBadge: {
    position: "absolute",
    top: -2,
    right: -2,
    width: LOCK_SIZE,
    height: LOCK_SIZE,
    borderRadius: LOCK_SIZE / 2,
    backgroundColor: colors.white,
    alignItems: "center",
    justifyContent: "center",
    borderWidth: 2,
    borderColor: colors.cream,
  },
  content: {
    width: "100%",
    alignItems: "center",
    paddingHorizontal: spacing.xl,
    paddingTop: BADGE_SIZE / 2 + spacing.lg,
  },
  title: {
    fontSize: 24,
    fontWeight: "800",
    color: colors.ink[900],
    marginBottom: spacing.sm,
  },
  divider: {
    flexDirection: "row",
    alignItems: "center",
    gap: spacing.sm,
    marginBottom: spacing.lg,
  },
  dividerLine: {
    width: 40,
    height: 1,
    backgroundColor: colors.border,
  },
  description: {
    fontSize: 14.5,
    color: colors.ink[500],
    textAlign: "center",
    lineHeight: 21,
    maxWidth: "88%",
    marginBottom: spacing.xl,
  },
  ctaWrapper: {
    width: "100%",
    borderRadius: radius.pill,
    overflow: "hidden",
  },
  cta: {
    flexDirection: "row",
    alignItems: "center",
    justifyContent: "center",
    gap: spacing.sm,
    paddingVertical: spacing.md + 2,
  },
  ctaText: {
    color: colors.white,
    fontWeight: "700",
    fontSize: 15,
  },
  createAccountRow: {
    flexDirection: "row",
    marginTop: spacing.lg,
  },
  createAccountPrompt: {
    fontSize: 13.5,
    color: colors.ink[500],
  },
  createAccountLink: {
    fontSize: 13.5,
    color: colors.purple[600],
    fontWeight: "700",
  },
});
