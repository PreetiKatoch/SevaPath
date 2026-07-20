import { Ionicons } from "@expo/vector-icons";
import AsyncStorage from "@react-native-async-storage/async-storage";
import { useFocusEffect, useRouter } from "expo-router";
import React, { useCallback, useEffect, useState } from "react";
import { useTranslation } from "react-i18next";
import {
  ActivityIndicator,
  Alert,
  ScrollView,
  StyleSheet,
  Text,
  TouchableOpacity,
  View,
} from "react-native";

import ApiService from "@/services/api.service";
import BeneficiarySelector, { Beneficiary } from "@/components/BeneficiarySelector";
import PremiumCard from "@/components/ui/PremiumCard";
import GradientButton from "@/components/ui/GradientButton";
import GuestGate from "@/components/ui/GuestGate";
import { colors, radius, spacing } from "@/constants/sevapath-theme";

const HERO_GUEST_BG = require("@/assets/images/illustrations/hero-guest-bg.png");
const HERO_ASPECT_RATIO = 1216 / 855;

/**
 * "My Seva" tab — personalized dasha/remedy dashboard. This is the redesigned,
 * restyled successor to app/AstroSeva.tsx (that screen is retired once nothing
 * else references it, see Phase 4 of the SevaPath redesign plan).
 */
