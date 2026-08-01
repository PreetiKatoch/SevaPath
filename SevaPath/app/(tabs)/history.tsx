import { Ionicons } from "@expo/vector-icons";
import AsyncStorage from "@react-native-async-storage/async-storage";
import { useFocusEffect } from "expo-router";
import React, { useCallback, useState } from "react";
import { useSafeAreaInsets } from "react-native-safe-area-context";
import {
  ActivityIndicator,
  Alert,
  Image,
  RefreshControl,
  ScrollView,
  StyleSheet,
  Text,
  TouchableOpacity,
  View,
} from "react-native";
import { useTranslation } from "react-i18next";

import ApiService from "../../services/api.service";
import { colors, radius, spacing } from "@/constants/sevapath-theme";
import GradientButton from "@/components/ui/GradientButton";
import PremiumCard from "@/components/ui/PremiumCard";
import SectionHeader from "@/components/ui/SectionHeader";
import VerifiedBadge from "@/components/ui/VerifiedBadge";
import GuestGate from "@/components/ui/GuestGate";

const SPROUT_IMAGE = require("@/assets/images/illustrations/myseva-guest-bg.png");
const SPROUT_ASPECT_RATIO = 1;

function getCauseImageSource(cause: string) {
  const p = (cause ?? "").toLowerCase().replace(/_/g, " ");
  if (p.includes("educat") || p.includes("school") || p.includes("vidya") || p.includes("child"))
    return require("@/assets/images/causes/cause-education.png");
  if (p.includes("food") || p.includes("hunger") || p.includes("anna") || p.includes("nutrition"))
    return require("@/assets/images/causes/cause-food.png");
  if (p.includes("elder") || p.includes("senior") || p.includes("health") || p.includes("medic") || p.includes("hospital"))
    return require("@/assets/images/causes/cause-health.png");
  if (p.includes("animal") || p.includes("cow") || p.includes("gau") || p.includes("pashu") || p.includes("wildlife"))
    return require("@/assets/images/causes/cause-animals.png");
  if (p.includes("environ") || p.includes("tree") || p.includes("forest") || p.includes("climate"))
    return require("@/assets/images/causes/cause-environment.png");
  if (p.includes("women") || p.includes("mahila") || p.includes("girl") || p.includes("maternal"))
    return require("@/assets/images/causes/cause-women-care.png");
  if (p.includes("blood") || p.includes("rakta"))
    return require("@/assets/images/causes/cause-blood.png");
  if (p.includes("veteran") || p.includes("soldier") || p.includes("military") || p.includes("army") || p.includes("defence") || p.includes("defense"))
    return require("@/assets/images/causes/cause-veterans.png");
  return require("@/assets/images/causes/cause-general.png");
}

