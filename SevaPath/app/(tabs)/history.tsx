import { Ionicons } from "@expo/vector-icons";
import AsyncStorage from "@react-native-async-storage/async-storage";
import { useFocusEffect } from "expo-router";
import React, { useCallback, useState } from "react";
import {
  ActivityIndicator,
  Alert,
  FlatList,
  RefreshControl,
  StyleSheet,
  Text,
  TouchableOpacity,
  View,
} from "react-native";
import { LinearGradient } from "expo-linear-gradient";
import SignInContent from "../SignInContent";
import ApiService from "../../services/api.service";

type Donation = {
  id: string;
  date: string;
  ngoName: string;
  cause: string;
  remedy?: string; // Dasha planet if applicable
  amount: number;
  receiptId?: string;
  createdAt: string; // For sorting
  status: string; // Donation status (pending, completed, failed, etc.)
  isRecurring: boolean; // Whether this is a recurring donation
  nextPaymentDate?: string; // Next payment date for recurring donations
  familyMemberName?: string; // Family member name if donation is for a family member
  familyMemberRelationship?: string; // Family member relationship
};

export default function HistoryScreen() {
  const [loading, setLoading] = useState(true);
  const [hasToken, setHasToken] = useState(false);
  const [donations, setDonations] = useState<Donation[]>([]);
  const [filter, setFilter] = useState<"all" | "gau" | "education">("all");
  const [refreshing, setRefreshing] = useState(false);

  useFocusEffect(
    useCallback(() => {
      checkAuthAndLoad();
    }, [filter])
  );

  const checkAuthAndLoad = async () => {
    try {
      const token = await AsyncStorage.getItem("userToken");
      setHasToken(!!token);

      if (token) {
        await loadDonations();
      }
    } finally {
      setLoading(false);
    }
  };

  const loadDonations = async () => {
    try {
      setLoading(true);
      
      const params: any = { limit: 100 };
      
      const data = await ApiService.getDonationHistory(params);
      
      // DEBUG: Log the raw API response
      console.log('=== RAW API RESPONSE ===');
      console.log('Full data:', JSON.stringify(data, null, 2));
      
      // API returns DonationHistoryResponse with donations array
      const donationsArray = (data as any).donations || [];
      
      // DEBUG: Log first donation to see structure
      if (donationsArray.length > 0) {
        console.log('=== FIRST DONATION ===');
        console.log('Donation:', JSON.stringify(donationsArray[0], null, 2));
        console.log('NGO object:', donationsArray[0].ngo);
        console.log('NGO name:', donationsArray[0].ngo?.name);
      }
      
      // Map API response to display format
      const mappedDonations = donationsArray.map((donation: any) => {
        const ngoName = donation.ngo?.name || 'Unknown NGO';
        console.log(`Mapping donation ${donation.id}: NGO name = ${ngoName}, is_recurring = ${donation.is_recurring}`);
        
        // Format next payment date if available
        let nextPaymentDate = null;
        if (donation.is_recurring && donation.next_payment_date) {
          nextPaymentDate = new Date(donation.next_payment_date).toLocaleDateString('en-US', {
            month: 'short',
            day: 'numeric',
            year: 'numeric'
          });
        }
        
        return {
          id: donation.id,
          date: new Date(donation.created_at).toLocaleDateString('en-US', {
            month: 'short',
            day: 'numeric',
            year: 'numeric'
          }),
          ngoName: ngoName,
          cause: donation.ngo?.causes?.[0] || 'General',
          remedy: donation.mahadasha_planet || donation.antardasha_planet || null,
          amount: donation.amount,
          receiptId: donation.receipt_id,
          createdAt: donation.created_at,
          status: donation.status,
          isRecurring: donation.is_recurring || false,
          nextPaymentDate: nextPaymentDate,
          familyMemberName: donation.family_member_name || null,
          familyMemberRelationship: donation.family_member_relationship || null,
        };
      });
      
      // Sort by date (newest first)
      mappedDonations.sort((a: any, b: any) => 
        new Date(b.createdAt).getTime() - new Date(a.createdAt).getTime()
      );
      
      console.log('=== MAPPED DONATIONS ===');
      console.log(`Total: ${mappedDonations.length}`);
      if (mappedDonations.length > 0) {
        console.log('First mapped:', mappedDonations[0]);
      }
      
      setDonations(mappedDonations);
    } catch (error: any) {
      console.error('Failed to load donations:', error);
      Alert.alert('Error', 'Failed to load donation history');
    } finally {
      setLoading(false);
    }
  };

  const onRefresh = async () => {
    setRefreshing(true);
    await loadDonations();
    setRefreshing(false);
  };

  const handleDownloadReceipt = async (donationId: string) => {
    console.log('Download receipt clicked for donation:', donationId);
    
    try {
      console.log('Calling downloadReceiptByDonation API...');
      const blob = await ApiService.downloadReceiptByDonation(donationId);
      console.log('Receipt blob received:', blob.size, 'bytes');
      
      // For web platform, trigger download
      if (typeof window !== 'undefined' && window.document) {
        const url = URL.createObjectURL(blob);
        const a = document.createElement('a');
        a.href = url;
        a.download = `receipt_${donationId}.pdf`;
        document.body.appendChild(a);
        a.click();
        document.body.removeChild(a);
        URL.revokeObjectURL(url);
        console.log('Receipt download triggered');
        Alert.alert('Success', 'Receipt downloaded successfully');
      } else {
        // For mobile, show success message
        Alert.alert('Success', 'Receipt is ready for download');
      }
      
    } catch (error: any) {
      console.error('Download failed:', error);
      console.error('Error details:', error.message, error.stack);
      Alert.alert('Download Failed', error.message || 'Unable to download receipt. Please try again later.');
    }
  };

  if (loading)
    return (
      <View style={styles.center}>
        <ActivityIndicator color="#fa820b" size="large" />
      </View>
    );
  if (!hasToken) return <SignInContent onSignedIn={checkAuthAndLoad} />;

  const filteredDonations = donations.filter((donation) =>
    filter === "all" ? true : donation.cause.toLowerCase().includes(filter)
  );

  const renderDonation = ({ item }: { item: Donation }) => {
    // 🎨 COLOR LOGIC
    const isGau = item.cause.includes("Gau") || item.cause.includes("Anna");
    const accentColor = isGau ? "#fa820b" : "#3b82f6";
    const bgTint = isGau ? "#fff7ed" : "#eff6ff"; // Very light orange vs blue
    const borderColor = isGau ? "#fed7aa" : "#bfdbfe"; // Subtle border

    return (
      <View
        style={[
          styles.donationItem,
          { backgroundColor: bgTint, borderColor: borderColor },
        ]}
      >
        <View style={styles.contentContainer}>
          {/* Top Row: NGO Name + Amount */}
          <View style={styles.rowBetween}>
            <View style={{ flex: 1, marginRight: 12 }}>
              <Text style={styles.ngoName} numberOfLines={1}>
                {item.ngoName}
              </Text>
              <Text style={styles.donationDate}>{item.date}</Text>
            </View>
            <Text style={styles.amountText}>₹{item.amount}</Text>
          </View>

          {/* Middle Row: Cause/Remedy */}
          <View style={{ marginTop: 10 }}>
            <View style={[styles.causeBadge, { backgroundColor: accentColor }]}>
              <Text style={styles.causeText}>
                {item.remedy ? `${item.remedy} Remedy` : item.cause}
              </Text>
            </View>
          </View>

          {/* Recurring Badge - Show only if recurring */}
          {item.isRecurring && (
            <View style={{ marginTop: 8 }}>
              <View style={styles.recurringBadge}>
                <Ionicons name="repeat" size={12} color="#7c3aed" />
                <Text style={styles.recurringText}>
                  Recurring{item.nextPaymentDate ? ` • Next: ${item.nextPaymentDate}` : ''}
                </Text>
              </View>
            </View>
          )}

          {/* Beneficiary Badge - Show if donation is for a family member */}
          {item.familyMemberName && (
            <View style={{ marginTop: 8 }}>
              <View style={styles.beneficiaryBadge}>
                <Ionicons name="people" size={12} color="#7c3aed" />
                <Text style={styles.beneficiaryText}>
                  For {item.familyMemberName} ({item.familyMemberRelationship})
                </Text>
              </View>
            </View>
          )}

          {/* Bottom Row: 80G Badge + Download */}
          <View style={[styles.rowBetween, { marginTop: 12 }]}>
            <View style={styles.badge80g}>
              <Ionicons name="checkmark-circle" size={12} color="#166534" />
              <Text style={styles.badgeText}>80G Eligible</Text>
            </View>

            {item.status === 'completed' ? (
              <TouchableOpacity
                style={styles.downloadBtn}
                onPress={() => handleDownloadReceipt(item.id)}
              >
                <Ionicons
                  name="download-outline"
                  size={14}
                  color={accentColor}
                />
                <Text style={[styles.downloadText, { color: accentColor }]}>
                  Receipt
                </Text>
              </TouchableOpacity>
            ) : (
              <View style={styles.pendingBadge}>
                <Ionicons name="time-outline" size={12} color="#94a3b8" />
                <Text style={styles.pendingText}>
                  {item.status === 'pending' ? 'Pending' : item.status}
                </Text>
              </View>
            )}
          </View>
        </View>
      </View>
    );
  };

  return (
    <View style={styles.container}>
      <View style={styles.headerBlock}>
        <Text style={styles.title}>Your Seva History</Text>
        <Text style={styles.subtitle}>Track your impact & tax benefits</Text>
      </View>

      <View style={styles.filterRow}>
        {["all", "gau", "education"].map((f) => (
          <TouchableOpacity
            key={f}
            style={[styles.filterBtn, filter === f && styles.activeFilter]}
            onPress={() => setFilter(f as any)}
          >
            <Text
              style={[styles.filterText, filter === f && { color: "#fff" }]}
            >
              {f === "all" ? "All" : f === "gau" ? "Gau Seva" : "Education"}
            </Text>
          </TouchableOpacity>
        ))}
      </View>

      {filteredDonations.length > 0 ? (
        <FlatList
          data={filteredDonations}
          renderItem={renderDonation}
          keyExtractor={(item) => item.id}
          style={styles.donationsList}
          showsVerticalScrollIndicator={false}
          contentContainerStyle={{ paddingBottom: 20 }}
          refreshControl={
            <RefreshControl refreshing={refreshing} onRefresh={onRefresh} />
          }
        />
      ) : (
        <View style={styles.emptyState}>
          <Ionicons name="documents-outline" size={48} color="#ccc" />
          <Text style={styles.emptyText}>No donations found</Text>
        </View>
      )}

      <TouchableOpacity
        style={styles.exportBtn}
        onPress={() =>
          Alert.alert("Exporting...", "Statement sent to your email.")
        }
      >
        <LinearGradient
          colors={["#211b3b", "#4c1d95"]}
          start={{ x: 0, y: 0 }}
          end={{ x: 1, y: 0 }}
          style={{
            flexDirection: "row",
            alignItems: "center",
            paddingVertical: 14,
            paddingHorizontal: 24,
            borderRadius: 30,
          }}
        >
          <Ionicons
            name="mail-outline"
            size={20}
            color="#fff"
            style={{ marginRight: 8 }}
          />
          <Text style={styles.exportText}>Email 80G Statement</Text>
        </LinearGradient>
      </TouchableOpacity>
    </View>
  );
}

