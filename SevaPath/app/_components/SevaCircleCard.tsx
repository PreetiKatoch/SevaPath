import { LinearGradient } from "expo-linear-gradient"; // Using gradient instead of image
import { useRouter } from "expo-router";
import React from "react";
import {
  Platform,
  StyleSheet,
  TouchableOpacity,
  useWindowDimensions,
  View,
} from "react-native";
import { Text } from "react-native-paper";

export default function SevaCircleCard() {
  const router = useRouter();
  const { width } = useWindowDimensions();

  // Navigate to Universal Donate with Seva Circle params
  const handleJoinSevaCircle = () => {
    router.push({
      pathname: "/donate",
      params: {
        ngoId: "seva-circle", // Special ID for Seva Circle
        amount: "50", // Default ₹50 monthly
        recurring: "monthly", // Pre-select recurring
        from: "seva-circle", // Track source
      },
    });
  };

  return (
    <View style={styles.cardContainer}>
      <View style={styles.card}>
        {/* Replaced ImageBackground with 'Growth Green' Gradient */}
        <LinearGradient
          colors={["#11340e", "#1e5e28", "#4caf50"]} // Deep green to vibrant leaf green
          start={{ x: 0, y: 0 }}
          end={{ x: 1, y: 1 }}
          style={styles.gradientContainer}
        >
          {/* Content Container */}
          <View style={styles.contentContainer}>
            <View style={styles.textContainer}>
              <Text style={styles.title}>Seva Circle</Text>
              <Text style={styles.subtitle}>
                Join a monthly giving circle and create steady impact.
              </Text>
            </View>

            {/* CTA Button */}
            <TouchableOpacity
              activeOpacity={0.7}
              style={styles.ctaButton}
              onPress={handleJoinSevaCircle}
            >
              <Text style={styles.ctaText}>Start monthly Seva from ₹50</Text>
            </TouchableOpacity>
          </View>
        </LinearGradient>
      </View>
    </View>
  );
}

const styles = StyleSheet.create({
  cardContainer: {
    // Ensures the card doesn't stretch too wide on Web
    alignSelf: "center",
    width: "100%",
    maxWidth: Platform.OS === "web" ? "100%" : undefined,
  },
  card: {
    borderRadius: 16,
    elevation: 4,
    shadowColor: "#093824",
    shadowOffset: { width: 0, height: 2 },
    shadowOpacity: 0.25,
    shadowRadius: 8,
    overflow: "hidden",
  },
  gradientContainer: {
    flex: 1,
    minHeight: 220, // Slightly reduced height since no heavy image to show
    padding: 20,
    justifyContent: "center",
  },
  contentContainer: {
    flex: 1,
    justifyContent: "space-between",
    flexDirection: Platform.OS === "web" ? "row" : "column", // Web: Side-by-side, Mobile: Stacked
    alignItems: Platform.OS === "web" ? "center" : "stretch",
  },
  textContainer: {
    flex: 1,
    justifyContent: "center",
    marginBottom: Platform.OS === "web" ? 0 : 20, // Add space on mobile
    marginRight: Platform.OS === "web" ? 20 : 0, // Add space on web
  },
  title: {
    color: "#fefefe",
    fontSize: 24,
    fontWeight: "800",
    textAlign: "left", // Changed to left for better readability
    marginBottom: 8,
  },
  subtitle: {
    color: "rgba(254, 254, 254, 0.95)",
    fontSize: 15,
    fontWeight: "600",
    textAlign: "left",
    lineHeight: 22,
    maxWidth: Platform.OS === "web" ? 400 : undefined,
  },
  ctaButton: {
    backgroundColor: "rgba(0, 0, 0, 0.25)", // Dark semi-transparent
    borderRadius: 25,
    paddingVertical: 14,
    paddingHorizontal: 24,
    borderWidth: 1,
    borderColor: "rgba(255, 255, 255, 0.3)",
    alignSelf: Platform.OS === "web" ? "center" : "flex-end", // Web: Center, Mobile: Right
    minWidth: 200,
  },
  ctaText: {
    color: "#f9f7f6",
    fontWeight: "700",
    fontSize: 15,
    textAlign: "center",
  },
});
