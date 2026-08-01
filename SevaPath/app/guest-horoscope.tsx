import React, { useState } from "react";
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
import SimpleDatePicker from "@/components/ui/SimpleDatePicker";
import SimpleTimePicker from "@/components/ui/SimpleTimePicker";
import PlaceAutocompleteInput from "@/components/ui/PlaceAutocompleteInput";
import GuestHoroscopeResult from "@/app/_components/GuestHoroscopeResult";
import { colors, radius, spacing } from "@/constants/sevapath-theme";

type GuestDashaResult = {
  name: string;
  mahadasha: { planet: string; start_date: string; end_date: string };
  antardasha: { planet: string; start_date: string; end_date: string };
  mahadasha_description: string;
  antardasha_description: string;
  recommended_cause: string | null;
  calculated_at: string;
};

/**
 * Stateless "Get Started" flow off Home's guest hero card — no account or
 * sign-in required. The backend's /api/dasha/guest-calculate endpoint computes
 * the horoscope on the fly and persists nothing, so re-opening this screen
 * always starts from a blank form.
 */
export default function GuestHoroscopeScreen() {
  const { t } = useTranslation("home");

  const [name, setName] = useState("");
  const [birthDate, setBirthDate] = useState(new Date());
  const [birthTime, setBirthTime] = useState(new Date());
  const [birthPlace, setBirthPlace] = useState("");
  const [showDatePicker, setShowDatePicker] = useState(false);
  const [showTimePicker, setShowTimePicker] = useState(false);

  const [loading, setLoading] = useState(false);
  const [result, setResult] = useState<GuestDashaResult | null>(null);

  const handleSubmit = async () => {
    if (!name.trim()) {
      Alert.alert(t("guestHoroscope.errorTitle"), t("guestHoroscope.nameRequired"));
      return;
    }
    if (!birthPlace.trim()) {
      Alert.alert(t("guestHoroscope.errorTitle"), t("guestHoroscope.placeRequired"));
      return;
    }

    try {
      setLoading(true);
      const dateStr = birthDate.toISOString().split("T")[0];
      const timeStr = `${birthTime.getHours().toString().padStart(2, "0")}:${birthTime
        .getMinutes()
        .toString()
        .padStart(2, "0")}:00`;

      const data: any = await ApiService.calculateGuestDasha({
        name: name.trim(),
        date_of_birth: dateStr,
        time_of_birth: timeStr,
        place_of_birth: birthPlace.trim(),
      });

      setResult(data);
    } catch (error: any) {
      Alert.alert(t("guestHoroscope.errorTitle"), error.message || t("guestHoroscope.errorTitle"));
    } finally {
      setLoading(false);
    }
  };

  if (result) {
    return <GuestHoroscopeResult result={result} onStartOver={() => setResult(null)} />;
  }

  return (
    <ScrollView style={styles.container} contentContainerStyle={styles.content}>
      <Text style={styles.title}>{t("guestHoroscope.headerTitle")}</Text>
      <Text style={styles.subtitle}>{t("guestHoroscope.subtitle")}</Text>

      <PremiumCard style={styles.card}>
        <Text style={styles.formLabel}>{t("guestHoroscope.nameLabel")}</Text>
        <TextInput
          style={styles.textInput}
          value={name}
          onChangeText={setName}
          placeholder={t("guestHoroscope.namePlaceholder")}
          placeholderTextColor={colors.ink[300]}
          autoCapitalize="words"
        />

        <Text style={styles.formLabel}>{t("guestHoroscope.dobLabel")}</Text>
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
            <SimpleDatePicker
              visible={showDatePicker}
              value={birthDate}
              maximumDate={new Date()}
              title={t("guestHoroscope.dobLabel")}
              onClose={() => setShowDatePicker(false)}
              onChange={setBirthDate}
            />
          </>
        )}

        <Text style={styles.formLabel}>{t("guestHoroscope.timeLabel")}</Text>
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
            <SimpleTimePicker
              visible={showTimePicker}
              value={birthTime}
              title={t("guestHoroscope.timeLabel")}
              onClose={() => setShowTimePicker(false)}
              onChange={setBirthTime}
            />
          </>
        )}

        <Text style={styles.formLabel}>{t("guestHoroscope.placeLabel")}</Text>
        <PlaceAutocompleteInput
          style={styles.textInput}
          value={birthPlace}
          onChangeText={setBirthPlace}
          placeholder={t("guestHoroscope.placePlaceholder")}
          placeholderTextColor={colors.ink[300]}
        />

        <GradientButton
          label={t("guestHoroscope.submit")}
          onPress={handleSubmit}
          loading={loading}
          style={{ marginTop: spacing.lg }}
        />
      </PremiumCard>

      <Text style={styles.noAccountNote}>{t("guestHoroscope.noAccountNote")}</Text>
    </ScrollView>
  );
}

const styles = StyleSheet.create({
  container: { flex: 1, backgroundColor: colors.cream },
  content: { padding: spacing.lg, paddingBottom: spacing.xxxl },
  title: { fontSize: 22, fontWeight: "800", color: colors.ink[900] },
  subtitle: { fontSize: 13, color: colors.ink[500], marginTop: 4, marginBottom: spacing.lg },
  card: {},

  value: { fontSize: 14, color: colors.ink[900] },

  formLabel: { fontSize: 13, fontWeight: "700", color: colors.ink[900], marginTop: spacing.md, marginBottom: 6 },
  input: { backgroundColor: colors.surfaceMuted, borderRadius: radius.sm, padding: spacing.sm + 2, borderWidth: 1, borderColor: colors.border },
  textInput: { backgroundColor: colors.surfaceMuted, borderRadius: radius.sm, padding: spacing.sm + 2, borderWidth: 1, borderColor: colors.border, fontSize: 14, color: colors.ink[900] },

  noAccountNote: { fontSize: 12, color: colors.ink[300], textAlign: "center", marginTop: spacing.lg },
});