const styles = StyleSheet.create({
  container: {
    flex: 1,
    paddingHorizontal: 20,
    paddingTop: 60,
    backgroundColor: "#F1F5F9", // Slightly darker Grey-Blue page background
  },
  center: { flex: 1, justifyContent: "center", alignItems: "center" },

  headerBlock: { marginBottom: 20 },
  title: { fontSize: 24, fontWeight: "800", color: "#1a162e" },
  subtitle: { fontSize: 14, color: "#64748b", marginTop: 4 },

  filterRow: {
    flexDirection: "row",
    gap: 10,
    marginBottom: 20,
  },
  filterBtn: {
    paddingVertical: 8,
    paddingHorizontal: 16,
    backgroundColor: "#fff",
    borderRadius: 20,
    borderWidth: 1,
    borderColor: "#e2e8f0",
    alignItems: "center",
  },
  activeFilter: {
    backgroundColor: "#211b3b",
    borderColor: "#211b3b",
  },
  filterText: {
    fontSize: 13,
    fontWeight: "600",
    color: "#64748b",
    textTransform: "capitalize",
  },

  donationsList: { flex: 1 },

  // 🎨 CARD STYLES CHANGED HERE
  donationItem: {
    flexDirection: "row",
    borderRadius: 16,
    marginBottom: 14,
    borderWidth: 1, // Added border
    // Removed shadow for flatter, cleaner look or keep subtle
    shadowColor: "#000",
    shadowOffset: { width: 0, height: 2 },
    shadowOpacity: 0.05,
    shadowRadius: 4,
    elevation: 2,
  },
  contentContainer: {
    flex: 1,
    padding: 16,
  },
  rowBetween: {
    flexDirection: "row",
    justifyContent: "space-between",
    alignItems: "flex-start",
  },

  ngoName: { 
    fontSize: 16, 
    fontWeight: "700", 
    color: "#0f172a",
    marginBottom: 4,
  },
  donationCause: { fontSize: 17, fontWeight: "800" }, // Color set dynamically
  donationDate: { fontSize: 13, color: "#64748b", marginTop: 2 },
  amountText: { fontSize: 20, fontWeight: "800", color: "#0f172a" },

  causeBadge: {
    alignSelf: "flex-start",
    paddingHorizontal: 10,
    paddingVertical: 6,
    borderRadius: 8,
  },
  causeText: {
    fontSize: 12,
    fontWeight: "600",
    color: "#fff",
  },

  badge80g: {
    flexDirection: "row",
    alignItems: "center",
    backgroundColor: "#fff", // White badge on colored card
    paddingHorizontal: 8,
    paddingVertical: 4,
    borderRadius: 6,
    borderWidth: 1,
    borderColor: "#bbf7d0",
  },
  badgeNone: {
    backgroundColor: "rgba(255,255,255,0.6)",
    paddingHorizontal: 8,
    paddingVertical: 4,
    borderRadius: 6,
  },
  badgeText: {
    fontSize: 11,
    fontWeight: "700",
    color: "#166534",
    marginLeft: 4,
  },
  badgeTextNone: { fontSize: 11, fontWeight: "600", color: "#94a3b8" },

  downloadBtn: {
    flexDirection: "row",
    alignItems: "center",
    backgroundColor: "#fff",
    paddingHorizontal: 10,
    paddingVertical: 6,
    borderRadius: 20,
    borderWidth: 1,
    borderColor: "rgba(0,0,0,0.05)",
  },
  downloadText: { fontSize: 12, fontWeight: "600", marginLeft: 6 },

  pendingBadge: {
    flexDirection: "row",
    alignItems: "center",
    backgroundColor: "#f1f5f9",
    paddingHorizontal: 10,
    paddingVertical: 6,
    borderRadius: 20,
    borderWidth: 1,
    borderColor: "#e2e8f0",
  },
  pendingText: {
    fontSize: 12,
    fontWeight: "600",
    color: "#64748b",
    marginLeft: 4,
    textTransform: "capitalize",
  },

  recurringBadge: {
    flexDirection: "row",
    alignItems: "center",
    backgroundColor: "#f5f3ff",
    paddingHorizontal: 10,
    paddingVertical: 6,
    borderRadius: 8,
    borderWidth: 1,
    borderColor: "#ddd6fe",
    alignSelf: "flex-start",
  },
  recurringText: {
    fontSize: 11,
    fontWeight: "600",
    color: "#7c3aed",
    marginLeft: 4,
  },

  beneficiaryBadge: {
    flexDirection: "row",
    alignItems: "center",
    backgroundColor: "#f5f3ff",
    paddingHorizontal: 10,
    paddingVertical: 6,
    borderRadius: 8,
    borderWidth: 1,
    borderColor: "#ddd6fe",
    alignSelf: "flex-start",
  },
  beneficiaryText: {
    fontSize: 11,
    fontWeight: "600",
    color: "#7c3aed",
    marginLeft: 4,
  },

  emptyState: {
    flex: 1,
    justifyContent: "center",
    alignItems: "center",
    paddingBottom: 60,
  },
  emptyText: {
    fontSize: 18,
    fontWeight: "600",
    color: "#475569",
    marginTop: 12,
  },

  exportBtn: {
    position: "absolute",
    bottom: 30,
    alignSelf: "center",
    shadowColor: "#4c1d95",
    shadowOffset: { width: 0, height: 8 },
    shadowOpacity: 0.4,
    shadowRadius: 16,
    elevation: 8,
  },
  exportText: { color: "#fff", fontWeight: "700", fontSize: 15 },
});
