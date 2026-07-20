import AsyncStorage from "@react-native-async-storage/async-storage";
import { useRouter } from "expo-router";
import React, { useEffect, useState } from "react";
import { useTranslation } from "react-i18next";
import {
  ActivityIndicator,
  Alert,
  Platform,
  ScrollView,
  StyleSheet,
  Text,
  TextInput,
  TouchableOpacity,
  View,
} from "react-native";

import ApiService from "@/services/api.service";
import PremiumCard from "@/components/ui/PremiumCard";
import GradientButton from "@/components/ui/GradientButton";
import { colors, radius, spacing } from "@/constants/sevapath-theme";

let DateTimePicker: any = null;
if (Platform.OS !== "web") {
  DateTimePicker = require("@react-native-community/datetimepicker").default;
}

export default function BirthDetailsScreen() {
  const router = useRouter();
  const { t } = useTranslation("profile");

  const [loading, setLoading] = useState(true);
  const [saving, setSaving] = useState(false);
  const [hasDetails, setHasDetails] = useState(false);
  const [editing, setEditing] = useState(false);
  const [existing, setExisting] = useState<any>(null);

  const [birthDate, setBirthDate] = useState(new Date());
  const [birthTime, setBirthTime] = useState(new Date());
  const [birthPlace, setBirthPlace] = useState("");
  const [showDatePicker, setShowDatePicker] = useState(false);
  const [showTimePicker, setShowTimePicker] = useState(false);

  useEffect(() => {
    loadBirthDetails();
  }, []);

  const loadBirthDetails = async () => {
    try {
      const details: any = await ApiService.getBirthDetails();
      setExisting(details);
      setHasDetails(true);
      if (details.date_of_birth) setBirthDate(new Date(details.date_of_birth));
      if (details.time_of_birth) {
        const [hours, minutes] = details.time_of_birth.split(":");
        const time = new Date();
        time.setHours(parseInt(hours), parseInt(minutes));
        setBirthTime(time);
      }
      if (details.place_of_birth) setBirthPlace(details.place_of_birth);
    } catch (error) {
      setHasDetails(false);
      setEditing(true);
    } finally {
      setLoading(false);
    }
  };

  const handleSave = async () => {
    if (!birthPlace.trim()) {
      Alert.alert("Error", "Please enter your birth place");
      return;
    }

    try {
      setSaving(true);
      const dateStr = birthDate.toISOString().split("T")[0];
      const timeStr = `${birthTime.getHours().toString().padStart(2, "0")}:${birthTime
        .getMinutes()
        .toString()
        .padStart(2, "0")}:00`;

      await ApiService.saveBirthDetails({
        date_of_birth: dateStr,
        time_of_birth: timeStr,
        place_of_birth: birthPlace.trim(),
      });

      await AsyncStorage.setItem("birthDetailsUpdated", "true");
      await loadBirthDetails();
      setEditing(false);
      Alert.alert(t("birthDetails.successTitle"), t("birthDetails.successBody"), [
        { text: "OK", onPress: () => router.back() },
      ]);
    } catch (error: any) {
      Alert.alert("Error", error.message || "Failed to save birth details");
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
      <Text style={styles.title}>{t("birthDetails.title")}</Text>
      <Text style={styles.subtitle}>{t("birthDetails.subtitle")}</Text>

      <PremiumCard style={styles.card}>
        {!editing && hasDetails ? (
          <View>
            <View style={styles.row}>
              <Text style={styles.label}>{t("birthDetails.dateLabel")}</Text>
              <Text style={styles.value}>{existing?.date_of_birth}</Text>
            </View>
            <View style={styles.row}>
              <Text style={styles.label}>{t("birthDetails.timeLabel")}</Text>
              <Text style={styles.value}>{existing?.time_of_birth}</Text>
            </View>
            <View style={styles.row}>
              <Text style={styles.label}>{t("birthDetails.placeLabel")}</Text>
              <Text style={styles.value}>{existing?.place_of_birth}</Text>
            </View>
            <GradientButton
              label={t("birthDetails.edit")}
              onPress={() => setEditing(true)}
              style={{ marginTop: spacing.md }}
            />
          </View>
        ) : (
          <View>
            <Text style={styles.formLabel}>{t("birthDetails.dateLabel")}</Text>
            {Platform.OS === "web" ? (
              <View style={styles.input}>
                <input
                  type="date"
                  value={birthDate.toISOString().split("T")[0]}
                  max={new Date().toISOString().split("T")[0]}
                  onChange={(e: any) => {
                    const date = new Date(e.target.value + "T00:00:00");
                    if (!isNaN(date.getTime())) setBirthDate(date);
                  }}
                  style={{ width: "100%", height: 40, fontSize: 16, color: colors.ink[900], backgroundColor: "transparent", border: "none", outline: "none", fontFamily: "inherit" } as any}
                />
              </View>
            ) : (
              <>
                <TouchableOpacity style={styles.input} onPress={() => setShowDatePicker(true)}>
                  <Text style={styles.value}>{birthDate.toDateString()}</Text>
                </TouchableOpacity>
                {showDatePicker && DateTimePicker && (
                  <DateTimePicker
                    value={birthDate}
                    mode="date"
                    display="default"
                    onChange={(_: any, selectedDate?: Date) => {
                      setShowDatePicker(Platform.OS === "ios");
                      if (selectedDate) setBirthDate(selectedDate);
                    }}
                    maximumDate={new Date()}
                  />
                )}
              </>
            )}

            <Text style={styles.formLabel}>{t("birthDetails.timeLabel")}</Text>
            {Platform.OS === "web" ? (
              <View style={styles.input}>
                <input
                  type="time"
                  value={`${birthTime.getHours().toString().padStart(2, "0")}:${birthTime.getMinutes().toString().padStart(2, "0")}`}
                  onChange={(e: any) => {
                    const [hours, minutes] = (e.target.value || "").split(":");
                    if (hours !== undefined && minutes !== undefined) {
                      const time = new Date();
                      time.setHours(parseInt(hours), parseInt(minutes), 0, 0);
                      setBirthTime(time);
                    }
                  }}
                  style={{ width: "100%", height: 40, fontSize: 16, color: colors.ink[900], backgroundColor: "transparent", border: "none", outline: "none", fontFamily: "inherit" } as any}
                />
              </View>
            ) : (
              <>
                <TouchableOpacity style={styles.input} onPress={() => setShowTimePicker(true)}>
                  <Text style={styles.value}>
                    {birthTime.toLocaleTimeString("en-US", { hour: "2-digit", minute: "2-digit" })}
                  </Text>
                </TouchableOpacity>
                {showTimePicker && DateTimePicker && (
                  <DateTimePicker
                    value={birthTime}
                    mode="time"
                    display="default"
                    onChange={(_: any, selectedTime?: Date) => {
                      setShowTimePicker(Platform.OS === "ios");
                      if (selectedTime) setBirthTime(selectedTime);
                    }}
                  />
                )}
              </>
            )}

            <Text style={styles.formLabel}>{t("birthDetails.placeLabel")}</Text>
            <TextInput
              style={styles.textInput}
              value={birthPlace}
              onChangeText={setBirthPlace}
              placeholder={t("birthDetails.placePlaceholder")}
              placeholderTextColor={colors.ink[300]}
            />

            <View style={styles.buttonRow}>
              <GradientButton label={t("birthDetails.save")} onPress={handleSave} loading={saving} style={{ flex: 1 }} />
              {hasDetails && (
                <TouchableOpacity style={styles.cancelButton} onPress={() => setEditing(false)}>
                  <Text style={styles.cancelText}>{t("birthDetails.cancel")}</Text>
                </TouchableOpacity>
              )}
            </View>
          </View>
        )}
      </PremiumCard>
    </ScrollView>
  );
}

const styles = StyleSheet.create({
  container: { flex: 1, backgroundColor: colors.cream },
  center: { flex: 1, justifyContent: "center", alignItems: "center", backgroundColor: colors.cream },
  content: { padding: spacing.lg, paddingBottom: spacing.xxxl },
  title: { fontSize: 22, fontWeight: "800", color: colors.ink[900] },
  subtitle: { fontSize: 13, color: colors.ink[500], marginTop: 4, marginBottom: spacing.lg },
  card: {},

  row: { flexDirection: "row", justifyContent: "space-between", paddingVertical: spacing.sm, borderBottomWidth: 1, borderBottomColor: colors.border },
  label: { fontSize: 13, color: colors.ink[500], fontWeight: "600" },
  value: { fontSize: 14, color: colors.ink[900] },

  formLabel: { fontSize: 13, fontWeight: "700", color: colors.ink[900], marginTop: spacing.md, marginBottom: 6 },
  input: { backgroundColor: colors.surfaceMuted, borderRadius: radius.sm, padding: spacing.sm + 2, borderWidth: 1, borderColor: colors.border },
  textInput: { backgroundColor: colors.surfaceMuted, borderRadius: radius.sm, padding: spacing.sm + 2, borderWidth: 1, borderColor: colors.border, fontSize: 14, color: colors.ink[900] },

  buttonRow: { flexDirection: "row", gap: spacing.sm, marginTop: spacing.lg, alignItems: "center" },
  cancelButton: { paddingVertical: spacing.sm + 2, paddingHorizontal: spacing.lg, borderRadius: radius.pill, backgroundColor: colors.surfaceMuted },
  cancelText: { fontSize: 14, fontWeight: "600", color: colors.ink[500] },
});
