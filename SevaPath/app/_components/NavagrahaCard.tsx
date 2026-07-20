import { Ionicons } from "@expo/vector-icons";
import AsyncStorage from "@react-native-async-storage/async-storage";
import { LinearGradient } from "expo-linear-gradient";
import { useFocusEffect, useRouter } from "expo-router";
import React, { useCallback, useEffect, useRef, useState } from "react";
import {
  Image,
  ScrollView as RNScrollView,
  StyleSheet,
  TouchableOpacity,
  View,
  useWindowDimensions,
} from "react-native";
import { Card, Text } from "react-native-paper";

const grahas = [
  "Surya",
  "Chandra",
  "Mangal",
  "Budh",
  "Guru",
  "Shukra",
  "Shani",
  "Rahu",
  "Ketu",
];

// ... (Keep your grahaIcons and grahaHindi objects exactly the same) ...
const grahaIcons: Record<string, any> = {
  Surya: require("../../assets/images/grahas/surya.png"),
  Chandra: require("../../assets/images/grahas/chandra.png"),
  Mangal: require("../../assets/images/grahas/mangal.png"),
  Budh: require("../../assets/images/grahas/budh.png"),
  Guru: require("../../assets/images/grahas/guru.png"),
  Shukra: require("../../assets/images/grahas/shukra.png"),
  Shani: require("../../assets/images/grahas/shani.png"),
  Rahu: require("../../assets/images/grahas/rahu.png"),
  Ketu: require("../../assets/images/grahas/ketu.png"),
};

const grahaHindi: Record<string, string> = {
  Surya: "सूर्य",
  Chandra: "चन्द्र",
  Mangal: "मंगल",
  Budh: "बुध",
  Guru: "गुरु",
  Shukra: "शुक्र",
  Shani: "शनि",
  Rahu: "राहु",
  Ketu: "केतु",
};

