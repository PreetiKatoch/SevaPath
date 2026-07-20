import { Ionicons } from "@expo/vector-icons";
import AsyncStorage from "@react-native-async-storage/async-storage";
import { LinearGradient } from "expo-linear-gradient";
import { useLocalSearchParams, useRouter } from "expo-router";
import React, { useEffect, useRef, useState } from "react";
import {
  ActivityIndicator,
  Alert,
  Animated,
  Dimensions,
  SafeAreaView,
  ScrollView,
  Share,
  StyleSheet,
  Switch,
  Text,
  TextInput,
  TouchableOpacity,
  View,
} from "react-native";
import { Surface } from "react-native-paper";
import { useTranslation } from "react-i18next";
import ApiService from "../services/api.service";
import BeneficiarySelector, { Beneficiary } from "../components/BeneficiarySelector";

const { width: screenWidth } = Dimensions.get("window");

export default function DonatePage() {
  const router = useRouter();
  const { t } = useTranslation("donate");
  const params = useLocalSearchParams();
  const { ngoId, graha, amount, recurring } = params as {
    ngoId?: string;
    graha?: string;
    amount?: string;
    recurring?: string;
  };

  const [selectedAmount, setSelectedAmount] = useState(amount || "101");
  const [customAmount, setCustomAmount] = useState("");
  const [isRecurring, setIsRecurring] = useState(!!recurring);
  const [is80GEnabled, setIs80GEnabled] = useState(false);
  const [ngoData, setNgoData] = useState<any>(null);
  const [loadingNGO, setLoadingNGO] = useState(true);
  const [donating, setDonating] = useState(false);
  const [showSuccess, setShowSuccess] = useState(false);
  const [countdown, setCountdown] = useState(3);
  const [donationAmount, setDonationAmount] = useState("");
  const [completedDonationId, setCompletedDonationId] = useState<string | null>(null);
  const [selectedBeneficiary, setSelectedBeneficiary] = useState<Beneficiary>({
    name: 'Self',
    type: 'self',
  });

  const fadeAnim = useRef(new Animated.Value(0)).current;
  const scaleAnim = useRef(new Animated.Value(0.8)).current;
  const redirectTimerRef = useRef<NodeJS.Timeout | null>(null);

  const suggestedAmounts = ["51", "101", "251", "501", "1001"];

  // Load NGO details and check 80G preference
  useEffect(() => {
    check80GPreference();
    if (ngoId) {
      loadNGODetails();
    }
  }, [ngoId]);

  // Cleanup timer on unmount
  useEffect(() => {
    return () => {
      if (redirectTimerRef.current) {
        clearTimeout(redirectTimerRef.current);
      }
    };
  }, []);

  // Handle countdown and redirect
  useEffect(() => {
    if (showSuccess && countdown > 0) {
      const timer = setTimeout(() => {
        setCountdown(countdown - 1);
      }, 1000);
      return () => clearTimeout(timer);
    } else if (showSuccess && countdown === 0) {
      // Redirect to history
      router.push("/(tabs)/history");
    }
  }, [showSuccess, countdown]);

  const check80GPreference = async () => {
    try {
      const wants80G = await AsyncStorage.getItem("userWants80G");
      if (wants80G === "true") {
        setIs80GEnabled(true);
      }
    } catch (e) {
      console.log("Error checking 80G pref", e);
    }
  };

  const loadNGODetails = async () => {
    try {
      setLoadingNGO(true);
      const data = await ApiService.getNGODetail(ngoId!);
      setNgoData(data);
    } catch (error: any) {
      console.error('Failed to load NGO:', error);
      Alert.alert(t('errorTitle'), t('ngoLoadErrorBody'));
    } finally {
      setLoadingNGO(false);
    }
  };

  const openRazorpayCheckout = (sessionData: any, finalAmount: string, donorId: string) => {
    // Load Razorpay script dynamically
    const script = document.createElement('script');
    script.src = 'https://checkout.razorpay.com/v1/checkout.js';
    script.async = true;
    script.onload = () => {
      const options = {
        key: sessionData.gateway_key,
        amount: sessionData.amount * 100, // Amount in paise
        currency: sessionData.currency,
        name: 'SevaPath',
        description: `Donation to ${ngoName}`,
        order_id: sessionData.gateway_order_id,
        
        handler: async function (razorpayResponse: any) {
          try {
            console.log('✓ Payment successful, confirming...');
            
            // Call confirmation endpoint
            const confirmResult = await ApiService.confirmPayment({
              session_id: sessionData.session_id,
              payment_gateway_response: {
                razorpay_order_id: razorpayResponse.razorpay_order_id,
                razorpay_payment_id: razorpayResponse.razorpay_payment_id,
                razorpay_signature: razorpayResponse.razorpay_signature
              }
            });
            
            console.log('✓ Payment confirmed:', confirmResult);
            
            // Store donation amount and id for the success screen (receipt, share)
            setDonationAmount(finalAmount);
            setCompletedDonationId(sessionData.donation_id);

            // Show success message
            setShowSuccess(true);
            setCountdown(3);
            
            Animated.parallel([
              Animated.timing(fadeAnim, {
                toValue: 1,
                duration: 300,
                useNativeDriver: true,
              }),
              Animated.spring(scaleAnim, {
                toValue: 1,
                friction: 8,
                tension: 40,
                useNativeDriver: true,
              }),
            ]).start();
            
          } catch (error: any) {
            console.error('Payment confirmation failed:', error);
            Alert.alert(
              t('verificationFailedTitle'),
              t('verificationFailedBody', { id: sessionData.donation_id })
            );
          } finally {
            setDonating(false);
          }
        },
        
        modal: {
          ondismiss: function() {
            console.log('Payment cancelled by user');
            Alert.alert(t('cancelledTitle'), t('cancelledBody'));
            setDonating(false);
          }
        },
        
        prefill: {
          name: ngoData?.name || '',
        },
        
        theme: {
          color: '#fa820b'
        }
      };

      // @ts-ignore - Razorpay is loaded dynamically
      const rzp = new window.Razorpay(options);
      
      rzp.on('payment.failed', function (response: any) {
        console.error('Payment failed:', response.error);
        Alert.alert(
          t('paymentFailedTitle'),
          response.error.description || t('paymentFailedBody')
        );
        setDonating(false);
      });
      
      rzp.open();
    };
    
    script.onerror = () => {
      Alert.alert(t('gatewayLoadErrorTitle'), t('gatewayLoadErrorBody'));
      setDonating(false);
    };
    
    document.body.appendChild(script);
  };

  const handleDonate = async () => {
    const finalAmount = customAmount || selectedAmount;

    // Validate amount
    if (!finalAmount || parseInt(finalAmount) < 1) {
      Alert.alert(t('invalidAmountTitle'), t('invalidAmountBody'));
      return;
    }

    if (!ngoId) {
      Alert.alert(t('errorTitle'), t('ngoMissingBody'));
      return;
    }

    try {
      setDonating(true);

      // Get donor_id from AsyncStorage
      const donorId = await AsyncStorage.getItem('userId');
      if (!donorId) {
        Alert.alert(t('errorTitle'), t('loginRequiredBody'));
        router.push('/(tabs)/profile');
        return;
      }

      // Check if this is a recurring donation
      if (isRecurring) {
        console.log('🔵 Starting recurring donation creation...');
        
        // For recurring donations, we need to:
        // 1. Set up the recurring donation configuration first
        // 2. Create the initial donation linked to the recurring setup
        
        try {
          // Step 1: Set up recurring donation for future payments
          console.log('🔵 Step 1: Creating recurring setup...');
          const recurringData = {
            donor_id: donorId,
            ngo_id: ngoId,
            amount: parseInt(finalAmount),
            currency: 'INR',
            frequency: 'monthly',  // Default to monthly for now
            payment_method: 'upi_vpa',
            scheduling_type: 'simple',
            calendar_system: 'gregorian'
          };

          const recurringSetup = await ApiService.createRecurringDonation(recurringData);
          console.log('✅ Step 1 Complete: Recurring setup created:', recurringSetup);
          
          // Step 2: Create initial donation (shows in history immediately)
          console.log('🔵 Step 2: Creating initial donation...');
          console.log('🔗 Linking initial donation to recurring setup ID:', (recurringSetup as any).id);
          // Note: We create a one-time donation that will show in history
          // The recurring setup will handle future automatic payments
          const initialDonationData = {
            donor_id: donorId,
            ngo_id: ngoId,
            amount: parseInt(finalAmount),
            currency: 'INR',
            payment_method: 'upi_vpa',
            is_anonymous: false,
            recurring_donation_id: (recurringSetup as any).id,  // 🔗 Link to recurring setup
            family_member_id: selectedBeneficiary.type === 'family_member' ? selectedBeneficiary.id : undefined,
          };

          const sessionData = await ApiService.createDonation(initialDonationData);
          console.log('✅ Step 2 Complete: Initial donation created:', sessionData);
          console.log('✅ Recurring donation flow completed successfully!');
          
          // Open Razorpay checkout for initial payment
          openRazorpayCheckout(sessionData, finalAmount, donorId);
          
        } catch (recurringError: any) {
          console.error('❌ Recurring donation creation failed:', recurringError);
          throw new Error(`Recurring donation failed: ${recurringError.message}`);
        }
      } else {
        // Create one-time donation
        const donationData = {
          donor_id: donorId,
          ngo_id: ngoId,
          amount: parseInt(finalAmount),
          currency: 'INR',
          payment_method: 'upi_vpa',
          is_anonymous: false,
          family_member_id: selectedBeneficiary.type === 'family_member' ? selectedBeneficiary.id : undefined,
        };

        const sessionData = await ApiService.createDonation(donationData);
        console.log('✓ Donation created, opening Razorpay checkout...');
        
        // Open Razorpay checkout
        openRazorpayCheckout(sessionData, finalAmount, donorId);
      }

    } catch (error: any) {
      console.error('Donation failed:', error);
      Alert.alert(t('donationFailedTitle'), error.message || t('paymentFailedBody'));
      setDonating(false);
    }
  };

  const handleViewHistoryNow = () => {
    if (redirectTimerRef.current) {
      clearTimeout(redirectTimerRef.current);
    }
    router.push("/(tabs)/history");
  };

  const handleMakeAnotherDonation = () => {
    if (redirectTimerRef.current) {
      clearTimeout(redirectTimerRef.current);
    }
    setShowSuccess(false);
    setCustomAmount("");
    setSelectedAmount("101");
    setIsRecurring(false);
    fadeAnim.setValue(0);
    scaleAnim.setValue(0.8);
  };

  const handleShare = async () => {
    try {
      await Share.share({
        message: t('success.shareMessage', { amount: donationAmount, name: ngoName }),
      });
    } catch (error) {
      console.error("Share failed:", error);
    }
  };

  const handleViewReceipt = async () => {
    if (!completedDonationId) return;
    try {
      const blob = await ApiService.downloadReceiptByDonation(completedDonationId);
      if (typeof window !== "undefined" && window.document) {
        const url = URL.createObjectURL(blob);
        const a = document.createElement("a");
        a.href = url;
        a.download = `receipt_${completedDonationId}.pdf`;
        document.body.appendChild(a);
        a.click();
        document.body.removeChild(a);
        URL.revokeObjectURL(url);
      } else {
        Alert.alert(t('success.receiptReadyTitle'), t('success.receiptReadyBody'));
      }
    } catch (error: any) {
      console.error("Failed to download receipt:", error);
      Alert.alert(t('success.receiptUnavailableTitle'), t('success.receiptUnavailableBody'));
    }
  };

  const ngoName = loadingNGO ? t('loadingNGO') : (ngoData?.name || t('ngoPartnerFallback'));
  return (
    <LinearGradient colors={["#1a162e", "#2a2250"]} style={{ flex: 1 }}>
      <SafeAreaView style={{ flex: 1 }}>
        <View style={styles.header}>
          <Text style={styles.headerTitle}>{t('headerTitle')}</Text>
        </View>

        <ScrollView contentContainerStyle={styles.centerContainer}>
          <Surface style={styles.card} elevation={4}>
            {/* 1. NGO Info */}
            <View style={styles.ngoSection}>
              <View style={styles.ngoIcon}>
                <Text style={{ fontSize: 24 }}>🙏</Text>
              </View>
              <View>
                <Text style={styles.ngoName}>{ngoName}</Text>
                <Text style={styles.ngoSub}>{t('verifiedPartner')}</Text>
              </View>
            </View>

            {/* 1.5 Beneficiary Selector */}
            <BeneficiarySelector
              selectedBeneficiary={selectedBeneficiary}
              onBeneficiaryChange={setSelectedBeneficiary}
              disabled={donating}
            />

            {/* 2. Amount Selection */}
            <Text style={styles.label}>{t('selectAmount')}</Text>
            <View style={styles.chipRow}>
              {suggestedAmounts.map((amt) => {
                const isActive = selectedAmount === amt && !customAmount;
                return (
                  <TouchableOpacity
                    key={amt}
                    onPress={() => {
                      setSelectedAmount(amt);
                      setCustomAmount("");
                    }}
                    style={[styles.chip, isActive && styles.chipActive]}
                  >
                    <Text
                      style={[
                        styles.chipText,
                        isActive && styles.chipTextActive,
                      ]}
                    >
                      ₹{amt}
                    </Text>
                  </TouchableOpacity>
                );
              })}
            </View>

            <View style={styles.inputBox}>
              <Text style={styles.rupee}>₹</Text>
              <TextInput
                style={styles.input}
                placeholder={t('otherAmount')}
                placeholderTextColor="#999"
                keyboardType="numeric"
                value={customAmount}
                onChangeText={(value) => {
                  setCustomAmount(value);
                  setSelectedAmount("");
                }}
              />
            </View>

            {/* 3. Recurring Toggle */}
            <View style={styles.toggleRow}>
              <Text style={styles.toggleText}>{t('makeMonthly')}</Text>
              <Switch
                value={isRecurring}
                onValueChange={setIsRecurring}
                trackColor={{ true: "#fa820b", false: "#ddd" }}
                thumbColor="#fff"
              />
            </View>

            {/* 4. 80G Tax Benefit Message (Conditional) */}
            {is80GEnabled && (
              <View style={styles.taxBenefitBox}>
                <Ionicons
                  name="document-text-outline"
                  size={20}
                  color="#15803d"
                />
                <Text style={styles.taxBenefitText}>
                  {t('taxBenefitPrefix')}
                  <Text style={{ fontWeight: "700" }}>{t('taxBenefitBold')}</Text>
                  {t('taxBenefitSuffix')}
                </Text>
              </View>
            )}

            {/* 5. Pay Button */}
            <TouchableOpacity 
              style={[styles.payBtn, donating && { opacity: 0.7 }]} 
              onPress={handleDonate}
              disabled={donating || loadingNGO}
            >
              <LinearGradient
                colors={["#fa820b", "#e67e22"]}
                style={styles.payGradient}
              >
                {donating ? (
                  <ActivityIndicator color="#fff" />
                ) : (
                  <Text style={styles.payText}>
                    {t('pay', { amount: customAmount || selectedAmount })}
                  </Text>
                )}
              </LinearGradient>
            </TouchableOpacity>

            <Text style={styles.secureText}>
              🔒 {t('secureText')}
            </Text>
          </Surface>
        </ScrollView>

        {/* Success Message Overlay */}
        {showSuccess && (
          <Animated.View
            style={[
              styles.successOverlay,
              {
                opacity: fadeAnim,
                transform: [{ scale: scaleAnim }],
              },
            ]}
          >
            <Surface style={styles.successCard} elevation={5}>
              {/* Success Icon */}
              <View style={styles.successIconContainer}>
                <View style={styles.successIconCircle}>
                  <Ionicons name="checkmark" size={48} color="#fff" />
                </View>
              </View>

              {/* Success Title */}
              <Text style={styles.successTitle}>{t('success.title')}</Text>

              {/* Donation Details */}
              <View style={styles.successDetails}>
                <Text style={styles.successAmount}>₹{donationAmount}</Text>
                <Text style={styles.successNGO}>{t('success.toNGO', { name: ngoName })}</Text>
                {selectedBeneficiary.type === 'family_member' && (
                  <View style={styles.successBeneficiaryBadge}>
                    <Ionicons name="people" size={16} color="#7c3aed" />
                    <Text style={styles.successBeneficiaryText}>
                      {t('success.beneficiary', {
                        name: selectedBeneficiary.name,
                        relationship: selectedBeneficiary.relationship,
                      })}
                    </Text>
                  </View>
                )}
                {isRecurring && (
                  <View style={styles.successRecurringBadge}>
                    <Ionicons name="repeat" size={16} color="#7c3aed" />
                    <Text style={styles.successRecurringText}>
                      {t('success.recurring')}
                    </Text>
                  </View>
                )}
                {is80GEnabled && (
                  <View style={styles.success80GBadge}>
                    <Ionicons name="document-text" size={16} color="#15803d" />
                    <Text style={styles.success80GText}>
                      {t('success.receiptWillGenerate')}
                    </Text>
                  </View>
                )}
              </View>

              {/* Quick actions: Share + View Receipt */}
              <View style={styles.quickActionsRow}>
                <TouchableOpacity style={styles.quickActionBtn} onPress={handleShare}>
                  <Ionicons name="share-social-outline" size={16} color="#7c3aed" />
                  <Text style={styles.quickActionText}>{t('success.share')}</Text>
                </TouchableOpacity>
                {completedDonationId && (
                  <TouchableOpacity style={styles.quickActionBtn} onPress={handleViewReceipt}>
                    <Ionicons name="receipt-outline" size={16} color="#7c3aed" />
                    <Text style={styles.quickActionText}>{t('success.viewReceipt')}</Text>
                  </TouchableOpacity>
                )}
              </View>

              {/* Countdown */}
              <Text style={styles.countdownText}>
                {t('success.countdown', { count: countdown })}
              </Text>

              {/* Action Buttons */}
              <View style={styles.successButtons}>
                <TouchableOpacity
                  style={styles.successButtonPrimary}
                  onPress={handleViewHistoryNow}
                >
                  <Text style={styles.successButtonPrimaryText}>
                    {t('success.viewHistoryNow')}
                  </Text>
                </TouchableOpacity>

                <TouchableOpacity
                  style={styles.successButtonSecondary}
                  onPress={handleMakeAnotherDonation}
                >
                  <Text style={styles.successButtonSecondaryText}>
                    {t('success.makeAnother')}
                  </Text>
                </TouchableOpacity>
              </View>
            </Surface>
          </Animated.View>
        )}
      </SafeAreaView>
    </LinearGradient>
  );
}

