import { Ionicons } from "@expo/vector-icons";
import AsyncStorage from "@react-native-async-storage/async-storage";
import { useFocusEffect, useRouter } from "expo-router";
import React, { useCallback, useState, useEffect } from "react";
import {
  Alert,
  ScrollView,
  StyleSheet,
  Text,
  TouchableOpacity,
  View,
  ActivityIndicator,
} from "react-native";
import { Button, Surface } from "react-native-paper";
import ApiService from "../services/api.service";
import BeneficiarySelector, { Beneficiary } from "../components/BeneficiarySelector";

const COLORS = {
  bg: "#1a162e", // Deep Purple App Background
  card: "#ffffff",
  primary: "#fa820b", // Gold/Orange Action Color
  textMain: "#1f2937",
  textMuted: "#6b7280",
  success: "#10b981",
  danger: "#ef4444",
  warning: "#f59e0b",
};

export default function AstroSeva() {
  const router = useRouter();
  const [isLoggedIn, setIsLoggedIn] = useState(false);
  const [userName, setUserName] = useState("");
  const [loading, setLoading] = useState(true);
  const [hasBirthDetails, setHasBirthDetails] = useState(false);
  const [birthDetails, setBirthDetails] = useState<any>(null);
  const [dashaPeriods, setDashaPeriods] = useState<any>(null);
  const [recommendations, setRecommendations] = useState<any[]>([]);
  const [loadingData, setLoadingData] = useState(false);
  const [selectedBeneficiary, setSelectedBeneficiary] = useState<Beneficiary>({
    name: 'Self',
    type: 'self',
  });

  // Check authentication and load data on page focus
  useFocusEffect(
    useCallback(() => {
      checkAuthAndLoadData();
      return () => {};
    }, [])
  );

  const checkAuthAndLoadData = async () => {
    try {
      setLoading(true);
      
      // Check if user is logged in
      const token = await AsyncStorage.getItem("userToken");
      const name = await AsyncStorage.getItem("userName");
      
      if (!token) {
        setIsLoggedIn(false);
        setLoading(false);
        return;
      }
      
      setIsLoggedIn(true);
      setUserName(name || "Sevak");
      
      // Check if birth details were updated (from profile page)
      const birthUpdated = await AsyncStorage.getItem('birthDetailsUpdated');
      if (birthUpdated === 'true') {
        await AsyncStorage.removeItem('birthDetailsUpdated');
        // Force full reload - clear cached state first
        setDashaPeriods(null);
        setRecommendations([]);
      }
      
      // Try to fetch birth details
      await loadBirthDetails();
      
    } catch (error: any) {
      console.error('Error checking auth:', error);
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
      
      // If birth details exist, load dasha data
      await loadDashaData();
      
    } catch (error: any) {
      console.error('Birth details error:', error);
      
      // Check if it's a 404 (no birth details)
      if (error.message?.includes('not found') || error.message?.includes('404')) {
        setHasBirthDetails(false);
        setBirthDetails(null);
      } else {
        // Other error - show message
        console.error('Failed to load birth details:', error);
      }
    }
  };

  const loadDashaData = async () => {
    try {
      setLoadingData(true);
      
      let periods;
      let recs;
      
      // Load dasha and recommendations based on selected beneficiary
      if (selectedBeneficiary.type === 'family_member' && selectedBeneficiary.id) {
        // Fetch family member's dasha periods and recommendations
        const [familyMemberDetails, familyMemberRecs] = await Promise.all([
          ApiService.getFamilyMemberById(selectedBeneficiary.id),
          ApiService.getFamilyMemberRemedies(selectedBeneficiary.id),
        ]);
        
        console.log('Family member details:', familyMemberDetails);
        console.log('Family member recommendations:', familyMemberRecs);
        
        // Map family member dasha to the same format as donor dasha
        periods = {
          mahadasha: {
            planet: familyMemberDetails.current_mahadasha || 'Unknown',
            start_date: familyMemberDetails.mahadasha_start_date || '',
            end_date: familyMemberDetails.mahadasha_end_date || '',
          },
          antardasha: {
            planet: familyMemberDetails.current_antardasha || 'Unknown',
            start_date: familyMemberDetails.antardasha_start_date || '',
            end_date: familyMemberDetails.antardasha_end_date || '',
          },
        };
        
        recs = familyMemberRecs;
      } else {
        // Fetch donor's dasha periods and recommendations
        [periods, recs] = await Promise.all([
          ApiService.getDashaPeriods(),
          ApiService.getRecommendations(),
        ]);
        
        console.log('Donor dasha periods:', periods);
        console.log('Donor recommendations:', recs);
      }
      
      setDashaPeriods(periods);
      
      // Map recommendations to display format
      const mappedRecs = recs.recommendations?.map((rec: any) => ({
        id: rec.id,
        planet: rec.antardasha_planet || rec.mahadasha_planet,
        description: rec.description,
        amount: rec.remedy_item?.equivalent_amount || 101,
        remedyItem: rec.remedy_item?.name || '',
        cause: rec.recommended_cause,
        priority: rec.priority,
        matchingNgos: rec.matching_ngos || [],
      })) || [];
      
      console.log('Mapped recommendations:', mappedRecs);
      console.log('Recommendations count:', mappedRecs.length);
      
      setRecommendations(mappedRecs);
      
    } catch (error: any) {
      console.error('Failed to load dasha data:', error);
      Alert.alert('Error', 'Failed to load astrology data. Please try again.');
    } finally {
      setLoadingData(false);
    }
  };

  const handleAddBirthDetails = () => {
    // Navigate to profile with a flag to show birth details section
    AsyncStorage.setItem('showBirthDetailsPrompt', 'true');
    router.push('/(tabs)/profile');
  };

  const handleBeneficiaryChange = (beneficiary: Beneficiary) => {
    setSelectedBeneficiary(beneficiary);
  };

  // Reload dasha data when beneficiary changes
  useEffect(() => {
    if (hasBirthDetails) {
      loadDashaData();
    }
  }, [selectedBeneficiary]);

  const handleFindNGOs = async (planet: string, matchingNgos: string[]) => {
    try {
      console.log('Finding NGOs for planet:', planet);
      console.log('Matching NGOs:', matchingNgos);
      console.log('Selected beneficiary:', selectedBeneficiary);
      
      // Always navigate to NGO list with planet filter and beneficiary info
      // The NGO page will handle the search and display results
      router.push({
        pathname: '/ngos',
        params: { 
          planet: planet,
          beneficiaryId: selectedBeneficiary.type === 'family_member' ? selectedBeneficiary.id : undefined,
          beneficiaryName: selectedBeneficiary.name,
          beneficiaryType: selectedBeneficiary.type,
        }
      });
    } catch (error: any) {
      console.error('Failed to navigate to NGOs:', error);
      Alert.alert("Error", `Failed to navigate to NGO list: ${error.message}`);
    }
  };

  // Loading state
  if (loading) {
    return (
      <View style={[styles.container, styles.center]}>
        <ActivityIndicator size="large" color={COLORS.primary} />
        <Text style={styles.loadingText}>Loading...</Text>
      </View>
    );
  }

  // Not logged in - show guest view
  if (!isLoggedIn) {
    return (
      <View style={styles.container}>
        <ScrollView contentContainerStyle={styles.scroll}>
          {/* Hero Banner */}
          <View style={styles.heroCard}>
            <View style={styles.heroContent}>
              <Text style={styles.heroTitle}>Heal Karma with Seva</Text>
              <Text style={styles.heroSub}>
                Align your giving with your stars.
              </Text>
              <Button
                mode="contained"
                onPress={() => router.push("../SignInContent")}
                style={styles.heroBtn}
                buttonColor={COLORS.primary}
              >
                Sign In to Start
              </Button>
            </View>
            <Ionicons
              name="planet"
              size={80}
              color="rgba(255,255,255,0.1)"
              style={{ position: "absolute", right: -10, bottom: -10 }}
            />
          </View>

          {/* Value Props */}
          <Surface style={styles.card} elevation={2}>
            <Text style={styles.cardHeader}>Why AstroSeva?</Text>
            {[
              "Check your Graha Dasha instantly.",
              "Get verified remedies (Daan).",
              "Direct donation to trusted NGOs.",
            ].map((t, i) => (
              <View key={i} style={styles.bulletRow}>
                <Ionicons
                  name="checkmark-circle"
                  size={16}
                  color={COLORS.success}
                />
                <Text style={styles.bulletText}>{t}</Text>
              </View>
            ))}
          </Surface>
        </ScrollView>
      </View>
    );
  }

  // Logged in but no birth details
  if (!hasBirthDetails) {
    return (
      <View style={styles.container}>
        <ScrollView contentContainerStyle={styles.scroll}>
          {/* Header */}
          <View style={styles.headerRow}>
            <View>
              <Text style={styles.greeting}>Namaste, {userName}</Text>
              <Text style={styles.subGreeting}>Your Cosmic Dashboard</Text>
            </View>
            <View style={styles.avatar}>
              <Text style={{ fontSize: 16 }}>🕉️</Text>
            </View>
          </View>

          {/* Missing Birth Details Card */}
          <Surface style={styles.warningCard} elevation={2}>
            <Ionicons name="information-circle" size={48} color={COLORS.warning} />
            <Text style={styles.warningTitle}>Birth Details Required</Text>
            <Text style={styles.warningText}>
              We need your birth details (date, time, and place) to calculate your Dasha periods and provide personalized remedies.
            </Text>
            <Button
              mode="contained"
              onPress={handleAddBirthDetails}
              style={styles.warningBtn}
              buttonColor={COLORS.primary}
            >
              Add Birth Details
            </Button>
          </Surface>

          {/* Info Card */}
          <Surface style={styles.card} elevation={1}>
            <Text style={styles.cardHeader}>What You'll Get</Text>
            {[
              "Your current Mahadasha and Antardasha periods",
              "Personalized remedy recommendations",
              "Direct links to NGOs for each remedy",
              "Auspicious dates for donations",
            ].map((t, i) => (
              <View key={i} style={styles.bulletRow}>
                <Ionicons
                  name="star"
                  size={14}
                  color={COLORS.primary}
                />
                <Text style={styles.bulletText}>{t}</Text>
              </View>
            ))}
          </Surface>
        </ScrollView>
      </View>
    );
  }

  // Logged in with birth details - show dasha and recommendations
  return (
    <View style={styles.container}>
      <ScrollView contentContainerStyle={styles.scroll}>
        {/* Header */}
        <View style={styles.headerRow}>
          <View>
            <Text style={styles.greeting}>Namaste, {userName}</Text>
            <Text style={styles.subGreeting}>Your Cosmic Dashboard</Text>
          </View>
          <View style={styles.avatar}>
            <Text style={{ fontSize: 16 }}>🕉️</Text>
          </View>
        </View>

        {/* Birth Details Summary */}
        {birthDetails && (
          <Surface style={styles.infoCard} elevation={1}>
            <View style={styles.infoRow}>
              <Ionicons name="calendar" size={16} color={COLORS.textMuted} />
              <Text style={styles.infoText}>
                Birth: {birthDetails.date_of_birth} at {birthDetails.time_of_birth}
              </Text>
            </View>
            <View style={styles.infoRow}>
              <Ionicons name="location" size={16} color={COLORS.textMuted} />
              <Text style={styles.infoText}>
                Place: {birthDetails.place_of_birth}
              </Text>
            </View>
          </Surface>
        )}

        {/* Beneficiary Selector */}
        <View style={styles.beneficiarySelectorContainer}>
          <BeneficiarySelector
            selectedBeneficiary={selectedBeneficiary}
            onBeneficiaryChange={handleBeneficiaryChange}
          />
        </View>

        {/* Dasha Periods */}
        {loadingData ? (
          <View style={styles.loadingContainer}>
            <ActivityIndicator size="large" color={COLORS.primary} />
            <Text style={styles.loadingText}>Calculating your Dasha...</Text>
          </View>
        ) : dashaPeriods ? (
          <>
            <Text style={styles.sectionTitle}>Your Current Dasha Periods</Text>
            
            {/* Mahadasha Card */}
            <Surface style={styles.dashaCard} elevation={2}>
              <View style={styles.dashaHeader}>
                <Text style={styles.dashaLabel}>Mahadasha</Text>
                <View style={styles.dashaBadge}>
                  <Text style={styles.dashaBadgeText}>Major Period</Text>
                </View>
              </View>
              <Text style={styles.dashaPlanet}>{dashaPeriods.mahadasha.planet}</Text>
              <Text style={styles.dashaDate}>
                {dashaPeriods.mahadasha.start_date} to {dashaPeriods.mahadasha.end_date}
              </Text>
            </Surface>

            {/* Antardasha Card */}
            <Surface style={styles.dashaCard} elevation={2}>
              <View style={styles.dashaHeader}>
                <Text style={styles.dashaLabel}>Antardasha</Text>
                <View style={[styles.dashaBadge, { backgroundColor: '#e0f2fe' }]}>
                  <Text style={[styles.dashaBadgeText, { color: '#0369a1' }]}>Sub Period</Text>
                </View>
              </View>
              <Text style={styles.dashaPlanet}>{dashaPeriods.antardasha.planet}</Text>
              <Text style={styles.dashaDate}>
                {dashaPeriods.antardasha.start_date} to {dashaPeriods.antardasha.end_date}
              </Text>
            </Surface>

            {/* Recommendations */}
            {recommendations.length > 0 && (
              <>
                <Text style={styles.sectionTitle}>Recommended Remedies</Text>
                {recommendations.map((rec) => (
                  <Surface key={rec.id} style={styles.remedyCard} elevation={2}>
                    <View style={styles.remedyHeader}>
                      <View>
                        <Text style={styles.remedyPlanet}>{rec.planet} Remedy</Text>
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
                        onPress={() => handleFindNGOs(rec.planet, rec.matchingNgos)}
                      >
                        <Text style={styles.actionBtnText}>Find NGOs</Text>
                        <Ionicons name="arrow-forward" size={14} color="#fff" />
                      </TouchableOpacity>
                    </View>
                  </Surface>
                ))}
              </>
            )}
          </>
        ) : (
          <Surface style={styles.card} elevation={1}>
            <Text style={styles.cardHeader}>Unable to Load Dasha</Text>
            <Text style={styles.bulletText}>
              We couldn't calculate your Dasha periods. Please try again later.
            </Text>
            <Button
              mode="contained"
              onPress={loadDashaData}
              style={{ marginTop: 12 }}
              buttonColor={COLORS.primary}
            >
              Retry
            </Button>
          </Surface>
        )}
      </ScrollView>
    </View>
  );
}

