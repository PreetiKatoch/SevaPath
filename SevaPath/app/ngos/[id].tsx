import { Ionicons } from "@expo/vector-icons";
import { useLocalSearchParams, useRouter } from "expo-router";
import React, { useEffect, useState } from "react";
import { ActivityIndicator, ScrollView, StyleSheet, Text, View } from "react-native";
import { useTranslation } from "react-i18next";

import ApiService from "@/services/api.service";
import NGOCardArt from "@/components/illustrations/NGOCardArt";
import RatingStars from "@/components/ui/RatingStars";
import VerifiedBadge from "@/components/ui/VerifiedBadge";
import PremiumCard from "@/components/ui/PremiumCard";
import GradientButton from "@/components/ui/GradientButton";
import { colors, radius, spacing } from "@/constants/sevapath-theme";

type NGODetail = {
  id: string;
  name: string;
  description: string;
  causes: string[];
  city: string;
  state: string;
  address?: string;
  phone_number?: string;
  email?: string;
  website?: string;
  rating: { overall: number };
  status: string;
};

export default function NGODetailScreen() {
  const { id } = useLocalSearchParams<{ id: string }>();
  const router = useRouter();
  const { t } = useTranslation("ngos");
  const [ngo, setNgo] = useState<NGODetail | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    if (!id) return;
    ApiService.getNGODetail(id)
      .then((data: any) => setNgo(data))
      .catch((err: any) => {
        console.error("Failed to load NGO:", err);
        setError(err.message || t("notFound"));
      })
      .finally(() => setLoading(false));
  }, [id]);

  if (loading) {
    return (
      <View style={[styles.container, styles.center]}>
        <ActivityIndicator size="large" color={colors.saffron[600]} />
      </View>
    );
  }

  if (error || !ngo) {
    return (
      <View style={[styles.container, styles.center]}>
        <Ionicons name="alert-circle-outline" size={40} color={colors.ink[300]} />
        <Text style={styles.errorText}>{error || t("notFound")}</Text>
      </View>
    );
  }

  const primaryCause = ngo.causes?.[0] || t("generalCause");

  return (
    <ScrollView style={styles.container} contentContainerStyle={styles.content}>
      <View style={styles.bannerWrapper}>
        <NGOCardArt cause={primaryCause} variant="banner" />
      </View>

      <PremiumCard style={styles.card}>
        <View style={styles.titleRow}>
          <Text style={styles.ngoName}>{ngo.name}</Text>
          {ngo.status === "approved" && <VerifiedBadge />}
        </View>
        <Text style={styles.locationText}>
          {ngo.city}, {ngo.state}
        </Text>
        {ngo.rating.overall > 0 && (
          <View style={{ marginTop: spacing.xs }}>
            <RatingStars value={ngo.rating.overall} />
          </View>
        )}
        <Text style={styles.description}>{ngo.description}</Text>

        <View style={styles.buttonRow}>
          <GradientButton
            label={t("donateNow")}
            onPress={() => router.push(`/donate?ngoId=${ngo.id}&cause=${primaryCause}`)}
            style={{ flex: 1 }}
          />
        </View>
        <GradientButton
          label={t("startMonthlySeva")}
          variant="seva"
          onPress={() =>
            router.push({
              pathname: "/donate",
              params: { ngoId: ngo.id, cause: primaryCause, recurring: "monthly" },
            })
          }
          style={{ marginTop: spacing.sm }}
        />
      </PremiumCard>

      <PremiumCard style={styles.card}>
        <View style={styles.taxRow}>
          <Ionicons name="document-text-outline" size={20} color={colors.success} />
          <Text style={styles.taxText}>{t("taxBenefitText")}</Text>
        </View>
      </PremiumCard>

      {(ngo.address || ngo.phone_number || ngo.email || ngo.website) && (
        <PremiumCard style={styles.card}>
          <Text style={styles.sectionTitle}>{t("contactAddress")}</Text>
          {ngo.address && <Text style={styles.contactLine}>{ngo.address}</Text>}
          {ngo.phone_number && <Text style={styles.contactLine}>{t("phone", { value: ngo.phone_number })}</Text>}
          {ngo.email && <Text style={styles.contactLine}>{t("email", { value: ngo.email })}</Text>}
          {ngo.website && <Text style={styles.contactLine}>{t("website", { value: ngo.website })}</Text>}
        </PremiumCard>
      )}
    </ScrollView>
  );
}

const styles = StyleSheet.create({
  container: { flex: 1, backgroundColor: colors.cream },
  center: { alignItems: "center", justifyContent: "center", gap: spacing.sm },
  content: { paddingBottom: spacing.xxxl },

  bannerWrapper: { padding: spacing.lg, paddingBottom: 0 },

  card: { marginHorizontal: spacing.lg, marginTop: spacing.lg },
  titleRow: { flexDirection: "row", justifyContent: "space-between", alignItems: "flex-start", gap: spacing.sm },
  ngoName: { fontSize: 20, fontWeight: "800", color: colors.ink[900], flex: 1 },
  locationText: { fontSize: 13, color: colors.ink[500], marginTop: 2 },
  description: { fontSize: 14, color: colors.ink[700], lineHeight: 20, marginTop: spacing.md },
  buttonRow: { flexDirection: "row", marginTop: spacing.lg },

  taxRow: { flexDirection: "row", alignItems: "flex-start", gap: spacing.sm },
  taxText: { flex: 1, fontSize: 13, color: colors.ink[700], lineHeight: 19 },

  sectionTitle: { fontSize: 15, fontWeight: "700", color: colors.ink[900], marginBottom: spacing.sm },
  contactLine: { fontSize: 13, color: colors.ink[700], marginTop: 4 },

  errorText: { fontSize: 14, color: colors.ink[500] },
});
