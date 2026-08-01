import { MaterialCommunityIcons } from "@expo/vector-icons";
import { LinearGradient } from "expo-linear-gradient";
import { useLocalSearchParams, useRouter } from "expo-router";
import React, { useEffect, useState } from "react";
import {
  ActivityIndicator,
  Alert,
  RefreshControl,
  ScrollView,
  StyleSheet,
  Text,
  TouchableOpacity,
  View,
  Modal,
} from "react-native";
import { useTranslation } from "react-i18next";
import ApiService from "../services/api.service";
import { goBack } from "@/utils/navigation";

interface FamilyMemberDetail {
  id: string;
  name: string;
  relationship_type: string;
  birth_date: string;
  birth_time: string;
  birth_place: string;
  birth_latitude?: number;
  birth_longitude?: number;
  current_mahadasha?: string;
  current_antardasha?: string;
  mahadasha_start_date?: string;
  mahadasha_end_date?: string;
  antardasha_start_date?: string;
  antardasha_end_date?: string;
  dasha_last_calculated?: string;
  created_at: string;
  updated_at: string;
}

interface DonationSummary {
  total_donations: number;
  total_amount: number;
  recent_donations: Array<{
    id: string;
    amount: number;
    ngo_name: string;
    date: string;
  }>;
}

export default function FamilyMemberDetailScreen() {
  const router = useRouter();
  const { t } = useTranslation("family");
  const params = useLocalSearchParams();
  const { id } = params as { id: string };

  const [familyMember, setFamilyMember] = useState<FamilyMemberDetail | null>(null);
  const [donationSummary, setDonationSummary] = useState<DonationSummary | null>(null);
  const [loading, setLoading] = useState(true);
  const [refreshing, setRefreshing] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [showDeleteModal, setShowDeleteModal] = useState(false);
  const [deleting, setDeleting] = useState(false);

  useEffect(() => {
    if (id) {
      loadFamilyMemberDetails();
    }
  }, [id]);

  const loadFamilyMemberDetails = async () => {
    try {
      setError(null);
      const [memberData, donationData] = await Promise.all([
        ApiService.getFamilyMemberById(id),
        loadDonationSummary(),
      ]);
      setFamilyMember(memberData as FamilyMemberDetail);
    } catch (err: any) {
      console.error("Failed to load family member:", err);
      setError(err.message || t("detail.loadFailedBody"));
    } finally {
      setLoading(false);
    }
  };

  const loadDonationSummary = async () => {
    try {
      const response: any = await ApiService.getDonationHistory({
        family_member_id: id,
        limit: 3,
      });
      
      const donations = response.donations || [];
      const totalAmount = donations.reduce((sum: number, d: any) => sum + d.amount, 0);
      
      setDonationSummary({
        total_donations: donations.length,
        total_amount: totalAmount,
        recent_donations: donations.slice(0, 3).map((d: any) => ({
          id: d.id,
          amount: d.amount,
          ngo_name: d.ngo_name || "Unknown NGO",
          date: d.created_at,
        })),
      });
    } catch (err) {
      console.error("Failed to load donation summary:", err);
      // Don't fail the whole screen if donations fail
      setDonationSummary({
        total_donations: 0,
        total_amount: 0,
        recent_donations: [],
      });
    }
  };

  const handleRefresh = async () => {
    setRefreshing(true);
    await loadFamilyMemberDetails();
    setRefreshing(false);
  };

  const handleEdit = () => {
    router.push(`/family-member-form?id=${id}&mode=edit`);
  };

  const handleDelete = () => {
    setShowDeleteModal(true);
  };

  const confirmDelete = async () => {
    try {
      setDeleting(true);
      await ApiService.deleteFamilyMember(id);
      setShowDeleteModal(false);
      Alert.alert(
        t("detail.deleteSuccessTitle"),
        t("detail.deleteSuccessBody"),
        [
          {
            text: "OK",
            onPress: () => goBack(router),
          },
        ]
      );
    } catch (err: any) {
      console.error("Failed to delete family member:", err);
      Alert.alert(t("detail.errorTitle"), err.message || t("detail.deleteFailedBody"));
    } finally {
      setDeleting(false);
    }
  };

  const handleViewRemedies = () => {
    router.push(`/remedy-recommendations?familyMemberId=${id}`);
  };

  const handleMakeDonation = () => {
    router.push(`/donate?familyMemberId=${id}`);
  };

  const formatDate = (dateString: string) => {
    try {
      const date = new Date(dateString);
      return date.toLocaleDateString("en-IN", {
        day: "numeric",
        month: "short",
        year: "numeric",
      });
    } catch {
      return dateString;
    }
  };

  const formatTime = (timeString: string) => {
    try {
      // Handle HH:MM:SS format
      const [hours, minutes] = timeString.split(":");
      const hour = parseInt(hours);
      const ampm = hour >= 12 ? "PM" : "AM";
      const displayHour = hour % 12 || 12;
      return `${displayHour}:${minutes} ${ampm}`;
    } catch {
      return timeString;
    }
  };

  const getRelationshipIcon = (relationship: string) => {
    const icons: { [key: string]: string } = {
      Child: "human-child",
      Spouse: "heart",
      Parent: "human-male-female",
      Sibling: "account-group",
      Grandparent: "account-supervisor",
      Grandchild: "baby-face",
      Other: "account",
    };
    return icons[relationship] || "account";
  };

  const renderErrorState = () => (
    <View style={styles.centerContainer}>
      <View style={styles.errorIconCircle}>
        <MaterialCommunityIcons name="alert-circle" size={64} color="#ef4444" />
      </View>
      <Text style={styles.errorTitle}>{t("list.loadFailedTitle")}</Text>
      <Text style={styles.errorText}>{error}</Text>
      <TouchableOpacity
        style={styles.retryButton}
        onPress={() => {
          setLoading(true);
          loadFamilyMemberDetails();
        }}
      >
        <Text style={styles.retryButtonText}>{t("list.tryAgain")}</Text>
      </TouchableOpacity>
    </View>
  );

  const renderDeleteModal = () => (
    <Modal
      visible={showDeleteModal}
      transparent
      animationType="fade"
      onRequestClose={() => setShowDeleteModal(false)}
    >
      <View style={styles.modalOverlay}>
        <View style={styles.modalContent}>
          <View style={styles.modalIconContainer}>
            <MaterialCommunityIcons
              name="alert-circle"
              size={48}
              color="#ef4444"
            />
          </View>
          <Text style={styles.modalTitle}>{t("detail.deleteConfirmTitle")}</Text>
          <Text style={styles.modalText}>
            {t("detail.deleteConfirmBody", { name: familyMember?.name })}
          </Text>
          <View style={styles.modalButtons}>
            <TouchableOpacity
              style={styles.modalButtonCancel}
              onPress={() => setShowDeleteModal(false)}
              disabled={deleting}
            >
              <Text style={styles.modalButtonCancelText}>{t("detail.cancel")}</Text>
            </TouchableOpacity>
            <TouchableOpacity
              style={styles.modalButtonDelete}
              onPress={confirmDelete}
              disabled={deleting}
            >
              {deleting ? (
                <ActivityIndicator color="#fff" size="small" />
              ) : (
                <Text style={styles.modalButtonDeleteText}>{t("detail.delete")}</Text>
              )}
            </TouchableOpacity>
          </View>
        </View>
      </View>
    </Modal>
  );

  if (loading) {
    return (
      <LinearGradient colors={["#1a162e", "#2a2250"]} style={{ flex: 1 }}>
        <View style={styles.container}>
          <View style={styles.header}>
            <TouchableOpacity
              style={styles.backButton}
              onPress={() => goBack(router)}
            >
              <MaterialCommunityIcons name="arrow-left" size={24} color="#fff" />
            </TouchableOpacity>
            <Text style={styles.headerTitle}>{t("detail.headerTitle")}</Text>
            <View style={{ width: 40 }} />
          </View>
          <View style={styles.centerContainer}>
            <ActivityIndicator size="large" color="#fa820b" />
            <Text style={styles.loadingText}>{t("detail.loadingText")}</Text>
          </View>
        </View>
      </LinearGradient>
    );
  }

  if (error || !familyMember) {
    return (
      <LinearGradient colors={["#1a162e", "#2a2250"]} style={{ flex: 1 }}>
        <View style={styles.container}>
          <View style={styles.header}>
            <TouchableOpacity
              style={styles.backButton}
              onPress={() => goBack(router)}
            >
              <MaterialCommunityIcons name="arrow-left" size={24} color="#fff" />
            </TouchableOpacity>
            <Text style={styles.headerTitle}>{t("detail.headerTitle")}</Text>
            <View style={{ width: 40 }} />
          </View>
          {renderErrorState()}
        </View>
      </LinearGradient>
    );
  }

  return (
    <LinearGradient colors={["#1a162e", "#2a2250"]} style={{ flex: 1 }}>
      <View style={styles.container}>
        {/* Header */}
        <View style={styles.header}>
          <TouchableOpacity
            style={styles.backButton}
            onPress={() => goBack(router)}
          >
            <MaterialCommunityIcons name="arrow-left" size={24} color="#fff" />
          </TouchableOpacity>
          <Text style={styles.headerTitle}>{t("detail.headerTitle")}</Text>
          <View style={styles.headerActions}>
            <TouchableOpacity
              style={styles.headerActionButton}
              onPress={handleEdit}
            >
              <MaterialCommunityIcons name="pencil" size={20} color="#fff" />
            </TouchableOpacity>
            <TouchableOpacity
              style={[styles.headerActionButton, { marginLeft: 8 }]}
              onPress={handleDelete}
            >
              <MaterialCommunityIcons name="delete" size={20} color="#fff" />
            </TouchableOpacity>
          </View>
        </View>

        {/* Content */}
        <ScrollView
          style={styles.scrollView}
          contentContainerStyle={styles.scrollContent}
          refreshControl={
            <RefreshControl
              refreshing={refreshing}
              onRefresh={handleRefresh}
              tintColor="#fa820b"
              colors={["#fa820b"]}
            />
          }
        >
          {/* Profile Card */}
          <View style={styles.profileCard}>
            <View style={styles.profileIconContainer}>
              <MaterialCommunityIcons
                name={getRelationshipIcon(familyMember.relationship_type) as any}
                size={48}
                color="#fa820b"
              />
            </View>
            <Text style={styles.profileName}>{familyMember.name}</Text>
            <Text style={styles.profileRelationship}>
              {t(`relationships.${familyMember.relationship_type}`, { defaultValue: familyMember.relationship_type })}
            </Text>
          </View>

          {/* Birth Details Card */}
          <View style={styles.card}>
            <View style={styles.cardHeader}>
              <MaterialCommunityIcons
                name="cake-variant"
                size={20}
                color="#fa820b"
              />
              <Text style={styles.cardTitle}>{t("detail.birthDetailsTitle")}</Text>
            </View>
            <View style={styles.detailRow}>
              <Text style={styles.detailLabel}>{t("detail.dateOfBirth")}</Text>
              <Text style={styles.detailValue}>
                {formatDate(familyMember.birth_date)}
              </Text>
            </View>
            <View style={styles.detailRow}>
              <Text style={styles.detailLabel}>{t("detail.timeOfBirth")}</Text>
              <Text style={styles.detailValue}>
                {formatTime(familyMember.birth_time)}
              </Text>
            </View>
            <View style={styles.detailRow}>
              <Text style={styles.detailLabel}>{t("detail.placeOfBirth")}</Text>
              <Text style={styles.detailValue}>{familyMember.birth_place}</Text>
            </View>
          </View>

          {/* Dasha Periods Card */}
          {familyMember.current_mahadasha && (
            <View style={styles.card}>
              <View style={styles.cardHeader}>
                <MaterialCommunityIcons
                  name="star-circle"
                  size={20}
                  color="#7c3aed"
                />
                <Text style={styles.cardTitle}>{t("detail.dashaPeriodsTitle")}</Text>
              </View>
              <View style={styles.dashaCard}>
                <Text style={styles.dashaLabel}>{t("detail.mahadasha")}</Text>
                <Text style={styles.dashaValue}>
                  {familyMember.current_mahadasha}
                </Text>
                {familyMember.mahadasha_start_date &&
                  familyMember.mahadasha_end_date && (
                    <Text style={styles.dashaPeriod}>
                      {formatDate(familyMember.mahadasha_start_date)} -{" "}
                      {formatDate(familyMember.mahadasha_end_date)}
                    </Text>
                  )}
              </View>
              {familyMember.current_antardasha && (
                <View style={[styles.dashaCard, { marginTop: 12 }]}>
                  <Text style={styles.dashaLabel}>{t("detail.antardasha")}</Text>
                  <Text style={styles.dashaValue}>
                    {familyMember.current_antardasha}
                  </Text>
                  {familyMember.antardasha_start_date &&
                    familyMember.antardasha_end_date && (
                      <Text style={styles.dashaPeriod}>
                        {formatDate(familyMember.antardasha_start_date)} -{" "}
                        {formatDate(familyMember.antardasha_end_date)}
                      </Text>
                    )}
                </View>
              )}
            </View>
          )}

          {/* Donation Summary Card */}
          {donationSummary && (
            <View style={styles.card}>
              <View style={styles.cardHeader}>
                <MaterialCommunityIcons
                  name="hand-heart"
                  size={20}
                  color="#10b981"
                />
                <Text style={styles.cardTitle}>{t("detail.donationSummaryTitle")}</Text>
              </View>
              <View style={styles.donationStats}>
                <View style={styles.donationStat}>
                  <Text style={styles.donationStatValue}>
                    {donationSummary.total_donations}
                  </Text>
                  <Text style={styles.donationStatLabel}>{t("detail.totalDonations")}</Text>
                </View>
                <View style={styles.donationStatDivider} />
                <View style={styles.donationStat}>
                  <Text style={styles.donationStatValue}>
                    ₹{donationSummary.total_amount.toLocaleString("en-IN")}
                  </Text>
                  <Text style={styles.donationStatLabel}>{t("detail.totalAmount")}</Text>
                </View>
              </View>
              {donationSummary.recent_donations.length > 0 && (
                <>
                  <View style={styles.recentDonationsHeader}>
                    <Text style={styles.recentDonationsTitle}>
                      {t("detail.recentDonations")}
                    </Text>
                  </View>
                  {donationSummary.recent_donations.map((donation) => (
                    <View key={donation.id} style={styles.donationItem}>
                      <View style={styles.donationItemLeft}>
                        <Text style={styles.donationItemNGO}>
                          {donation.ngo_name}
                        </Text>
                        <Text style={styles.donationItemDate}>
                          {formatDate(donation.date)}
                        </Text>
                      </View>
                      <Text style={styles.donationItemAmount}>
                        ₹{donation.amount.toLocaleString("en-IN")}
                      </Text>
                    </View>
                  ))}
                </>
              )}
            </View>
          )}

          {/* Action Buttons */}
          <View style={styles.actionButtons}>
            <TouchableOpacity
              style={styles.actionButtonPrimary}
              onPress={handleViewRemedies}
            >
              <LinearGradient
                colors={["#7c3aed", "#6d28d9"]}
                style={styles.actionButtonGradient}
              >
                <MaterialCommunityIcons
                  name="star-circle"
                  size={20}
                  color="#fff"
                />
                <Text style={styles.actionButtonPrimaryText}>
                  {t("detail.viewRemedies")}
                </Text>
              </LinearGradient>
            </TouchableOpacity>

            <TouchableOpacity
              style={styles.actionButtonSecondary}
              onPress={handleMakeDonation}
            >
              <LinearGradient
                colors={["#fa820b", "#e67e22"]}
                style={styles.actionButtonGradient}
              >
                <MaterialCommunityIcons
                  name="hand-heart"
                  size={20}
                  color="#fff"
                />
                <Text style={styles.actionButtonSecondaryText}>
                  {t("detail.makeDonation")}
                </Text>
              </LinearGradient>
            </TouchableOpacity>
          </View>
        </ScrollView>

        {/* Delete Confirmation Modal */}
        {renderDeleteModal()}
      </View>
    </LinearGradient>
  );
}