const styles = StyleSheet.create({
  container: {
    flex: 1,
    backgroundColor: COLORS.bg,
  },
  center: {
    justifyContent: "center",
    alignItems: "center",
  },
  scroll: {
    padding: 16,
    paddingBottom: 40,
  },
  loadingText: {
    color: "#fff",
    marginTop: 12,
    fontSize: 14,
  },

  // Hero Section
  heroCard: {
    backgroundColor: "#2e2550",
    borderRadius: 16,
    padding: 20,
    marginBottom: 16,
    overflow: "hidden",
    borderWidth: 1,
    borderColor: "rgba(255,255,255,0.1)",
  },
  heroContent: { zIndex: 1 },
  heroTitle: {
    fontSize: 22,
    fontWeight: "800",
    color: "#fff",
    marginBottom: 4,
  },
  heroSub: { fontSize: 14, color: "#ccc", marginBottom: 16 },
  heroBtn: { alignSelf: "flex-start", borderRadius: 8 },

  // Header
  headerRow: {
    flexDirection: "row",
    justifyContent: "space-between",
    alignItems: "center",
    marginBottom: 20,
    marginTop: 10,
  },
  greeting: { fontSize: 20, fontWeight: "700", color: "#fff" },
  subGreeting: { fontSize: 13, color: "#aaa" },
  avatar: {
    width: 40,
    height: 40,
    borderRadius: 20,
    backgroundColor: "rgba(255,255,255,0.1)",
    alignItems: "center",
    justifyContent: "center",
  },

  // Cards
  card: {
    backgroundColor: COLORS.card,
    borderRadius: 12,
    padding: 16,
    marginBottom: 16,
  },
  cardHeader: {
    fontSize: 16,
    fontWeight: "700",
    marginBottom: 12,
    color: COLORS.textMain,
  },
  bulletRow: { flexDirection: "row", alignItems: "center", marginBottom: 8 },
  bulletText: { marginLeft: 8, color: COLORS.textMuted, fontSize: 14 },

  // Warning Card
  warningCard: {
    backgroundColor: COLORS.card,
    borderRadius: 12,
    padding: 24,
    marginBottom: 16,
    alignItems: "center",
  },
  warningTitle: {
    fontSize: 18,
    fontWeight: "700",
    color: COLORS.textMain,
    marginTop: 12,
    marginBottom: 8,
  },
  warningText: {
    fontSize: 14,
    color: COLORS.textMuted,
    textAlign: "center",
    marginBottom: 16,
    lineHeight: 20,
  },
  warningBtn: {
    borderRadius: 8,
  },

  // Info Card
  infoCard: {
    backgroundColor: COLORS.card,
    borderRadius: 12,
    padding: 12,
    marginBottom: 16,
  },
  infoRow: {
    flexDirection: "row",
    alignItems: "center",
    marginBottom: 6,
  },
  infoText: {
    fontSize: 13,
    color: COLORS.textMuted,
    marginLeft: 8,
  },

  // Beneficiary Selector Container
  beneficiarySelectorContainer: {
    marginBottom: 16,
  },

  // Section Title
  sectionTitle: {
    fontSize: 15,
    fontWeight: "600",
    color: "#ddd",
    marginBottom: 12,
    marginTop: 8,
  },

  // Loading Container
  loadingContainer: {
    padding: 40,
    alignItems: "center",
  },

  // Dasha Cards
  dashaCard: {
    backgroundColor: COLORS.card,
    borderRadius: 12,
    padding: 16,
    marginBottom: 12,
  },
  dashaHeader: {
    flexDirection: "row",
    justifyContent: "space-between",
    alignItems: "center",
    marginBottom: 8,
  },
  dashaLabel: {
    fontSize: 12,
    color: COLORS.textMuted,
    textTransform: "uppercase",
    fontWeight: "600",
  },
  dashaBadge: {
    backgroundColor: "#fef3c7",
    paddingHorizontal: 8,
    paddingVertical: 4,
    borderRadius: 6,
  },
  dashaBadgeText: {
    fontSize: 10,
    color: "#92400e",
    fontWeight: "700",
  },
  dashaPlanet: {
    fontSize: 20,
    fontWeight: "800",
    color: COLORS.textMain,
    marginBottom: 4,
  },
  dashaDate: {
    fontSize: 13,
    color: COLORS.textMuted,
  },

  // Remedy Cards
  remedyCard: {
    backgroundColor: COLORS.card,
    borderRadius: 12,
    padding: 16,
    marginBottom: 12,
  },
  remedyHeader: {
    flexDirection: "row",
    justifyContent: "space-between",
    alignItems: "flex-start",
    marginBottom: 12,
  },
  remedyPlanet: {
    fontSize: 16,
    fontWeight: "700",
    color: COLORS.textMain,
  },
  remedyItem: {
    fontSize: 12,
    color: COLORS.textMuted,
    marginTop: 2,
  },
  remedyAmount: {
    backgroundColor: "#fef3c7",
    paddingHorizontal: 12,
    paddingVertical: 6,
    borderRadius: 8,
  },
  amountText: {
    fontSize: 14,
    fontWeight: "700",
    color: "#92400e",
  },
  remedyDesc: {
    fontSize: 14,
    color: COLORS.textMuted,
    lineHeight: 20,
    marginBottom: 12,
  },
  remedyFooter: {
    flexDirection: "row",
    justifyContent: "space-between",
    alignItems: "center",
  },
  causeBadge: {
    backgroundColor: "#e0f2fe",
    paddingHorizontal: 10,
    paddingVertical: 6,
    borderRadius: 6,
  },
  causeText: {
    fontSize: 11,
    color: "#0369a1",
    fontWeight: "600",
  },
  actionBtn: {
    backgroundColor: COLORS.primary,
    paddingVertical: 8,
    paddingHorizontal: 16,
    borderRadius: 8,
    flexDirection: "row",
    alignItems: "center",
    gap: 6,
  },
  actionBtnText: {
    color: "#fff",
    fontWeight: "700",
    fontSize: 13,
  },
});
