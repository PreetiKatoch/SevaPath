import React, { useCallback, useState } from "react";
import { ScrollView, StyleSheet, Text, View } from "react-native";
import AsyncStorage from "@react-native-async-storage/async-storage";
import { useFocusEffect } from "expo-router";
import { useTranslation } from "react-i18next";
import { useSafeAreaInsets } from "react-native-safe-area-context";

import HomeHeader from "../_components/HomeHeader";
import HeroDashaCard, { DashaSummary } from "../_components/HeroDashaCard";
import PlanetRow from "../_components/PlanetRow";
import TodaysRecommendedSeva from "../_components/TodaysRecommendedSeva";
import TrustSection from "../_components/TrustSection";
import SevaCircleCard from "../_components/SevaCircleCard";
import ImpactStats from "../_components/ImpactStats";
import ApiService from "@/services/api.service";
import { colors, spacing } from "@/constants/sevapath-theme";
import { useHomeScale } from "@/utils/useHomeScale";

type HeroState =
  | { status: "loading" }
  | { status: "guest" }
  | { status: "needsBirthDetails" }
  | { status: "ready"; data: DashaSummary };

export default function HomeScreen() {
  const { t } = useTranslation("home");
  const scale = useHomeScale();
  const insets = useSafeAreaInsets();
  const [userName, setUserName] = useState("");
  const [hero, setHero] = useState<HeroState>({ status: "loading" });

  useFocusEffect(
    useCallback(() => {
      loadHero();
    }, []),
  );

  const loadHero = async () => {
    const token = await AsyncStorage.getItem("userToken");
    const name = await AsyncStorage.getItem("userName");
    setUserName(name || "");

    if (!token) {
      setHero({ status: "guest" });
      return;
    }

    try {
      const [periods, recs]: [any, any] = await Promise.all([
        ApiService.getDashaPeriods(),
        ApiService.getRecommendations(),
      ]);

      const topRec = recs?.recommendations?.[0];

      setHero({
        status: "ready",
        data: {
          mahadashaPlanet: periods.mahadasha.planet,
          antardashaPlanet: periods.antardasha.planet,
          antardashaEndDate: periods.antardasha.end_date,
          recommendation: topRec
            ? {
                cause: topRec.recommended_cause,
                description: topRec.description,
              }
            : null,
        },
      });
    } catch (error: any) {
      // Most common cause: donor has no birth details saved yet (404 from the API).
      setHero({ status: "needsBirthDetails" });
    }
  };

  return (
    <ScrollView style={styles.container} contentContainerStyle={[styles.content, { paddingTop: insets.top }]}>
      <HomeHeader />

      <Text style={[styles.greeting, { fontSize: 18 * scale }]}>
        {userName ? t("greeting", { name: userName }) : t("guestGreeting")}
      </Text>
      <Text
        style={[
          styles.tagline,
          { fontSize: 12 * scale, marginBottom: spacing.xs * scale },
        ]}
      >
        {t("tagline")} 💜
      </Text>

      <View style={[styles.section, { marginBottom: spacing.sm * scale }]}>
        <HeroDashaCard {...hero} />
      </View>

      <View style={[styles.section, { marginBottom: spacing.sm * scale }]}>
        <PlanetRow
          title={t("explorePlanet")}
          activeGraha={
            hero.status === "ready" ? hero.data.mahadashaPlanet : null
          }
        />
      </View>

      <View style={[styles.section, { marginBottom: spacing.sm * scale }]}>
        <TodaysRecommendedSeva />
      </View>

      <View style={[styles.section, { marginBottom: spacing.xs * scale }]}>
        <TrustSection />
      </View>

      <ImpactStats title={t("impactSoFar")} />

      <View style={[styles.section, { marginTop: spacing.sm * scale, marginBottom: 0 }]}>
        <SevaCircleCard />
      </View>
    </ScrollView>
  );
}

const styles = StyleSheet.create({
  container: {
    flex: 1,
    backgroundColor: colors.cream,
  },
  content: {
    paddingHorizontal: spacing.lg,
    paddingBottom: spacing.xs,
  },
  greeting: {
    fontSize: 18,
    fontWeight: "800",
    color: colors.ink[900],
    marginTop: 0,
  },
  tagline: {
    fontSize: 12,
    color: colors.ink[500],
    marginTop: 1,
    marginBottom: spacing.sm,
  },
  section: {
    marginBottom: spacing.sm,
  },
});