const styles = StyleSheet.create({
  container: {
    flex: 1,
  },
  header: {
    flexDirection: "row",
    alignItems: "center",
    justifyContent: "space-between",
    paddingHorizontal: 16,
    paddingTop: 48,
    paddingBottom: 16,
  },
  backButton: {
    width: 40,
    height: 40,
    borderRadius: 20,
    backgroundColor: "rgba(255, 255, 255, 0.1)",
    alignItems: "center",
    justifyContent: "center",
  },
  headerTitle: {
    fontSize: 20,
    fontWeight: "700",
    color: "#fff",
  },
  headerActions: {
    flexDirection: "row",
  },
  headerActionButton: {
    width: 40,
    height: 40,
    borderRadius: 20,
    backgroundColor: "rgba(255, 255, 255, 0.1)",
    alignItems: "center",
    justifyContent: "center",
  },
  scrollView: {
    flex: 1,
  },
  scrollContent: {
    padding: 16,
    paddingBottom: 32,
  },
  centerContainer: {
    flex: 1,
    justifyContent: "center",
    alignItems: "center",
    paddingHorizontal: 40,
  },
  loadingText: {
    marginTop: 16,
    fontSize: 16,
    color: "#d1d5db",
  },
  errorIconCircle: {
    width: 120,
    height: 120,
    borderRadius: 60,
    backgroundColor: "rgba(239, 68, 68, 0.1)",
    alignItems: "center",
    justifyContent: "center",
    marginBottom: 24,
  },
  errorTitle: {
    fontSize: 24,
    fontWeight: "700",
    color: "#fff",
    marginBottom: 12,
    textAlign: "center",
  },
  errorText: {
    fontSize: 16,
    color: "#9ca3af",
    textAlign: "center",
    lineHeight: 24,
    marginBottom: 32,
  },
  retryButton: {
    backgroundColor: "rgba(255, 255, 255, 0.1)",
    paddingVertical: 12,
    paddingHorizontal: 32,
    borderRadius: 12,
    borderWidth: 1,
    borderColor: "rgba(255, 255, 255, 0.2)",
  },
  retryButtonText: {
    fontSize: 16,
    fontWeight: "600",
    color: "#fff",
  },
  profileCard: {
    backgroundColor: "rgba(255, 255, 255, 0.95)",
    borderRadius: 20,
    padding: 24,
    alignItems: "center",
    marginBottom: 16,
    shadowColor: "#000",
    shadowOffset: { width: 0, height: 2 },
    shadowOpacity: 0.1,
    shadowRadius: 4,
    elevation: 3,
  },
  profileIconContainer: {
    width: 96,
    height: 96,
    borderRadius: 48,
    backgroundColor: "#fff8e1",
    alignItems: "center",
    justifyContent: "center",
    marginBottom: 16,
  },
  profileName: {
    fontSize: 24,
    fontWeight: "800",
    color: "#1f2937",
    marginBottom: 4,
  },
  profileRelationship: {
    fontSize: 16,
    color: "#6b7280",
    fontWeight: "500",
  },
  card: {
    backgroundColor: "rgba(255, 255, 255, 0.95)",
    borderRadius: 16,
    padding: 20,
    marginBottom: 16,
    shadowColor: "#000",
    shadowOffset: { width: 0, height: 2 },
    shadowOpacity: 0.1,
    shadowRadius: 4,
    elevation: 3,
  },
  cardHeader: {
    flexDirection: "row",
    alignItems: "center",
    marginBottom: 16,
    paddingBottom: 12,
    borderBottomWidth: 1,
    borderBottomColor: "#f3f4f6",
  },
  cardTitle: {
    fontSize: 16,
    fontWeight: "700",
    color: "#1f2937",
    marginLeft: 8,
  },
  detailRow: {
    flexDirection: "row",
    justifyContent: "space-between",
    alignItems: "center",
    paddingVertical: 12,
    borderBottomWidth: 1,
    borderBottomColor: "#f9fafb",
  },
  detailLabel: {
    fontSize: 14,
    color: "#6b7280",
    fontWeight: "500",
  },
  detailValue: {
    fontSize: 14,
    color: "#1f2937",
    fontWeight: "600",
  },
  dashaCard: {
    backgroundColor: "#f5f3ff",
    borderRadius: 12,
    padding: 16,
  },
  dashaLabel: {
    fontSize: 12,
    color: "#7c3aed",
    fontWeight: "600",
    textTransform: "uppercase",
    letterSpacing: 0.5,
    marginBottom: 4,
  },
  dashaValue: {
    fontSize: 20,
    fontWeight: "800",
    color: "#5b21b6",
    marginBottom: 4,
  },
  dashaPeriod: {
    fontSize: 12,
    color: "#7c3aed",
  },
  donationStats: {
    flexDirection: "row",
    alignItems: "center",
    marginBottom: 16,
  },
  donationStat: {
    flex: 1,
    alignItems: "center",
  },
  donationStatValue: {
    fontSize: 24,
    fontWeight: "800",
    color: "#10b981",
    marginBottom: 4,
  },
  donationStatLabel: {
    fontSize: 12,
    color: "#6b7280",
    textAlign: "center",
  },
  donationStatDivider: {
    width: 1,
    height: 40,
    backgroundColor: "#e5e7eb",
  },
  recentDonationsHeader: {
    marginBottom: 12,
  },
  recentDonationsTitle: {
    fontSize: 14,
    fontWeight: "700",
    color: "#1f2937",
    textTransform: "uppercase",
    letterSpacing: 0.5,
  },
  donationItem: {
    flexDirection: "row",
    justifyContent: "space-between",
    alignItems: "center",
    paddingVertical: 12,
    borderBottomWidth: 1,
    borderBottomColor: "#f9fafb",
  },
  donationItemLeft: {
    flex: 1,
  },
  donationItemNGO: {
    fontSize: 14,
    fontWeight: "600",
    color: "#1f2937",
    marginBottom: 2,
  },
  donationItemDate: {
    fontSize: 12,
    color: "#9ca3af",
  },
  donationItemAmount: {
    fontSize: 16,
    fontWeight: "700",
    color: "#10b981",
  },
  actionButtons: {
    marginTop: 8,
    gap: 12,
  },
  actionButtonPrimary: {
    borderRadius: 16,
    overflow: "hidden",
    shadowColor: "#7c3aed",
    shadowOffset: { width: 0, height: 4 },
    shadowOpacity: 0.3,
    shadowRadius: 8,
    elevation: 8,
  },
  actionButtonSecondary: {
    borderRadius: 16,
    overflow: "hidden",
    shadowColor: "#fa820b",
    shadowOffset: { width: 0, height: 4 },
    shadowOpacity: 0.3,
    shadowRadius: 8,
    elevation: 8,
  },
  actionButtonGradient: {
    flexDirection: "row",
    alignItems: "center",
    justifyContent: "center",
    paddingVertical: 16,
    paddingHorizontal: 24,
    gap: 8,
  },
  actionButtonPrimaryText: {
    fontSize: 16,
    fontWeight: "700",
    color: "#fff",
  },
  actionButtonSecondaryText: {
    fontSize: 16,
    fontWeight: "700",
    color: "#fff",
  },
  modalOverlay: {
    flex: 1,
    backgroundColor: "rgba(0, 0, 0, 0.7)",
    justifyContent: "center",
    alignItems: "center",
    padding: 20,
  },
  modalContent: {
    backgroundColor: "#fff",
    borderRadius: 20,
    padding: 24,
    width: "100%",
    maxWidth: 400,
    alignItems: "center",
  },
  modalIconContainer: {
    width: 80,
    height: 80,
    borderRadius: 40,
    backgroundColor: "#fee2e2",
    alignItems: "center",
    justifyContent: "center",
    marginBottom: 16,
  },
  modalTitle: {
    fontSize: 20,
    fontWeight: "800",
    color: "#1f2937",
    marginBottom: 12,
    textAlign: "center",
  },
  modalText: {
    fontSize: 14,
    color: "#6b7280",
    textAlign: "center",
    lineHeight: 20,
    marginBottom: 24,
  },
  modalButtons: {
    flexDirection: "row",
    width: "100%",
    gap: 12,
  },
  modalButtonCancel: {
    flex: 1,
    backgroundColor: "#f3f4f6",
    paddingVertical: 12,
    borderRadius: 12,
    alignItems: "center",
  },
  modalButtonCancelText: {
    fontSize: 16,
    fontWeight: "600",
    color: "#374151",
  },
  modalButtonDelete: {
    flex: 1,
    backgroundColor: "#ef4444",
    paddingVertical: 12,
    borderRadius: 12,
    alignItems: "center",
  },
  modalButtonDeleteText: {
    fontSize: 16,
    fontWeight: "700",
    color: "#fff",
  },
});
