import { LinearGradient } from "expo-linear-gradient"; // Using gradient instead of image
import { useRouter } from "expo-router";
import React from "react";
import {
  Image, // Import for web responsiveness
  Platform,
  ScrollView as RNScrollView,
  StyleSheet,
  TouchableOpacity,
  View,
  useWindowDimensions, // Import for web responsiveness
} from "react-native";
import { Button, Card, Text } from "react-native-paper";

const causes = [
  {
    key: "annadaan",
    label: "AnnaDaan",
    image: require("../../assets/images/annadaan.png"),
  },
  {
    key: "gauseva",
    label: "GauSeva",
    image: require("../../assets/images/gauseva.png"),
  },
  {
    key: "vidyadaan",
    label: "VidyaDaan",
    image: require("../../assets/images/vidyadaan.png"),
  },
  {
    key: "vastradaan",
    label: "VastraDaan",
    image: require("../../assets/images/vastradaan.png"),
  },
  {
    key: "elderly",
    label: "Elderly",
    image: require("../../assets/images/elderly.png"),
  },
  {
    key: "health",
    label: "Health",
    image: require("../../assets/images/health.png"),
  },
  {
    key: "disaster",
    label: "Disaster",
    image: require("../../assets/images/disaster.png"),
  },
  {
    key: "needy",
    label: "Needy",
    image: require("../../assets/images/needy2.png"),
  },
];

export default function ChooseCauseCard() {
  const router = useRouter();
  const { width } = useWindowDimensions();

  // Logic: Switch to grid if screen is wider than 800px
  const isWebWide = width > 800;

  const handlePressCause = (key: string) => {
    const causeMap: Record<string, "gau" | "education" | "all"> = {
      annadaan: "gau",
      gauseva: "gau",
      vidyadaan: "education",
      vastradaan: "education",
      elderly: "all",
      health: "all",
      disaster: "all",
      needy: "all",
    };

    const mapped = causeMap[key] ?? "all";

    if (mapped === "all") {
      router.push("../ngos");
    } else {
      router.push(`../ngos?cause=${mapped}`);
    }
  };

  return (
    <Card style={styles.card}>
      {/* Replaced ImageBackground with Linear Gradient (Warm/Earth Tones for Seva) */}
      <LinearGradient
        colors={["#705121", "#92481d", "#5a3a1a"]} // Earthy orange-brown mix
        start={{ x: 0, y: 0 }}
        end={{ x: 1, y: 1 }}
        style={styles.gradientContainer}
      >
        <View style={styles.inner}>
          {/* Title + subtitle */}
          <View style={styles.header}>
            <Text variant="titleMedium" style={styles.title}>
              Choose your cause
            </Text>
            <Text style={styles.subtitle}>
              Swipe to pick a Seva and see supporting NGOs.
            </Text>
          </View>

          {/* Wrapper for Items */}
          <View style={styles.carouselWrapper}>
            {/* WEB MODE: Grid Layout (No Arrows, Spaced Out) */}
            {isWebWide ? (
              <View style={styles.webGridContainer}>
                {causes.map((cause) => (
                  <TouchableOpacity
                    key={cause.key}
                    activeOpacity={0.7}
                    onPress={() => handlePressCause(cause.key)}
                    style={styles.causeItemWeb}
                  >
                    <View style={styles.causeCircle}>
                      <Image
                        source={cause.image}
                        style={styles.causeImage}
                        resizeMode="cover"
                      />
                    </View>
                    <Text style={styles.causeLabel} numberOfLines={1}>
                      {cause.label}
                    </Text>
                  </TouchableOpacity>
                ))}
              </View>
            ) : (
              /* MOBILE MODE: Horizontal Scroll (Arrows Removed) */
              <View style={styles.carouselRow}>
                <RNScrollView
                  horizontal
                  showsHorizontalScrollIndicator={false}
                  style={{ flex: 1 }}
                  contentContainerStyle={{ paddingRight: 8 }}
                >
                  <View style={{ flexDirection: "row" }}>
                    {causes.map((cause) => (
                      <TouchableOpacity
                        key={cause.key}
                        activeOpacity={0.9}
                        onPress={() => handlePressCause(cause.key)}
                        style={styles.causeItem}
                      >
                        <View style={styles.causeCircle}>
                          <Image
                            source={cause.image}
                            style={styles.causeImage}
                            resizeMode="cover"
                          />
                        </View>
                        <Text style={styles.causeLabel} numberOfLines={1}>
                          {cause.label}
                        </Text>
                      </TouchableOpacity>
                    ))}
                  </View>
                </RNScrollView>
              </View>
            )}
          </View>

          {/* Browse NGOs button */}
          <Button
            mode="text"
            compact
            textColor="#E8F5E9"
            onPress={() => router.push("../ngos")}
            style={styles.browseButton}
            labelStyle={{ fontSize: 16 }}
          >
            Browse all NGOs
          </Button>
        </View>
      </LinearGradient>
    </Card>
  );
}

const styles = StyleSheet.create({
  card: {
    borderRadius: 16,
    overflow: "hidden",
    elevation: 3,
    // Ensures card doesn't stretch infinitely on web
    maxWidth: Platform.OS === "web" ? "100%" : undefined,
    alignSelf: "center",
    width: "100%",
  },
  gradientContainer: {
    flex: 1,
  },
  inner: {
    paddingHorizontal: 16,
    paddingVertical: 14,
  },
  header: {
    marginBottom: 6,
    alignItems: "center",
  },
  title: {
    color: "#FFF",
    fontWeight: "700",
    fontSize: 20,
    textAlign: "left",
  },
  subtitle: {
    color: "#E8F5E9",
    fontSize: 15,
    marginTop: 10,
    textAlign: "center",
  },
  carouselWrapper: {
    marginTop: 20,
    marginBottom: 6,
    // minHeight: 90, // Stability for web layout
  },

  // --- Web Styles ---
  webGridContainer: {
    flexDirection: "row",
    flexWrap: "wrap",
    justifyContent: "space-evenly",
    width: "100%",
  },
  causeItemWeb: {
    alignItems: "center",
    width: 80,
    marginBottom: 16,
  },
  // ------------------

  carouselRow: {
    flexDirection: "row",
    alignItems: "center",
  },
  causeItem: {
    alignItems: "center",
    width: 80,
    marginRight: 26,
  },
  causeCircle: {
    width: 70,
    height: 70,
    borderRadius: 34,
    overflow: "hidden",
    borderWidth: 0.5,
    borderColor: "rgba(255,255,255,0.7)",
    backgroundColor: "rgba(255,255,255,0.1)",
    justifyContent: "center",
    alignItems: "center",
  },
  causeImage: {
    width: "100%",
    height: "100%",
  },
  causeLabel: {
    marginTop: 6,
    color: "#FFF",
    fontSize: 12,
    fontWeight: "500",
    textAlign: "center",
  },
  browseButton: {
    marginTop: 10,
    alignSelf: "center",
    backgroundColor: "rgba(0, 0, 0, 0.2)", // Consistent with Navagraha card
    borderColor: "rgba(255, 255, 255, 0.4)",
    borderWidth: 1,
    borderRadius: 20,
    paddingHorizontal: 20,
  },
});
