import React from "react";
import { ScrollView, StyleSheet, View } from "react-native";

import HomeHeader from "../_components/HomeHeader";
import ImpactCard from "../_components/ImpactCard";
import NavagrahaCard from "../_components/NavagrahaCard";
import SevaCircleCard from "../_components/SevaCircleCard";

export default function HomeScreen() {
  return (
    <ScrollView
      style={styles.container}
      contentContainerStyle={{ flexGrow: 1, paddingBottom: 30 }}
    >
      <HomeHeader />

      <View style={styles.mainContent}>
        <View style={styles.astroSection}>
          <NavagrahaCard />
        </View>

        <View style={styles.impactSection}>
          <ImpactCard />
        </View>

        <View style={styles.sevaSection}>
          <SevaCircleCard />
        </View>
      </View>
    </ScrollView>
  );
}

const styles = StyleSheet.create({
  container: {
    flex: 1,
    backgroundColor: "#FFFFFF",
    paddingHorizontal: 10,
  },
  mainContent: {
    gap: 1,
  },
  astroSection: {
    marginBottom: 8,
  },
  impactSection: {
    marginBottom: 8,
  },
  sevaSection: {},
});
