import React from "react";
import { ScrollView, StyleSheet, Text, View } from "react-native";
import { useRouter } from "expo-router";
import { useTranslation } from "react-i18next";

import PlanetAvatar from "@/components/ui/PlanetAvatar";
import { GRAHAS } from "@/app/staticdata/aboutgrahas";
import { colors, spacing } from "@/constants/sevapath-theme";

export default function AllPlanetsScreen() {
  const router = useRouter();
  const { t } = useTranslation("home");

  return (
    <ScrollView style={styles.container} contentContainerStyle={styles.content}>
      <Text style={styles.title}>{t("allPlanets")}</Text>
      <View style={styles.grid}>
        {GRAHAS.map((g) => (
          <PlanetAvatar
            key={g.key}
            grahaKey={g.key}
            icon={g.icon}
            chipColor={g.chipColor}
            size={72}
            onPress={() => router.push(`/planet/${g.key}`)}
          />
        ))}
      </View>
    </ScrollView>
  );
}

const styles = StyleSheet.create({
  container: { flex: 1, backgroundColor: colors.cream },
  content: { padding: spacing.lg, paddingBottom: spacing.xxxl },
  title: { fontSize: 22, fontWeight: "800", color: colors.ink[900], marginBottom: spacing.lg },
  grid: { flexDirection: "row", flexWrap: "wrap", gap: spacing.lg },
});