export default function NavagrahaCard() {
  const router = useRouter();
  const { width } = useWindowDimensions(); // Get screen width
  const [isLoggedIn, setIsLoggedIn] = useState(false);
  const grahaScrollRef = useRef<RNScrollView | null>(null);
  const [grahaIndex, setGrahaIndex] = useState(0);

  // 3. Logic: If screen is wide (> 800px), disable carousel & show grid
  const isWebWide = width > 800;

  // 4. Fix: Item width = 60 (width) + 38 (margin) = 98
  const ITEM_WIDTH = 98;

  useFocusEffect(
    useCallback(() => {
      const checkLogin = async () => {
        const token = await AsyncStorage.getItem("userToken");
        setIsLoggedIn(!!token);
      };
      checkLogin();
    }, [])
  );

  useEffect(() => {
    // 5. Only run auto-scroll if NOT on a wide web screen
    if (isWebWide) return;

    const id = setInterval(() => {
      setGrahaIndex((prev) => {
        const next = (prev + 1) % grahas.length;
        grahaScrollRef.current?.scrollTo({
          x: next * ITEM_WIDTH,
          y: 0,
          animated: true,
        });
        return next;
      });
    }, 2200);

    return () => clearInterval(id);
  }, [isWebWide]);

  const handleOpenRemedy = (name: string) => {
    router.push(`/navgraha-remedies?graha=${encodeURIComponent(name)}`);
  };

  return (
    <Card style={styles.card}>
      <LinearGradient
        colors={["#211b3b", "#483b81", "#fa820b"]}
        start={{ x: 0, y: 0 }}
        end={{ x: 0.8, y: 1 }}
        style={styles.gradientContainer}
      >
        <View style={styles.header}>
          <Text variant="titleMedium" style={styles.title}>
            Navagraha Seva
          </Text>
          <Text style={styles.subtitle}>
            Choose your Graha and offer Daan for balance.
          </Text>
        </View>

        {/* 6. Layout Wrapper */}
        <View style={styles.carouselWrapper}>
          {/* WEB MODE: Simple Centered Row (No Scroll) */}
          {isWebWide ? (
            <View style={styles.webGridContainer}>
              {grahas.map((name) => (
                <TouchableOpacity
                  key={name}
                  activeOpacity={0.7}
                  style={styles.grahaItemWeb} // New Web Style
                  onPress={() => handleOpenRemedy(name)}
                >
                  <View style={styles.grahaCircle}>
                    <Image
                      source={grahaIcons[name]}
                      style={styles.grahaImage}
                      resizeMode="cover"
                    />
                    <Text style={styles.grahaHindi}>{grahaHindi[name]}</Text>
                  </View>
                  <Text style={styles.grahaLabel}>{name}</Text>
                </TouchableOpacity>
              ))}
            </View>
          ) : (
            /* MOBILE MODE: Auto-Scroll Carousel */
            <View style={styles.carouselRow}>
              <Ionicons
                name="chevron-back"
                size={20}
                color="#FFF"
                style={{ marginRight: 4 }}
              />

              <RNScrollView
                ref={grahaScrollRef}
                horizontal
                showsHorizontalScrollIndicator={false}
                style={{ flex: 1 }}
                contentContainerStyle={{ paddingRight: 4 }}
                scrollEventThrottle={20}
              >
                <View style={{ flexDirection: "row" }}>
                  {grahas.map((name) => (
                    <TouchableOpacity
                      key={name}
                      activeOpacity={0.9}
                      style={styles.grahaItem}
                      onPress={() => handleOpenRemedy(name)}
                    >
                      <View style={styles.grahaCircle}>
                        <Image
                          source={grahaIcons[name]}
                          style={styles.grahaImage}
                          resizeMode="cover"
                        />
                        <Text style={styles.grahaHindi}>
                          {grahaHindi[name]}
                        </Text>
                      </View>
                      <Text style={styles.grahaLabel} numberOfLines={1}>
                        {name}
                      </Text>
                    </TouchableOpacity>
                  ))}
                </View>
              </RNScrollView>

              <Ionicons
                name="chevron-forward"
                size={20}
                color="#FFF"
                style={{ marginLeft: 4 }}
              />
            </View>
          )}
        </View>

        <View style={styles.ctaWrapper}>
          <TouchableOpacity
            onPress={() =>
              isLoggedIn
                ? router.push("/(tabs)/my-seva")
                : router.push("/SignInContent")
            }
            style={styles.ctaButton}
          >
            <Text style={styles.ctaText}>
              {isLoggedIn
                ? "Show my Graha remedy"
                : "Login for my Graha remedy"}
            </Text>
          </TouchableOpacity>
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
    // On web, you might want a max width so it doesn't stretch infinitely
    // maxWidth: Platform.OS === "web" ? "100%" : undefined,
    alignSelf: "center",
    width: "100%",
  },
  gradientContainer: {
    flex: 1,
    padding: 16,
  },
  header: {
    marginBottom: 20, // Increased for web breathability
  },
  title: {
    color: "#FFF",
    fontWeight: "700",
    fontSize: 20,
    textAlign: "center",
  },
  subtitle: {
    color: "#f4f3f3ff",
    fontSize: 14,
    marginTop: 10,
    textAlign: "center",
  },
  carouselWrapper: {
    marginVertical: 4,
    // minHeight: 110, // Ensure height for web
  },
  carouselRow: {
    flexDirection: "row",
    alignItems: "center",
  },

  // --- New Web Styles ---
  webGridContainer: {
    flexDirection: "row",
    flexWrap: "wrap", // Allows items to wrap if screen is medium
    justifyContent: "space-evenly", // Spreads them out to cover page
    alignItems: "center",
    width: "100%",
  },
  grahaItemWeb: {
    alignItems: "center",
    width: 80, // Slightly wider hit area on web
    marginBottom: 15, // Spacing for wrapped rows
  },
  // ----------------------

  grahaItem: {
    alignItems: "center",
    width: 60,
    marginRight: 38, // Fixed math: 60+38 = 98px item width
  },
  grahaCircle: {
    width: 70,
    height: 70,
    borderRadius: 40,
    backgroundColor: "rgba(255,255,255,0.15)",
    borderWidth: 0.5,
    borderColor: "rgba(255,255,255,0.7)",
    justifyContent: "center",
    alignItems: "center",
    overflow: "hidden",
  },
  grahaImage: {
    width: "100%",
    height: "100%",
    position: "absolute",
  },
  grahaHindi: {
    color: "#FFF",
    fontSize: 12,
    fontWeight: "800",
    textShadowColor: "rgba(0,0,0,0.6)",
    textShadowOffset: { width: 0, height: 1 },
    textShadowRadius: 2,
  },
  grahaLabel: {
    color: "#f4f3f3ff",
    fontSize: 11,
    marginTop: 4,
    fontWeight: "600",
  },
  ctaWrapper: {
    marginTop: 10,
  },
  ctaButton: {
    borderColor: "rgba(255, 255, 255, 0.4)",
    paddingVertical: 10,
    alignItems: "center",
    justifyContent: "center",
    marginTop: 10,
    alignSelf: "center",
    backgroundColor: "rgba(0, 0, 0, 0.2)",
    borderWidth: 1,
    borderRadius: 20,
    paddingHorizontal: 20,
    minWidth: 200, // Ensure clickable area on web
  },
  ctaText: {
    color: "#FFF",
    fontWeight: "500",
    fontSize: 16,
  },
});
