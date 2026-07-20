import React, { useEffect, useState } from "react";
import { ActivityIndicator, Alert, ScrollView, StyleSheet, Switch, Text, TouchableOpacity, View } from "react-native";
import { useTranslation } from "react-i18next";

import ApiService from "@/services/api.service";
import { setAppLanguage, getCurrentLanguage } from "@/i18n/language";
import { SupportedLanguage } from "@/i18n";
import PremiumCard from "@/components/ui/PremiumCard";
import { colors, radius, spacing } from "@/constants/sevapath-theme";

export default function SettingsScreen() {
  const { t, i18n } = useTranslation("profile");

  const [language, setLanguage] = useState<SupportedLanguage>(getCurrentLanguage());
  const [loadingPrivacy, setLoadingPrivacy] = useState(true);
  const [shareWithNGOs, setShareWithNGOs] = useState(false);
  const [shareWithThirdParties, setShareWithThirdParties] = useState(false);
  const [allowMarketing, setAllowMarketing] = useState(false);

  useEffect(() => {
    ApiService.getPrivacySettings()
      .then((data: any) => {
        setShareWithNGOs(!!data.share_contact_with_ngos);
        setShareWithThirdParties(!!data.share_contact_with_third_parties);
        setAllowMarketing(!!data.allow_marketing_communications);
      })
      .catch((error) => console.error("Failed to load privacy settings:", error))
      .finally(() => setLoadingPrivacy(false));
  }, []);

  const handleLanguageChange = async (lang: SupportedLanguage) => {
    setLanguage(lang);
    await setAppLanguage(lang);
  };

  const savePrivacy = async (next: {
    share_contact_with_ngos: boolean;
    share_contact_with_third_parties: boolean;
    allow_marketing_communications: boolean;
  }) => {
    try {
      await ApiService.updatePrivacySettings(next);
    } catch (error) {
      console.error("Failed to save privacy settings:", error);
    }
  };

  return (
    <ScrollView style={styles.container} contentContainerStyle={styles.content}>
      <Text style={styles.title}>{t("settings.title")}</Text>

      <PremiumCard style={styles.card}>
        <Text style={styles.sectionTitle}>{t("settings.language")}</Text>
        <Text style={styles.sectionSub}>{t("settings.languageSub")}</Text>
        <View style={styles.langRow}>
          {(["en", "hi"] as SupportedLanguage[]).map((lang) => (
            <TouchableOpacity
              key={lang}
              style={[styles.langChip, language === lang && styles.langChipActive]}
              onPress={() => handleLanguageChange(lang)}
            >
              <Text style={[styles.langChipText, language === lang && styles.langChipTextActive]}>
                {i18n.getFixedT(lang, "common")("languageName." + lang)}
              </Text>
            </TouchableOpacity>
          ))}
        </View>
      </PremiumCard>

      <PremiumCard style={styles.card}>
        <Text style={styles.sectionTitle}>{t("settings.privacy")}</Text>
        {loadingPrivacy ? (
          <ActivityIndicator color={colors.saffron[600]} style={{ marginTop: spacing.md }} />
        ) : (
          <>
            <View style={styles.toggleRow}>
              <Text style={styles.toggleLabel}>{t("settings.shareWithNGOs")}</Text>
              <Switch
                value={shareWithNGOs}
                onValueChange={(v) => {
                  setShareWithNGOs(v);
                  savePrivacy({
                    share_contact_with_ngos: v,
                    share_contact_with_third_parties: shareWithThirdParties,
                    allow_marketing_communications: allowMarketing,
                  });
                }}
                trackColor={{ true: colors.saffron[600], false: colors.border }}
              />
            </View>
            <View style={styles.toggleRow}>
              <Text style={styles.toggleLabel}>{t("settings.shareWithThirdParties")}</Text>
              <Switch
                value={shareWithThirdParties}
                onValueChange={(v) => {
                  setShareWithThirdParties(v);
                  savePrivacy({
                    share_contact_with_ngos: shareWithNGOs,
                    share_contact_with_third_parties: v,
                    allow_marketing_communications: allowMarketing,
                  });
                }}
                trackColor={{ true: colors.saffron[600], false: colors.border }}
              />
            </View>
            <View style={styles.toggleRow}>
              <Text style={styles.toggleLabel}>{t("settings.allowMarketing")}</Text>
              <Switch
                value={allowMarketing}
                onValueChange={(v) => {
                  setAllowMarketing(v);
                  savePrivacy({
                    share_contact_with_ngos: shareWithNGOs,
                    share_contact_with_third_parties: shareWithThirdParties,
                    allow_marketing_communications: v,
                  });
                }}
                trackColor={{ true: colors.saffron[600], false: colors.border }}
              />
            </View>
          </>
        )}
      </PremiumCard>
    </ScrollView>
  );
}

const styles = StyleSheet.create({
  container: { flex: 1, backgroundColor: colors.cream },
  content: { padding: spacing.lg, paddingBottom: spacing.xxxl },
  title: { fontSize: 22, fontWeight: "800", color: colors.ink[900], marginBottom: spacing.lg },
  card: { marginBottom: spacing.lg },
  sectionTitle: { fontSize: 15, fontWeight: "700", color: colors.ink[900] },
  sectionSub: { fontSize: 12, color: colors.ink[500], marginTop: 2, marginBottom: spacing.md },

  langRow: { flexDirection: "row", gap: spacing.sm },
  langChip: {
    paddingVertical: spacing.sm,
    paddingHorizontal: spacing.lg,
    borderRadius: radius.pill,
    borderWidth: 1,
    borderColor: colors.border,
    backgroundColor: colors.surfaceMuted,
  },
  langChipActive: { backgroundColor: colors.purple[600], borderColor: colors.purple[600] },
  langChipText: { fontSize: 14, fontWeight: "600", color: colors.ink[700] },
  langChipTextActive: { color: colors.white },

  toggleRow: { flexDirection: "row", justifyContent: "space-between", alignItems: "center", paddingVertical: spacing.sm },
  toggleLabel: { flex: 1, fontSize: 13.5, color: colors.ink[700], marginRight: spacing.md },
});