export default function MySevaScreen() {
  const router = useRouter();
  const { t } = useTranslation("mySeva");
  const [isLoggedIn, setIsLoggedIn] = useState(false);
  const [userName, setUserName] = useState("");
  const [loading, setLoading] = useState(true);
  const [hasBirthDetails, setHasBirthDetails] = useState(false);
  const [birthDetails, setBirthDetails] = useState<any>(null);
  const [dashaPeriods, setDashaPeriods] = useState<any>(null);
  const [recommendations, setRecommendations] = useState<any[]>([]);
  const [loadingData, setLoadingData] = useState(false);
  const [selectedBeneficiary, setSelectedBeneficiary] = useState<Beneficiary>({
    name: "Self",
    type: "self",
  });

  useFocusEffect(
    useCallback(() => {
      checkAuthAndLoadData();
      return () => {};
    }, [])
  );

  const checkAuthAndLoadData = async () => {
    try {
      setLoading(true);
      const token = await AsyncStorage.getItem("userToken");
      const name = await AsyncStorage.getItem("userName");

      if (!token) {
        setIsLoggedIn(false);
        setLoading(false);
        return;
      }

      setIsLoggedIn(true);
      setUserName(name || "Sevak");

      const birthUpdated = await AsyncStorage.getItem("birthDetailsUpdated");
      if (birthUpdated === "true") {
        await AsyncStorage.removeItem("birthDetailsUpdated");
        setDashaPeriods(null);
        setRecommendations([]);
      }

      await loadBirthDetails();
    } catch (error: any) {
      console.error("Error checking auth:", error);
      setIsLoggedIn(false);
    } finally {
      setLoading(false);
    }
  };

  const loadBirthDetails = async () => {
    try {
      const details = await ApiService.getBirthDetails();
      setBirthDetails(details);
      setHasBirthDetails(true);
      await loadDashaData();
    } catch (error: any) {
      console.error("Birth details error:", error);
      if (error.message?.includes("not found") || error.message?.includes("404")) {
        setHasBirthDetails(false);
        setBirthDetails(null);
      }
    }
  };

  const loadDashaData = async () => {
    try {
      setLoadingData(true);

      let periods;
      let recs;

      if (selectedBeneficiary.type === "family_member" && selectedBeneficiary.id) {
        const [familyMemberDetails, familyMemberRecs] = await Promise.all([
          ApiService.getFamilyMemberById(selectedBeneficiary.id),
          ApiService.getFamilyMemberRemedies(selectedBeneficiary.id),
        ]);

        periods = {
          mahadasha: {
            planet: (familyMemberDetails as any).current_mahadasha || "Unknown",
            start_date: (familyMemberDetails as any).mahadasha_start_date || "",
            end_date: (familyMemberDetails as any).mahadasha_end_date || "",
          },
          antardasha: {
            planet: (familyMemberDetails as any).current_antardasha || "Unknown",
            start_date: (familyMemberDetails as any).antardasha_start_date || "",
            end_date: (familyMemberDetails as any).antardasha_end_date || "",
          },
        };

        recs = familyMemberRecs;
      } else {
        [periods, recs] = await Promise.all([
          ApiService.getDashaPeriods(),
          ApiService.getRecommendations(),
        ]);
      }

      setDashaPeriods(periods);

      const mappedRecs = (recs as any).recommendations?.map((rec: any) => ({
        id: rec.id,
        planet: rec.antardasha_planet || rec.mahadasha_planet,
        description: rec.description,
        amount: rec.remedy_item?.equivalent_amount || 101,
        remedyItem: rec.remedy_item?.name || "",
        cause: rec.recommended_cause,
        priority: rec.priority,
        matchingNgos: rec.matching_ngos || [],
      })) || [];

      setRecommendations(mappedRecs);
    } catch (error: any) {
      console.error("Failed to load dasha data:", error);
      Alert.alert("Error", "Failed to load astrology data. Please try again.");
    } finally {
      setLoadingData(false);
    }
  };

  const handleAddBirthDetails = () => {
    AsyncStorage.setItem("showBirthDetailsPrompt", "true");
    router.push("/(tabs)/profile");
  };

  const handleBeneficiaryChange = (beneficiary: Beneficiary) => {
    setSelectedBeneficiary(beneficiary);
  };

  useEffect(() => {
    if (hasBirthDetails) {
      loadDashaData();
    }
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [selectedBeneficiary]);

  const handleFindNGOs = (planet: string) => {
    router.push({
      pathname: "/ngos",
      params: {
        planet,
        beneficiaryId: selectedBeneficiary.type === "family_member" ? selectedBeneficiary.id : undefined,
        beneficiaryName: selectedBeneficiary.name,
        beneficiaryType: selectedBeneficiary.type,
      },
    });
  };

  if (loading) {
    return (
      <View style={[styles.container, styles.center]}>
        <ActivityIndicator size="large" color={colors.saffron[600]} />
      </View>
    );
  }

  if (!isLoggedIn) {
    return (
      <GuestGate
        image={HERO_GUEST_BG}
        imageAspectRatio={HERO_ASPECT_RATIO}
        icon="star-four-points"
        title={t("guest.title")}
        description={t("guest.description")}
      />
    );
  }

  if (!hasBirthDetails) {
    return (
      <ScrollView style={styles.container} contentContainerStyle={styles.scroll}>
        <View style={styles.headerRow}>
          <View>
            <Text style={styles.greeting}>{t("greeting", { name: userName })}</Text>
            <Text style={styles.subGreeting}>{t("noBirthDetails.subGreeting")}</Text>
          </View>
          <View style={styles.avatar}>
            <Text style={{ fontSize: 16 }}>🕉️</Text>
          </View>
        </View>

        <PremiumCard style={[styles.card, styles.warningCard]}>
          <Ionicons name="information-circle" size={48} color={colors.warning} />
          <Text style={styles.warningTitle}>{t("noBirthDetails.title")}</Text>
          <Text style={styles.warningText}>{t("noBirthDetails.body")}</Text>
          <GradientButton label={t("noBirthDetails.cta")} onPress={handleAddBirthDetails} />
        </PremiumCard>

        <PremiumCard style={styles.card}>
          <Text style={styles.cardHeader}>{t("noBirthDetails.whatYouGetTitle")}</Text>
          {[
            t("noBirthDetails.point1"),
            t("noBirthDetails.point2"),
            t("noBirthDetails.point3"),
            t("noBirthDetails.point4"),
          ].map((line, i) => (
            <View key={i} style={styles.bulletRow}>
              <Ionicons name="star" size={14} color={colors.saffron[600]} />
              <Text style={styles.bulletText}>{line}</Text>
            </View>
          ))}
        </PremiumCard>
      </ScrollView>
    );
  }

  return (
    <ScrollView style={styles.container} contentContainerStyle={styles.scroll}>
      <View style={styles.headerRow}>
        <View>
          <Text style={styles.greeting}>{t("greeting", { name: userName })}</Text>
          <Text style={styles.subGreeting}>{t("dashboard.subGreeting")}</Text>
        </View>
        <View style={styles.avatar}>
          <Text style={{ fontSize: 16 }}>🕉️</Text>
        </View>
      </View>

      {birthDetails && (
        <PremiumCard style={styles.card}>
          <View style={styles.infoRow}>
            <Ionicons name="calendar" size={16} color={colors.ink[500]} />
            <Text style={styles.infoText}>
              {t("dashboard.birthLine", {
                date: birthDetails.date_of_birth,
                time: birthDetails.time_of_birth,
              })}
            </Text>
          </View>
          <View style={styles.infoRow}>
            <Ionicons name="location" size={16} color={colors.ink[500]} />
            <Text style={styles.infoText}>
              {t("dashboard.placeLine", { place: birthDetails.place_of_birth })}
            </Text>
          </View>
        </PremiumCard>
      )}

      <View style={styles.card}>
        <BeneficiarySelector
          selectedBeneficiary={selectedBeneficiary}
          onBeneficiaryChange={handleBeneficiaryChange}
        />
      </View>

      {loadingData ? (
        <View style={styles.loadingContainer}>
          <ActivityIndicator size="large" color={colors.saffron[600]} />
          <Text style={styles.loadingText}>{t("dashboard.calculating")}</Text>
        </View>
      ) : dashaPeriods ? (
        <>
          <Text style={styles.sectionTitle}>{t("dashboard.periodsTitle")}</Text>

          <PremiumCard style={styles.card}>
            <View style={styles.dashaHeader}>
              <Text style={styles.dashaLabel}>{t("dashboard.mahadasha")}</Text>
              <View style={styles.dashaBadge}>
                <Text style={styles.dashaBadgeText}>{t("dashboard.majorPeriod")}</Text>
              </View>
            </View>
            <Text style={styles.dashaPlanet}>{dashaPeriods.mahadasha.planet}</Text>
            <Text style={styles.dashaDate}>
              {dashaPeriods.mahadasha.start_date} to {dashaPeriods.mahadasha.end_date}
            </Text>
          </PremiumCard>

          <PremiumCard style={styles.card}>
            <View style={styles.dashaHeader}>
              <Text style={styles.dashaLabel}>{t("dashboard.antardasha")}</Text>
              <View style={[styles.dashaBadge, { backgroundColor: colors.purple[100] }]}>
                <Text style={[styles.dashaBadgeText, { color: colors.purple[700] }]}>
                  {t("dashboard.subPeriod")}
                </Text>
              </View>
            </View>
            <Text style={styles.dashaPlanet}>{dashaPeriods.antardasha.planet}</Text>
            <Text style={styles.dashaDate}>
              {dashaPeriods.antardasha.start_date} to {dashaPeriods.antardasha.end_date}
            </Text>
          </PremiumCard>

          {recommendations.length > 0 && (
            <>
              <Text style={styles.sectionTitle}>{t("dashboard.recommendationsTitle")}</Text>
              {recommendations.map((rec) => (
                <PremiumCard key={rec.id} style={styles.card}>
                  <View style={styles.remedyHeader}>
                    <View style={{ flex: 1 }}>
                      <Text style={styles.remedyPlanet}>
                        {t("dashboard.planetRemedy", { planet: rec.planet })}
                      </Text>
                      <Text style={styles.remedyItem}>{rec.remedyItem}</Text>
                    </View>
                    <View style={styles.remedyAmount}>
                      <Text style={styles.amountText}>₹{rec.amount}</Text>
                    </View>
                  </View>

                  <Text style={styles.remedyDesc}>{rec.description}</Text>

                  <View style={styles.remedyFooter}>
                    <View style={styles.causeBadge}>
                      <Text style={styles.causeText}>{rec.cause}</Text>
                    </View>
                    <TouchableOpacity
                      style={styles.actionBtn}
                      onPress={() => handleFindNGOs(rec.planet)}
                    >
                      <Text style={styles.actionBtnText}>{t("dashboard.findNGOs")}</Text>
                      <Ionicons name="arrow-forward" size={14} color={colors.white} />
                    </TouchableOpacity>
                  </View>
                </PremiumCard>
              ))}
            </>
          )}
        </>
      ) : (
        <PremiumCard style={styles.card}>
          <Text style={styles.cardHeader}>{t("dashboard.unableToLoadTitle")}</Text>
          <Text style={styles.bulletText}>{t("dashboard.unableToLoadBody")}</Text>
          <GradientButton
            label={t("dashboard.retry")}
            onPress={loadDashaData}
            style={{ marginTop: spacing.md }}
          />
        </PremiumCard>
      )}
    </ScrollView>
  );
}

const styles = StyleSheet.create({
  container: { flex: 1, backgroundColor: colors.cream },
  center: { justifyContent: "center", alignItems: "center" },
  scroll: { padding: spacing.lg, paddingBottom: spacing.xxxl },

  card: { marginBottom: spacing.lg },
  cardHeader: { fontSize: 16, fontWeight: "700", marginBottom: spacing.md, color: colors.ink[900] },
  bulletRow: { flexDirection: "row", alignItems: "center", marginBottom: spacing.sm },
  bulletText: { marginLeft: spacing.sm, color: colors.ink[700], fontSize: 14, flex: 1 },

  warningCard: { alignItems: "center", gap: spacing.sm },
  warningTitle: { fontSize: 18, fontWeight: "700", color: colors.ink[900] },
  warningText: { fontSize: 14, color: colors.ink[500], textAlign: "center", lineHeight: 20, marginBottom: spacing.sm },

  headerRow: {
    flexDirection: "row",
    justifyContent: "space-between",
    alignItems: "center",
    marginBottom: spacing.xl,
  },
  greeting: { fontSize: 20, fontWeight: "700", color: colors.ink[900] },
  subGreeting: { fontSize: 13, color: colors.ink[500] },
  avatar: {
    width: 40,
    height: 40,
    borderRadius: 20,
    backgroundColor: colors.surfaceMuted,
    alignItems: "center",
    justifyContent: "center",
  },

  infoRow: { flexDirection: "row", alignItems: "center", marginBottom: spacing.xs },
  infoText: { fontSize: 13, color: colors.ink[500], marginLeft: spacing.sm },

  sectionTitle: { fontSize: 15, fontWeight: "700", color: colors.ink[900], marginBottom: spacing.md, marginTop: spacing.xs },
  loadingContainer: { padding: spacing.xxxl, alignItems: "center" },
  loadingText: { marginTop: spacing.sm, color: colors.ink[500], fontSize: 13 },

  dashaHeader: { flexDirection: "row", justifyContent: "space-between", alignItems: "center", marginBottom: spacing.sm },
  dashaLabel: { fontSize: 12, color: colors.ink[500], textTransform: "uppercase", fontWeight: "700" },
  dashaBadge: { backgroundColor: colors.saffron[100], paddingHorizontal: spacing.sm, paddingVertical: 4, borderRadius: radius.sm },
  dashaBadgeText: { fontSize: 10, color: colors.saffron[700], fontWeight: "700" },
  dashaPlanet: { fontSize: 20, fontWeight: "800", color: colors.ink[900], marginBottom: 4 },
  dashaDate: { fontSize: 13, color: colors.ink[500] },

  remedyHeader: { flexDirection: "row", justifyContent: "space-between", alignItems: "flex-start", marginBottom: spacing.md },
  remedyPlanet: { fontSize: 16, fontWeight: "700", color: colors.ink[900] },
  remedyItem: { fontSize: 12, color: colors.ink[500], marginTop: 2 },
  remedyAmount: { backgroundColor: colors.saffron[100], paddingHorizontal: spacing.md, paddingVertical: spacing.xs, borderRadius: radius.sm },
  amountText: { fontSize: 14, fontWeight: "700", color: colors.saffron[700] },
  remedyDesc: { fontSize: 14, color: colors.ink[700], lineHeight: 20, marginBottom: spacing.md },
  remedyFooter: { flexDirection: "row", justifyContent: "space-between", alignItems: "center" },
  causeBadge: { backgroundColor: colors.purple[100], paddingHorizontal: spacing.sm + 2, paddingVertical: spacing.xs, borderRadius: radius.sm },
  causeText: { fontSize: 11, color: colors.purple[700], fontWeight: "700" },
  actionBtn: {
    backgroundColor: colors.saffron[600],
    paddingVertical: spacing.sm,
    paddingHorizontal: spacing.md,
    borderRadius: radius.sm,
    flexDirection: "row",
    alignItems: "center",
    gap: 6,
  },
  actionBtnText: { color: colors.white, fontWeight: "700", fontSize: 13 },
});