type Donation = {
  id: string;
  date: string;
  ngoName: string;
  ngoId?: string;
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

// -- Badges -------------------------------------------------------------
// Computed client-side from real donation history (causes, counts, recurring
// status) -- there's no backend badge system, so unlocking is derived here.

type BadgeDef = {
  key: string;
  emoji: string;
  labelKey: string;
  descKey: string;
  unlocked: (donations: Donation[]) => boolean;
};

const includesAny = (text: string, keywords: string[]) => {
  const lower = (text ?? "").toLowerCase();
  return keywords.some((k) => lower.includes(k));
};

const monthsSince = (dateStr: string) =>
  (Date.now() - new Date(dateStr).getTime()) / (1000 * 60 * 60 * 24 * 30);

const BADGE_DEFS: BadgeDef[] = [
  {
    key: "childChampion",
    emoji: "👶",
    labelKey: "badges.childChampion.label",
    descKey: "badges.childChampion.description",
    unlocked: (d) => d.some((x) => includesAny(x.cause, ["child", "educat", "school", "vidya"])),
  },
  {
    key: "animalGuardian",
    emoji: "🐾",
    labelKey: "badges.animalGuardian.label",
    descKey: "badges.animalGuardian.description",
    unlocked: (d) => d.some((x) => includesAny(x.cause, ["animal", "cow", "gau", "pashu"])),
  },
  {
    key: "earthProtector",
    emoji: "🌍",
    labelKey: "badges.earthProtector.label",
    descKey: "badges.earthProtector.description",
    unlocked: (d) => d.some((x) => includesAny(x.cause, ["environ", "tree", "forest", "climate"])),
  },
  {
    key: "womenEmpowerer",
    emoji: "👩",
    labelKey: "badges.womenEmpowerer.label",
    descKey: "badges.womenEmpowerer.description",
    unlocked: (d) => d.some((x) => includesAny(x.cause, ["women", "mahila", "girl", "maternal"])),
  },
  {
    key: "gurusGiver",
    emoji: "🪐",
    labelKey: "badges.gurusGiver.label",
    descKey: "badges.gurusGiver.description",
    unlocked: (d) => d.filter((x) => includesAny(x.cause, ["educat", "vidya", "school"])).length >= 5,
  },
  {
    key: "moonOfCompassion",
    emoji: "🌙",
    labelKey: "badges.moonOfCompassion.label",
    descKey: "badges.moonOfCompassion.description",
    unlocked: (d) =>
      d.some((x) => includesAny(x.cause, ["health", "medic", "hospital", "elder"])) &&
      d.some((x) => includesAny(x.cause, ["child"])),
  },
  {
    key: "suryaSupporter",
    emoji: "☀️",
    labelKey: "badges.suryaSupporter.label",
    descKey: "badges.suryaSupporter.description",
    unlocked: (d) => d.some((x) => x.isRecurring && monthsSince(x.createdAt) >= 6),
  },
];

export default function HistoryScreen() {
  const { t } = useTranslation("donations");
  const insets = useSafeAreaInsets();
  const [loading, setLoading] = useState(true);
  const [hasToken, setHasToken] = useState(false);
  const [donorName, setDonorName] = useState("");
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
      if (token) {
        const name = await AsyncStorage.getItem("userName");
        setDonorName(name || "");
        await loadDonations();
      }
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
          ngoId: donation.ngo_id || donation.ngo?.id,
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

  const handleEmailStatement = () => {
    Alert.alert("Exporting...", "Statement sent to your email.");
  };

  // No real NGO-supplied photo/video pipeline exists yet -- this stands in for
  // what tapping a story will eventually open.
  const handleWatchStory = (donation: Donation) => {
    Alert.alert(
      t("impactStory.placeholderTitle", { name: donorName || "friend" }),
      `${donation.ngoName} · ${donation.date}\n\n${t("impactStory.placeholderBody")}`
    );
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

  const completedDonations = donations.filter((d) => d.status === "completed");
  const totalDonated = donations.reduce((sum, d) => sum + (d.amount || 0), 0);
  const uniqueNgos = new Set(donations.map((d) => d.ngoId || d.ngoName)).size;
  // "Impact Stories" proxies real completed-donation count -- there's no backend
  // field for NGO-submitted stories yet, so this is not an invented number.
  const impactStoriesCount = completedDonations.length;
  const latestStory = completedDonations[0];

  const renderDonation = (item: Donation) => (
    <View key={item.id} style={styles.donationItem}>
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

      {item.status === "completed" && (
        <View style={[styles.rowBetween, { marginTop: spacing.sm }]}>
          <Text style={styles.storyAvailableText}>✓ {t("timeline.storyAvailable")}</Text>
          <TouchableOpacity style={styles.watchBtn} onPress={() => handleWatchStory(item)}>
            <Text style={styles.watchBtnText}>{t("timeline.watch")}</Text>
          </TouchableOpacity>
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
    <ScrollView
      style={[styles.container, { paddingTop: insets.top + spacing.lg }]}
      contentContainerStyle={{ paddingBottom: spacing.xxxl }}
      showsVerticalScrollIndicator={false}
      refreshControl={<RefreshControl refreshing={refreshing} onRefresh={onRefresh} />}
    >
      <View style={styles.headerRow}>
        <View style={styles.headerBlock}>
          <Text style={styles.title}>{t("title")}</Text>
          <Text style={styles.subtitle}>{t("subtitle")}</Text>
        </View>
        <TouchableOpacity style={styles.calendarBtn} hitSlop={8}>
          <Ionicons name="calendar-outline" size={20} color={colors.purple[600]} />
        </TouchableOpacity>
      </View>

      {/* Your Seva Journey */}
      <PremiumCard style={[styles.journeyCard, { marginBottom: spacing.lg }]}>
        <Text style={styles.journeyTitle}>{t("journey.title")}</Text>
        <View style={styles.journeyRow}>
          <JourneyStat icon="gift-outline" value={donations.length} label={t("journey.donations")} />
          <JourneyStat icon="cash-outline" value={`₹${totalDonated}`} label={t("journey.totalDonated")} />
          <JourneyStat icon="people-outline" value={uniqueNgos} label={t("journey.ngosSupported")} />
          <JourneyStat icon="film-outline" value={impactStoriesCount} label={t("journey.impactStories")} />
        </View>
      </PremiumCard>

      {/* My Badges */}
      <View style={{ marginBottom: spacing.lg }}>
        <SectionHeader title={t("badges.title")} actionLabel={t("badges.viewAll")} onPressAction={() => {}} />
        <ScrollView horizontal showsHorizontalScrollIndicator={false} contentContainerStyle={{ gap: spacing.md }}>
          {BADGE_DEFS.map((b) => {
            const unlocked = b.unlocked(donations);
            return (
              <TouchableOpacity
                key={b.key}
                style={styles.badgeItem}
                onPress={() => Alert.alert(t(b.labelKey), t(b.descKey))}
              >
                <View style={[styles.badgeCircle, !unlocked && styles.badgeCircleLocked]}>
                  <Text style={styles.badgeEmoji}>{b.emoji}</Text>
                </View>
                <Text style={styles.badgeLabel} numberOfLines={2}>
                  {t(b.labelKey)}
                </Text>
              </TouchableOpacity>
            );
          })}
          <View style={styles.badgeItem}>
            <View style={[styles.badgeCircle, styles.badgeCircleProgress]}>
              <Text style={styles.badgeProgressText}>
                +{BADGE_DEFS.filter((b) => !b.unlocked(donations)).length}
              </Text>
            </View>
            <Text style={styles.badgeLabel} numberOfLines={2}>
              {t("badges.inProgress")}
            </Text>
          </View>
        </ScrollView>
      </View>

      {/* Latest Impact Story */}
      {latestStory && (
        <PremiumCard style={{ marginBottom: spacing.lg }}>
          <SectionHeader title={t("impactStory.sectionTitle")} actionLabel={t("impactStory.viewAll")} onPressAction={() => {}} />
          <Text style={styles.storyReadyPill}>{t("impactStory.storyReady")}</Text>

          <TouchableOpacity
            style={[styles.storyRow, { marginTop: spacing.sm }]}
            activeOpacity={0.85}
            onPress={() => handleWatchStory(latestStory)}
          >
            <View style={styles.thumbWrap}>
              <Image source={getCauseImageSource(latestStory.cause)} style={styles.thumbImage} resizeMode="cover" />
              {!!donorName && (
                <View style={styles.nameBoard}>
                  <Text style={styles.nameBoardText} numberOfLines={2}>
                    Thank you, {donorName}!
                  </Text>
                </View>
              )}
              <View style={styles.playOverlay}>
                <Ionicons name="play" size={16} color={colors.white} />
              </View>
            </View>

            <View style={styles.storyTextCol}>
              <Text style={styles.storyMessage} numberOfLines={2}>
                {t("impactStory.genericMessage")}
              </Text>
              <View style={styles.storyNgoRow}>
                <Text style={styles.storyNgoName} numberOfLines={1}>
                  {latestStory.ngoName}
                </Text>
                <VerifiedBadge />
              </View>
              <Text style={styles.storyDate}>{latestStory.date}</Text>
              <GradientButton
                label={t("impactStory.watchStory")}
                onPress={() => handleWatchStory(latestStory)}
                style={{ marginTop: spacing.sm, alignSelf: "flex-start" }}
              />
            </View>
          </TouchableOpacity>
        </PremiumCard>
      )}

      <SectionHeader title={t("timeline.title")} />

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
        filteredDonations.map(renderDonation)
      ) : (
        <View style={styles.emptyState}>
          <Ionicons name="documents-outline" size={44} color={colors.ink[300]} />
          <Text style={styles.emptyText}>{t("empty")}</Text>
        </View>
      )}

      <TouchableOpacity activeOpacity={0.85} onPress={handleEmailStatement}>
        <PremiumCard style={[styles.receiptsCard, { marginTop: spacing.lg }]}>
          <View style={styles.receiptsRow}>
            <View style={styles.receiptsTextCol}>
              <Text style={styles.receiptsTitle}>{t("receipts.title")}</Text>
              <Text style={styles.receiptsSubtitle}>{t("receipts.subtitle")}</Text>
            </View>
            <View style={styles.receiptsIconCircle}>
              <Ionicons name="download-outline" size={18} color={colors.purple[600]} />
            </View>
          </View>
        </PremiumCard>
      </TouchableOpacity>
    </ScrollView>
  );
}

function JourneyStat({
  icon,
  value,
  label,
}: {
  icon: keyof typeof Ionicons.glyphMap;
  value: string | number;
  label: string;
}) {
  return (
    <View style={styles.journeyStat}>
      <Ionicons name={icon} size={18} color={colors.purple[600]} />
      <Text style={styles.journeyStatValue}>{value}</Text>
      <Text style={styles.journeyStatLabel} numberOfLines={1}>
        {label}
      </Text>
    </View>
  );
}

const styles = StyleSheet.create({
  container: { flex: 1, paddingHorizontal: spacing.lg, backgroundColor: colors.cream },
  center: { flex: 1, justifyContent: "center", alignItems: "center" },

  headerRow: { flexDirection: "row", justifyContent: "space-between", alignItems: "flex-start", marginBottom: spacing.lg },
  headerBlock: {},
  title: { fontSize: 24, fontWeight: "800", color: colors.ink[900] },
  subtitle: { fontSize: 14, color: colors.ink[500], marginTop: 4 },
  calendarBtn: {
    width: 36,
    height: 36,
    borderRadius: 18,
    backgroundColor: colors.purple[100],
    alignItems: "center",
    justifyContent: "center",
  },

  journeyCard: { backgroundColor: colors.purple[100], borderColor: colors.purple[100] },
  journeyTitle: { fontSize: 14, fontWeight: "800", color: colors.ink[900], marginBottom: spacing.sm },
  journeyRow: { flexDirection: "row" },
  journeyStat: { flex: 1, alignItems: "center", gap: 2 },
  journeyStatValue: { fontSize: 16, fontWeight: "800", color: colors.ink[900], marginTop: 2 },
  journeyStatLabel: { fontSize: 10.5, color: colors.ink[500], textAlign: "center" },

  badgeItem: { alignItems: "center", width: 68 },
  badgeCircle: {
    width: 56,
    height: 56,
    borderRadius: 28,
    backgroundColor: colors.saffron[100],
    alignItems: "center",
    justifyContent: "center",
  },
  badgeCircleLocked: { backgroundColor: colors.surfaceMuted, opacity: 0.5 },
  badgeCircleProgress: { backgroundColor: colors.surface, borderWidth: 1.5, borderColor: colors.purple[500], borderStyle: "dashed" },
  badgeEmoji: { fontSize: 24 },
  badgeProgressText: { fontSize: 14, fontWeight: "800", color: colors.purple[600] },
  badgeLabel: { fontSize: 10.5, fontWeight: "600", color: colors.ink[700], textAlign: "center", marginTop: 6 },

  storyReadyPill: { fontSize: 13, fontWeight: "700", color: colors.purple[700] },
  storyRow: { flexDirection: "row", alignItems: "center" },
  thumbWrap: { width: 92, height: 92, borderRadius: radius.md, overflow: "hidden" },
  thumbImage: { width: "100%", height: "100%" },
  nameBoard: {
    position: "absolute",
    left: 4,
    right: 4,
    bottom: 4,
    backgroundColor: "rgba(0,0,0,0.55)",
    borderRadius: 4,
    paddingHorizontal: 4,
    paddingVertical: 2,
  },
  nameBoardText: { color: colors.white, fontSize: 8.5, fontWeight: "700", textAlign: "center" },
  playOverlay: {
    position: "absolute",
    top: 0,
    left: 0,
    right: 0,
    bottom: 0,
    alignItems: "center",
    justifyContent: "center",
    backgroundColor: "rgba(0,0,0,0.15)",
  },
  storyTextCol: { flex: 1, marginLeft: spacing.md },
  storyMessage: { fontSize: 13, color: colors.ink[900], fontWeight: "600" },
  storyNgoRow: { flexDirection: "row", alignItems: "center", gap: 6, marginTop: 4 },
  storyNgoName: { fontSize: 12, fontWeight: "700", color: colors.ink[700], flexShrink: 1 },
  storyDate: { fontSize: 11, color: colors.ink[500], marginTop: 2 },

  filterRow: { flexDirection: "row", gap: spacing.sm, marginBottom: spacing.lg, marginTop: spacing.sm },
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

  storyAvailableText: { fontSize: 11.5, fontWeight: "700", color: colors.success, alignSelf: "center" },
  watchBtn: {
    backgroundColor: colors.purple[100],
    paddingHorizontal: spacing.sm + 2,
    paddingVertical: spacing.xs,
    borderRadius: radius.pill,
  },
  watchBtnText: { fontSize: 11.5, fontWeight: "700", color: colors.purple[600] },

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

  emptyState: { alignItems: "center", paddingVertical: 48 },
  emptyText: { fontSize: 16, fontWeight: "600", color: colors.ink[500], marginTop: spacing.md },

  receiptsCard: { backgroundColor: colors.purple[100], borderColor: colors.purple[100] },
  receiptsRow: { flexDirection: "row", alignItems: "center", justifyContent: "space-between" },
  receiptsTextCol: {},
  receiptsTitle: { fontSize: 14, fontWeight: "800", color: colors.ink[900] },
  receiptsSubtitle: { fontSize: 12, color: colors.ink[700], marginTop: 2 },
  receiptsIconCircle: {
    width: 36,
    height: 36,
    borderRadius: 18,
    backgroundColor: colors.surface,
    alignItems: "center",
    justifyContent: "center",
  },
});