const styles = StyleSheet.create({
  header: {
    padding: 16,
    alignItems: "center",
    justifyContent: "center",
  },
  headerTitle: { color: "#fff", fontSize: 18, fontWeight: "600" },

  centerContainer: {
    flexGrow: 1,
    justifyContent: "center",
    alignItems: "center",
    padding: 20,
  },

  card: {
    width: "100%",
    maxWidth: 400,
    borderRadius: 24,
    backgroundColor: "#fff",
    padding: 24,
    shadowColor: "#000",
    shadowOpacity: 0.2,
    shadowRadius: 10,
    elevation: 5,
  },

  ngoSection: {
    flexDirection: "row",
    alignItems: "center",
    marginBottom: 24,
    borderBottomWidth: 1,
    borderBottomColor: "#f0f0f0",
    paddingBottom: 16,
  },
  ngoIcon: {
    width: 48,
    height: 48,
    borderRadius: 12,
    backgroundColor: "#fff8e1",
    alignItems: "center",
    justifyContent: "center",
    marginRight: 14,
  },
  ngoName: { fontSize: 18, fontWeight: "700", color: "#211b3b" },
  ngoSub: { fontSize: 13, color: "#666", marginTop: 2 },

  label: {
    fontSize: 13,
    fontWeight: "600",
    color: "#888",
    marginBottom: 12,
    textTransform: "uppercase",
  },

  chipRow: { flexDirection: "row", flexWrap: "wrap", gap: 8, marginBottom: 16 },
  chip: {
    paddingVertical: 8,
    paddingHorizontal: 16,
    borderRadius: 20,
    borderWidth: 1,
    borderColor: "#e0e0e0",
    backgroundColor: "#f9f9f9",
  },
  chipActive: {
    backgroundColor: "#fa820b",
    borderColor: "#fa820b",
  },
  chipText: { fontSize: 14, fontWeight: "600", color: "#555" },
  chipTextActive: { color: "#fff" },

  inputBox: {
    flexDirection: "row",
    alignItems: "center",
    backgroundColor: "#f5f5f5",
    borderRadius: 12,
    paddingHorizontal: 16,
    height: 50,
    marginBottom: 20,
  },
  rupee: { fontSize: 18, color: "#333", marginRight: 8, fontWeight: "700" },
  input: { flex: 1, fontSize: 18, fontWeight: "600", color: "#333" },

  toggleRow: {
    flexDirection: "row",
    justifyContent: "space-between",
    alignItems: "center",
    marginBottom: 16, // reduced slightly
    paddingVertical: 4,
  },
  toggleText: { fontSize: 15, color: "#333", fontWeight: "500" },

  // NEW: 80G Info Box Style
  taxBenefitBox: {
    flexDirection: "row",
    backgroundColor: "#dcfce7", // Very light green
    padding: 12,
    borderRadius: 12,
    marginBottom: 20,
    alignItems: "flex-start",
    borderWidth: 1,
    borderColor: "#bbf7d0",
  },
  taxBenefitText: {
    flex: 1,
    marginLeft: 8,
    color: "#166534", // Dark green text
    fontSize: 13,
    lineHeight: 18,
  },

  payBtn: { borderRadius: 16, overflow: "hidden", marginBottom: 12 },
  payGradient: { paddingVertical: 16, alignItems: "center" },
  payText: { color: "#fff", fontSize: 18, fontWeight: "700" },

  secureText: { textAlign: "center", color: "#999", fontSize: 12 },

  // Success Overlay Styles
  successOverlay: {
    position: "absolute",
    top: 0,
    left: 0,
    right: 0,
    bottom: 0,
    backgroundColor: "rgba(0, 0, 0, 0.7)",
    justifyContent: "center",
    alignItems: "center",
    padding: 20,
  },
  successCard: {
    backgroundColor: "#fff",
    borderRadius: 24,
    padding: 32,
    width: "100%",
    maxWidth: 400,
    alignItems: "center",
  },
  successIconContainer: {
    marginBottom: 20,
  },
  successIconCircle: {
    width: 80,
    height: 80,
    borderRadius: 40,
    backgroundColor: "#10b981",
    justifyContent: "center",
    alignItems: "center",
    shadowColor: "#10b981",
    shadowOffset: { width: 0, height: 4 },
    shadowOpacity: 0.3,
    shadowRadius: 8,
    elevation: 8,
  },
  successTitle: {
    fontSize: 24,
    fontWeight: "800",
    color: "#1f2937",
    marginBottom: 16,
    textAlign: "center",
  },
  successDetails: {
    alignItems: "center",
    marginBottom: 20,
    width: "100%",
  },
  successAmount: {
    fontSize: 36,
    fontWeight: "800",
    color: "#fa820b",
    marginBottom: 8,
  },
  successNGO: {
    fontSize: 16,
    color: "#6b7280",
    marginBottom: 12,
    textAlign: "center",
  },
  success80GBadge: {
    flexDirection: "row",
    alignItems: "center",
    backgroundColor: "#dcfce7",
    paddingHorizontal: 12,
    paddingVertical: 8,
    borderRadius: 12,
    marginTop: 8,
  },
  success80GText: {
    fontSize: 13,
    color: "#15803d",
    fontWeight: "600",
    marginLeft: 6,
  },
  successBeneficiaryBadge: {
    flexDirection: "row",
    alignItems: "center",
    backgroundColor: "#f5f3ff",
    paddingHorizontal: 12,
    paddingVertical: 8,
    borderRadius: 12,
    marginTop: 8,
  },
  successBeneficiaryText: {
    fontSize: 13,
    color: "#7c3aed",
    fontWeight: "600",
    marginLeft: 6,
  },
  successRecurringBadge: {
    flexDirection: "row",
    alignItems: "center",
    backgroundColor: "#f5f3ff",
    paddingHorizontal: 12,
    paddingVertical: 8,
    borderRadius: 12,
    marginTop: 8,
  },
  successRecurringText: {
    fontSize: 13,
    color: "#7c3aed",
    fontWeight: "600",
    marginLeft: 6,
  },
  quickActionsRow: {
    flexDirection: "row",
    gap: 10,
    marginBottom: 20,
  },
  quickActionBtn: {
    flexDirection: "row",
    alignItems: "center",
    backgroundColor: "#f5f3ff",
    paddingHorizontal: 14,
    paddingVertical: 8,
    borderRadius: 20,
  },
  quickActionText: {
    fontSize: 13,
    fontWeight: "600",
    color: "#7c3aed",
    marginLeft: 6,
  },
  countdownText: {
    fontSize: 14,
    color: "#9ca3af",
    marginBottom: 24,
    textAlign: "center",
  },
  successButtons: {
    width: "100%",
    gap: 12,
  },
  successButtonPrimary: {
    backgroundColor: "#fa820b",
    paddingVertical: 14,
    borderRadius: 12,
    alignItems: "center",
  },
  successButtonPrimaryText: {
    color: "#fff",
    fontSize: 16,
    fontWeight: "700",
  },
  successButtonSecondary: {
    backgroundColor: "#f3f4f6",
    paddingVertical: 14,
    borderRadius: 12,
    alignItems: "center",
  },
  successButtonSecondaryText: {
    color: "#374151",
    fontSize: 16,
    fontWeight: "600",
  },
});
