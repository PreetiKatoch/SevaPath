import React, { useEffect, useState } from "react";
import { ActivityIndicator, Alert, ScrollView, StyleSheet, Text, TextInput, View } from "react-native";
import { useRouter } from "expo-router";
import { useTranslation } from "react-i18next";

import ApiService from "@/services/api.service";
import PremiumCard from "@/components/ui/PremiumCard";
import GradientButton from "@/components/ui/GradientButton";
import { colors, radius, spacing } from "@/constants/sevapath-theme";
import { goBack } from "@/utils/navigation";

export default function EditProfileScreen() {
  const router = useRouter();
  const { t } = useTranslation("profile");

  const [loading, setLoading] = useState(true);
  const [saving, setSaving] = useState(false);
  const [name, setName] = useState("");
  const [email, setEmail] = useState("");
  const [phone, setPhone] = useState("");
  const [address, setAddress] = useState("");

  useEffect(() => {
    ApiService.getDonorProfile()
      .then((data: any) => {
        setName(data.name || "");
        setEmail(data.email || "");
        setPhone(data.phone_number || "");
        setAddress(data.address || "");
      })
      .catch((error) => console.error("Failed to load profile:", error))
      .finally(() => setLoading(false));
  }, []);

  const handleSave = async () => {
    try {
      setSaving(true);
      await ApiService.updateDonorProfile({ name, email, phone_number: phone, address });
      Alert.alert(t("editProfile.successTitle"), t("editProfile.successBody"), [
        { text: "OK", onPress: () => goBack(router) },
      ]);
    } catch (error: any) {
      Alert.alert("Error", error.message || "Failed to update profile");
    } finally {
      setSaving(false);
    }
  };

  if (loading) {
    return (
      <View style={styles.center}>
        <ActivityIndicator size="large" color={colors.saffron[600]} />
      </View>
    );
  }

  return (
    <ScrollView style={styles.container} contentContainerStyle={styles.content}>
      <Text style={styles.title}>{t("editProfile.title")}</Text>

      <PremiumCard>
        <Text style={styles.label}>{t("editProfile.nameLabel")}</Text>
        <TextInput style={styles.input} value={name} onChangeText={setName} />

        <Text style={styles.label}>{t("editProfile.emailLabel")}</Text>
        <TextInput style={styles.input} value={email} onChangeText={setEmail} keyboardType="email-address" autoCapitalize="none" />

        <Text style={styles.label}>{t("editProfile.phoneLabel")}</Text>
        <TextInput style={styles.input} value={phone} onChangeText={setPhone} keyboardType="phone-pad" />

        <Text style={styles.label}>{t("editProfile.addressLabel")}</Text>
        <TextInput style={styles.input} value={address} onChangeText={setAddress} />

        <GradientButton label={t("editProfile.save")} onPress={handleSave} loading={saving} style={{ marginTop: spacing.lg }} />
      </PremiumCard>
    </ScrollView>
  );
}

const styles = StyleSheet.create({
  container: { flex: 1, backgroundColor: colors.cream },
  center: { flex: 1, justifyContent: "center", alignItems: "center", backgroundColor: colors.cream },
  content: { padding: spacing.lg, paddingBottom: spacing.xxxl },
  title: { fontSize: 22, fontWeight: "800", color: colors.ink[900], marginBottom: spacing.lg },
  label: { fontSize: 13, fontWeight: "700", color: colors.ink[900], marginTop: spacing.md, marginBottom: 6 },
  input: {
    backgroundColor: colors.surfaceMuted,
    borderRadius: radius.sm,
    padding: spacing.sm + 2,
    borderWidth: 1,
    borderColor: colors.border,
    fontSize: 14,
    color: colors.ink[900],
  },
});
