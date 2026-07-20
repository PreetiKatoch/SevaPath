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
import { useTranslation } from "react-i18next";

import ApiService from "../../services/api.service";
import { colors, radius, spacing } from "@/constants/sevapath-theme";
import GradientButton from "@/components/ui/GradientButton";
import GuestGate from "@/components/ui/GuestGate";

const SPROUT_IMAGE = require("@/assets/images/illustrations/seva-circle-sprout.png");
const SPROUT_ASPECT_RATIO = 1;

type Donation = {
  id: string;
  date: string;
  ngoName: string;
  cause: string;
  amount: number;
  receiptId?: string;
  createdAt: string;
  status: string;
  isRecurring: boolean;
  nextPaymentDate?: string;
  familyMemberName?: string;
  familyMemberRelationship?: string;
};

type FilterKey = "all" | "oneTime" | "monthly";

export default function HistoryScreen() {
  const { t } = useTranslation("donations");
  const [loading, setLoading] = useState(true);
  const [hasToken, setHasToken] = useState(false);
  const [donations, setDonations] = useState<Donation[]>([]);
  const [filter, setFilter] = useState<FilterKey>("all");
  const [refreshing, setRefreshing] = useState(false);

  useFocusEffect(
    useCallback(() => {
      checkAuthAndLoad();
      // eslint-disable-next-line react-hooks/exhaustive-deps
    }, [])
  );

  const checkAuthAndLoad = async () => {
    try {
      const token = await AsyncStorage.getItem("userToken");
      setHasToken(!!token);
      if (token) await loadDonations();
    } finally {
      setLoading(false);
    }
  };

  const loadDonations = async () => {
    try {
      setLoading(true);
      const data = await ApiService.getDonationHistory({ limit: 100 });
      const donationsArray = (data as any).donations || [];

      const mapped: Donation[] = donationsArray.map((donation: any) => {
        const ngoName = donation.ngo?.name || "Unknown NGO";
        let nextPaymentDate = null;
        if (donation.is_recurring && donation.next_payment_date) {
          nextPaymentDate = new Date(donation.next_payment_date).toLocaleDateString("en-US", {
            month: "short",
            day: "numeric",
            year: "numeric",
          });
        }

        return {
          id: donation.id,
          date: new Date(donation.created_at).toLocaleDateString("en-US", {
            month: "short",
            day: "numeric",
            year: "numeric",
          }),
          ngoName,
          cause: donation.ngo?.causes?.[0] || "General",
          amount: donation.amount,
          receiptId: donation.receipt_id,
          createdAt: donation.created_at,
          status: donation.status,
          isRecurring: donation.is_recurring || false,
          nextPaymentDate,
          familyMemberName: donation.family_member_name || null,
          familyMemberRelationship: donation.family_member_relationship || null,
        };
      });

      mapped.sort((a, b) => new Date(b.createdAt).getTime() - new Date(a.createdAt).getTime());
      setDonations(mapped);
    } catch (error: any) {
      console.error("Failed to load donations:", error);
      Alert.alert("Error", "Failed to load donation history");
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
    try {
      const blob = await ApiService.downloadReceiptByDonation(donationId);
      if (typeof window !== "undefined" && window.document) {
        const url = URL.createObjectURL(blob);
        const a = document.createElement("a");
        a.href = url;
        a.download = `receipt_${donationId}.pdf`;
        document.body.appendChild(a);
        a.click();
        document.body.removeChild(a);
        URL.revokeObjectURL(url);
        Alert.alert(t("downloadSuccessTitle"), t("downloadSuccessBody"));
      } else {
        Alert.alert(t("downloadSuccessTitle"), t("downloadSuccessBody"));
      }
    } catch (error: any) {
      console.error("Download failed:", error);
      Alert.alert(t("downloadFailedTitle"), error.message || t("downloadFailedTitle"));
    }
  };

  if (loading)
    return (
      <View style={styles.center}>
        <ActivityIndicator color={colors.saffron[600]} size="large" />
      </View>
    );
  if (!hasToken) {
    return (
      <GuestGate
        image={SPROUT_IMAGE}
        imageAspectRatio={SPROUT_ASPECT_RATIO}
        icon="hand-coin"
        title={t("guest.title")}
        description={t("guest.description")}
      />
    );
  }

  const filteredDonations = donations.filter((d) => {
    if (filter === "oneTime") return !d.isRecurring;
    if (filter === "monthly") return d.isRecurring;
    return true;
  });

  const renderDonation = ({ item }: { item: Donation }) => (
    <View style={styles.donationItem}>
      <View style={styles.rowBetween}>
        <View style={{ flex: 1, marginRight: spacing.md }}>
          <Text style={styles.ngoName} numberOfLines={1}>
            {item.ngoName}
          </Text>
          <Text style={styles.donationDate}>{item.date}</Text>
        </View>
        <Text style={styles.amountText}>₹{item.amount}</Text>
      </View>

      <View style={{ marginTop: spacing.sm }}>
        <View style={styles.causeBadge}>
          <Text style={styles.causeText}>{item.cause}</Text>
        </View>
      </View>

      {item.isRecurring && (
        <View style={styles.tagRow}>
          <Ionicons name="repeat" size={12} color={colors.purple[600]} />
          <Text style={styles.tagText}>
            {t("recurring")}
            {item.nextPaymentDate ? ` • ${t("nextPayment", { date: item.nextPaymentDate })}` : ""}
          </Text>
        </View>
      )}

      {item.familyMemberName && (
        <View style={styles.tagRow}>
          <Ionicons name="people" size={12} color={colors.purple[600]} />
          <Text style={styles.tagText}>
            {t("beneficiary", { name: item.familyMemberName, relationship: item.familyMemberRelationship })}
          </Text>
        </View>
      )}

      <View style={[styles.rowBetween, { marginTop: spacing.md }]}>
        <View style={styles.eligibleBadge}>
          <Ionicons name="checkmark-circle" size={12} color={colors.success} />
          <Text style={styles.eligibleText}>{t("eligible80G")}</Text>
        </View>

        {item.status === "completed" ? (
          <TouchableOpacity style={styles.downloadBtn} onPress={() => handleDownloadReceipt(item.id)}>
            <Ionicons name="download-outline" size={14} color={colors.purple[600]} />
            <Text style={styles.downloadText}>{t("receipt")}</Text>
          </TouchableOpacity>
        ) : (
          <View style={styles.pendingBadge}>
            <Ionicons name="time-outline" size={12} color={colors.ink[500]} />
            <Text style={styles.pendingText}>{item.status === "pending" ? t("pending") : item.status}</Text>
          </View>
        )}
      </View>
    </View>
  );

  return (
    <View style={styles.container}>
      <View style={styles.headerBlock}>
        <Text style={styles.title}>{t("title")}</Text>
        <Text style={styles.subtitle}>{t("subtitle")}</Text>
      </View>

      <View style={styles.filterRow}>
        {(["all", "oneTime", "monthly"] as FilterKey[]).map((f) => (
          <TouchableOpacity
            key={f}
            style={[styles.filterBtn, filter === f && styles.activeFilter]}
            onPress={() => setFilter(f)}
          >
            <Text style={[styles.filterText, filter === f && styles.activeFilterText]}>
              {t(`filters.${f}`)}
            </Text>
          </TouchableOpacity>
        ))}
      </View>

      {filteredDonations.length > 0 ? (
        <FlatList
          data={filteredDonations}
          renderItem={renderDonation}
          keyExtractor={(item) => item.id}
          style={styles.list}
          contentContainerStyle={{ paddingBottom: spacing.xxxl }}
          refreshControl={<RefreshControl refreshing={refreshing} onRefresh={onRefresh} />}
        />
      ) : (
        <View style={styles.emptyState}>
          <Ionicons name="documents-outline" size={44} color={colors.ink[300]} />
          <Text style={styles.emptyText}>{t("empty")}</Text>
        </View>
      )}

      <GradientButton
        label={t("emailStatement")}
        variant="dark"
        onPress={() => Alert.alert("Exporting...", "Statement sent to your email.")}
        style={styles.exportBtn}
      />
    </View>
  );
}

const styles = StyleSheet.create({
  container: { flex: 1, paddingHorizontal: spacing.lg, paddingTop: 60, backgroundColor: colors.cream },
  center: { flex: 1, justifyContent: "center", alignItems: "center" },

  headerBlock: { marginBottom: spacing.lg },
  title: { fontSize: 24, fontWeight: "800", color: colors.ink[900] },
  subtitle: { fontSize: 14, color: colors.ink[500], marginTop: 4 },

  filterRow: { flexDirection: "row", gap: spacing.sm, marginBottom: spacing.lg },
  filterBtn: {
    paddingVertical: spacing.sm,
    paddingHorizontal: spacing.md,
    backgroundColor: colors.surface,
    borderRadius: radius.pill,
    borderWidth: 1,
    borderColor: colors.border,
  },
  activeFilter: { backgroundColor: colors.indigo[700], borderColor: colors.indigo[700] },
  filterText: { fontSize: 13, fontWeight: "600", color: colors.ink[500] },
  activeFilterText: { color: colors.white },

  list: { flex: 1 },

  donationItem: {
    borderRadius: radius.lg,
    marginBottom: spacing.md,
    borderWidth: 1,
    borderColor: colors.border,
    backgroundColor: colors.surface,
    padding: spacing.lg,
  },
  rowBetween: { flexDirection: "row", justifyContent: "space-between", alignItems: "flex-start" },

  ngoName: { fontSize: 16, fontWeight: "700", color: colors.ink[900], marginBottom: 4 },
  donationDate: { fontSize: 13, color: colors.ink[500], marginTop: 2 },
  amountText: { fontSize: 20, fontWeight: "800", color: colors.ink[900] },

  causeBadge: { alignSelf: "flex-start", paddingHorizontal: spacing.sm + 2, paddingVertical: spacing.xs, borderRadius: radius.sm, backgroundColor: colors.purple[600] },
  causeText: { fontSize: 12, fontWeight: "600", color: colors.white },

  tagRow: {
    flexDirection: "row",
    alignItems: "center",
    backgroundColor: colors.purple[100],
    paddingHorizontal: spacing.sm + 2,
    paddingVertical: spacing.xs,
    borderRadius: radius.sm,
    alignSelf: "flex-start",
    marginTop: spacing.sm,
  },
  tagText: { fontSize: 11, fontWeight: "600", color: colors.purple[700], marginLeft: 4 },

  eligibleBadge: {
    flexDirection: "row",
    alignItems: "center",
    backgroundColor: colors.emerald[100],
    paddingHorizontal: spacing.sm,
    paddingVertical: spacing.xs,
    borderRadius: radius.sm,
  },
  eligibleText: { fontSize: 11, fontWeight: "700", color: colors.success, marginLeft: 4 },

  downloadBtn: {
    flexDirection: "row",
    alignItems: "center",
    backgroundColor: colors.surfaceMuted,
    paddingHorizontal: spacing.sm + 2,
    paddingVertical: spacing.xs,
    borderRadius: radius.pill,
  },
  downloadText: { fontSize: 12, fontWeight: "600", marginLeft: 6, color: colors.purple[600] },

  pendingBadge: {
    flexDirection: "row",
    alignItems: "center",
    backgroundColor: colors.surfaceMuted,
    paddingHorizontal: spacing.sm + 2,
    paddingVertical: spacing.xs,
    borderRadius: radius.pill,
  },
  pendingText: { fontSize: 12, fontWeight: "600", color: colors.ink[500], marginLeft: 4, textTransform: "capitalize" },

  emptyState: { flex: 1, justifyContent: "center", alignItems: "center", paddingBottom: 60 },
  emptyText: { fontSize: 16, fontWeight: "600", color: colors.ink[500], marginTop: spacing.md },

  exportBtn: {
    position: "absolute",
    bottom: 24,
    alignSelf: "center",
  },
});
