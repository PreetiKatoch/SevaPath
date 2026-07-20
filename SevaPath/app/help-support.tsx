import { Ionicons } from "@expo/vector-icons";
import { Linking, ScrollView, StyleSheet, Text, TouchableOpacity, View } from "react-native";
import React from "react";
import { useTranslation } from "react-i18next";

import PremiumCard from "@/components/ui/PremiumCard";
import { colors, spacing } from "@/constants/sevapath-theme";

const FAQ_KEYS = ["faq1", "faq2", "faq3"];

export default function HelpSupportScreen() {
  const { t } = useTranslation("profile");

  return (
    <ScrollView style={styles.container} contentContainerStyle={styles.content}>
      <Text style={styles.title}>{t("helpSupport.title")}</Text>

      <PremiumCard style={styles.card}>
        <Text style={styles.sectionTitle}>{t("helpSupport.faqTitle")}</Text>
        {FAQ_KEYS.map((key) => (
          <View key={key} style={styles.faqItem}>
            <Text style={styles.question}>{t(`helpSupport.${key}Q`)}</Text>
            <Text style={styles.answer}>{t(`helpSupport.${key}A`)}</Text>
          </View>
        ))}
      </PremiumCard>

      <PremiumCard style={styles.card}>
        <View style={styles.contactRow}>
          <Ionicons name="mail-outline" size={22} color={colors.purple[600]} />
          <View style={{ flex: 1, marginLeft: spacing.sm }}>
            <Text style={styles.sectionTitle}>{t("helpSupport.contactTitle")}</Text>
            <TouchableOpacity onPress={() => Linking.openURL("mailto:support@sevapath.example.com")}>
              <Text style={styles.contactLink}>{t("helpSupport.contactBody")}</Text>
            </TouchableOpacity>
          </View>
        </View>
      </PremiumCard>
    </ScrollView>
  );
}

const styles = StyleSheet.create({
  container: { flex: 1, backgroundColor: colors.cream },
  content: { padding: spacing.lg, paddingBottom: spacing.xxxl },
  title: { fontSize: 22, fontWeight: "800", color: colors.ink[900], marginBottom: spacing.lg },
  card: { marginBottom: spacing.lg },
  sectionTitle: { fontSize: 15, fontWeight: "700", color: colors.ink[900], marginBottom: spacing.sm },
  faqItem: { marginBottom: spacing.md },
  question: { fontSize: 13.5, fontWeight: "700", color: colors.ink[900], marginBottom: 4 },
  answer: { fontSize: 13, color: colors.ink[700], lineHeight: 19 },
  contactRow: { flexDirection: "row", alignItems: "flex-start" },
  contactLink: { fontSize: 13.5, color: colors.purple[600], fontWeight: "600", marginTop: 2 },
});
