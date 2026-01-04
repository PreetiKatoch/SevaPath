import { Ionicons } from "@expo/vector-icons";
import { useNavigation } from "expo-router";
import React from "react";
import {
  ImageBackground,
  Linking,
  Platform,
  ScrollView,
  StatusBar,
  StyleSheet,
  Text,
  TouchableOpacity,
  View,
} from "react-native";

export default function AboutDigiSeva() {
  const navigation = useNavigation();

  const openWebsite = () =>
    Linking.openURL("https://www.linkedin.com/in/vinay-jamwal-7739251/");

  return (
    <View style={styles.container}>
      {/* 1. HERO IMAGE BACKGROUND (Top 35%) */}
      <ImageBackground
        // You can change this URL to a local image: require('../assets/images/about-hero.jpg')
        source={{
          uri: "https://images.unsplash.com/photo-1532629345422-7515f3d16bb6?auto=format&fit=crop&q=80",
        }}
        style={styles.heroBackground}
        imageStyle={{ opacity: 0.6 }}
      >
        <View style={styles.overlay}>
          {/* Back Button */}
          <TouchableOpacity
            onPress={() => navigation.goBack()}
            style={styles.headerNav}
          >
            <Ionicons name="arrow-back" size={28} color="#fff" />
          </TouchableOpacity>

          {/* Title Text */}
          <View style={styles.headerTitles}>
            <Text style={styles.appTitle}>DigiSeva</Text>
            <Text style={styles.appSubtitle}>Bridging Tech & Tradition</Text>
          </View>
        </View>
      </ImageBackground>

      {/* 2. WHITE FLOATING SHEET (Bottom 75%) */}
      <View style={styles.sheetContainer}>
        <ScrollView
          contentContainerStyle={styles.scrollContent}
          showsVerticalScrollIndicator={false}
        >
          {/* Section: Who We Are */}
          <View style={styles.textSection}>
            <Text style={styles.sectionHeader}>Who We Are</Text>
            <Text style={styles.bodyText}>
              DigiSeva is a modern platform dedicated to simplifying
              philanthropy. We bridge the gap between donors and meaningful
              causes like AnnaDaan and GauSeva through transparent technology.
            </Text>
          </View>

          {/* Feature Grid (3 Icons) */}
          <View style={styles.featureGrid}>
            <FeatureItem icon="shield-checkmark-outline" label="Trusted" />
            <FeatureItem icon="flash-outline" label="Fast" />
            <FeatureItem icon="people-outline" label="Community" />
          </View>

          {/* Section: Our Vision */}
          <View style={styles.textSection}>
            <Text style={styles.sectionHeader}>Our Vision</Text>
            <Text style={styles.bodyText}>
              To empower every individual to make a difference instantly,
              regardless of location, ensuring 100% of support reaches those in
              need.
            </Text>
          </View>

          {/* CTA Button */}
          <TouchableOpacity style={styles.ctaButton} onPress={openWebsite}>
            <Text style={styles.ctaText}>Visit Our Website</Text>
            <Ionicons
              name="arrow-forward"
              size={20}
              color="#fff"
              style={{ marginLeft: 8 }}
            />
          </TouchableOpacity>

          <Text style={styles.versionText}>v1.0.0 • Made with ❤️</Text>
          {/* Extra padding for bottom safe area */}
          <View style={{ height: 40 }} />
        </ScrollView>
      </View>
    </View>
  );
}

// -- Helper Component for the Icons --
const FeatureItem = ({ icon, label }: { icon: string; label: string }) => (
  <View style={styles.featureItem}>
    <View style={styles.iconCircle}>
      <Ionicons name={icon as any} size={28} color="#211b3b" />
    </View>
    <Text style={styles.featureLabel}>{label}</Text>
  </View>
);

// -- STYLES --
const styles = StyleSheet.create({
  container: {
    flex: 1,
    backgroundColor: "#211b3b",
  },
  heroBackground: {
    height: 300,
    width: "100%",
    justifyContent: "flex-end",
  },
  overlay: {
    ...StyleSheet.absoluteFillObject,
    backgroundColor: "rgba(33, 27, 59, 0.5)",
    padding: 24,
    justifyContent: "space-between",
  },
  headerNav: {
    marginTop:
      Platform.OS === "android" ? (StatusBar.currentHeight || 0) + 10 : 50,
    marginLeft: 20,
  },
  headerTitles: {
    marginBottom: 40,
  },
  appTitle: {
    fontSize: 34,
    fontWeight: "800",
    color: "#ffffff",
  },
  appSubtitle: {
    fontSize: 16,
    color: "#d1d1d1",
    marginTop: 4,
    fontWeight: "500",
  },
  sheetContainer: {
    flex: 1,
    backgroundColor: "#ffffff",
    marginTop: -30, // <--- This creates the overlap effect
    borderTopLeftRadius: 30,
    borderTopRightRadius: 30,
    overflow: "hidden",
  },
  scrollContent: {
    padding: 24,
    paddingTop: 32,
  },
  textSection: {
    marginBottom: 28,
  },
  sectionHeader: {
    fontSize: 20,
    fontWeight: "700",
    color: "#211b3b",
    marginBottom: 10,
  },
  bodyText: {
    fontSize: 16,
    color: "#555555",
    lineHeight: 24,
  },
  featureGrid: {
    flexDirection: "row",
    justifyContent: "space-between",
    marginBottom: 32,
    paddingHorizontal: 10,
  },
  featureItem: {
    alignItems: "center",
  },
  iconCircle: {
    width: 60,
    height: 60,
    borderRadius: 30,
    backgroundColor: "#f3f2f7",
    justifyContent: "center",
    alignItems: "center",
    marginBottom: 8,
  },
  featureLabel: {
    fontSize: 14,
    fontWeight: "600",
    color: "#333",
  },
  ctaButton: {
    backgroundColor: "#211b3b",
    borderRadius: 16,
    paddingVertical: 18,
    flexDirection: "row",
    justifyContent: "center",
    alignItems: "center",
    elevation: 6,
    shadowColor: "#211b3b",
    shadowOffset: { width: 0, height: 4 },
    shadowOpacity: 0.3,
    shadowRadius: 10,
  },
  ctaText: {
    color: "#fff",
    fontSize: 18,
    fontWeight: "600",
  },
  versionText: {
    textAlign: "center",
    marginTop: 24,
    color: "#aaa",
    fontSize: 12,
  },
});
