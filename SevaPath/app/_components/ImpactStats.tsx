import React, { useEffect, useState } from "react";
import { StyleSheet, View } from "react-native";
import AsyncStorage from "@react-native-async-storage/async-storage";

import ApiService from "@/services/api.service";
import PremiumCard from "@/components/ui/PremiumCard";
import SectionHeader from "@/components/ui/SectionHeader";
import StatPill from "@/components/ui/StatPill";
import { spacing } from "@/constants/sevapath-theme";
import { useHomeScale } from "@/utils/useHomeScale";

/**
 * Home's "Impact so far" row. Total Donated and NGOs Supported are computed live
 * from real donation history. There is no backend field for "lives impacted" —
 * per an explicit product decision, that stays 0 rather than an invented estimate,
 * and will read correctly the moment a real metric exists server-side.
 */
export default function ImpactStats({ title }: { title: string }) {
  const [loggedIn, setLoggedIn] = useState(false);
  const [totalDonated, setTotalDonated] = useState(0);
  const [ngosSupported, setNgosSupported] = useState(0);

  useEffect(() => {
    (async () => {
      const token = await AsyncStorage.getItem("userToken");
      if (!token) return;
      setLoggedIn(true);

      try {
        const response: any = await ApiService.getDonationHistory({ limit: 1000 });
        const donations = Array.isArray(response) ? response : response.donations || [];
        const total = donations.reduce((sum: number, d: any) => sum + (d.amount || 0), 0);
        const uniqueNgoIds = new Set(donations.map((d: any) => d.ngo_id).filter(Boolean));
        setTotalDonated(total);
        setNgosSupported(uniqueNgoIds.size);
      } catch (error) {
        console.error("Failed to load impact stats:", error);
      }
    })();
  }, []);

  const scale = useHomeScale();

  if (!loggedIn) return null;

  return (
    <View style={[styles.wrapper, { marginBottom: (spacing.sm + 10) * scale }]}>
      <SectionHeader title={title} />
      <PremiumCard>
        <View style={styles.row}>
          <StatPill value={`₹${totalDonated}`} label="Total Donated" />
          <StatPill value={ngosSupported} label="NGOs Supported" />
          <StatPill value={0} label="Lives Impacted*" />
        </View>
      </PremiumCard>
    </View>
  );
}

const styles = StyleSheet.create({
  wrapper: {
    marginBottom: spacing.sm,
  },
  row: {
    flexDirection: "row",
  },
});
