import { Ionicons } from "@expo/vector-icons";
import { useLocalSearchParams, useRouter } from "expo-router";
import React, { useEffect, useRef, useState } from "react";
import {
  Image,
  LayoutChangeEvent,
  Text as RNText,
  ScrollView,
  StyleSheet,
  TouchableOpacity,
  View,
} from "react-native";
import { Button, Text } from "react-native-paper";

import { GRAHAS, GrahaKey } from "./staticdata/aboutgrahas";

export default function NavagrahaRemediesScreen() {
  const router = useRouter();
  const params = useLocalSearchParams<{ graha?: string }>();
  const [activeGraha, setActiveGraha] = useState<GrahaKey | null>(null);

  const scrollRef = useRef<ScrollView | null>(null);
  const sectionPositions = useRef<Record<string, number>>({});

  useEffect(() => {
    if (params.graha) {
      const key = params.graha as GrahaKey;
      setActiveGraha(key);
      scrollToGraha(key);
    }
  }, [params.graha]);

  const scrollToGraha = (key: GrahaKey) => {
    setTimeout(() => {
      const y = sectionPositions.current[key];
      if (y !== undefined && scrollRef.current) {
        // FIX: Increased offset to 140 to account for Sticky Header + Padding
        scrollRef.current.scrollTo({ y: Math.max(0, y - 140), animated: true });
      }
    }, 400); // Slightly longer delay to ensure layout is ready
  };

  const handleChipPress = (key: GrahaKey) => {
    setActiveGraha(key);
    scrollToGraha(key);
    router.setParams({ graha: key });
  };

  const onSectionLayout = (key: GrahaKey) => (e: LayoutChangeEvent) => {
    sectionPositions.current[key] = e.nativeEvent.layout.y;
  };

  return (
    <View style={styles.container}>
      <ScrollView
        ref={scrollRef}
        contentContainerStyle={styles.content}
        showsVerticalScrollIndicator={false}
        stickyHeaderIndices={[1]}
      >
        {/* Hero Header */}
        <View style={styles.heroCard}>
          <RNText style={styles.heroTag}>Strengthen Your Grahas</RNText>
          <Text variant="headlineSmall" style={styles.heroTitle}>
            Navagraha Remedies
          </Text>
          <RNText style={styles.heroSubtitle}>
            Match each Graha to practical Seva you can support through DigiSeva.
          </RNText>
        </View>

        {/* Sticky Chip Row */}
        <View style={styles.stickyHeaderContainer}>
          <ScrollView
            horizontal
            showsHorizontalScrollIndicator={false}
            style={styles.chipRow}
            contentContainerStyle={{
              paddingHorizontal: 4,
              paddingVertical: 10,
            }}
          >
            {GRAHAS.map((g) => {
              const isActive = activeGraha === g.key;
              return (
                <TouchableOpacity
                  key={g.key}
                  onPress={() => handleChipPress(g.key)}
                  style={[
                    styles.chip,
                    isActive ? styles.chipActive : styles.chipInactive,
                    isActive && { borderColor: g.chipColor },
                  ]}
                >
                  <RNText
                    style={[
                      styles.chipLabel,
                      isActive
                        ? styles.chipLabelActive
                        : styles.chipLabelInactive,
                    ]}
                  >
                    {g.key}
                  </RNText>
                </TouchableOpacity>
              );
            })}
          </ScrollView>
        </View>

        {/* Mapped Graha Sections */}
        {GRAHAS.map((g) => {
          const isActive = activeGraha === g.key;
          return (
            <View
              key={g.key}
              onLayout={onSectionLayout(g.key)}
              style={[
                styles.grahaSection,
                isActive && {
                  borderColor: "rgba(255,255,255,0.3)",
                  backgroundColor: "#1e1a3d",
                },
              ]}
            >
              <View style={styles.grahaHeaderRow}>
                <View style={styles.grahaIconWrapper}>
                  <Image source={g.icon} style={styles.grahaIconImage} />
                </View>

                <View style={{ flex: 1 }}>
                  <View
                    style={{
                      flexDirection: "row",
                      justifyContent: "space-between",
                      alignItems: "center",
                    }}
                  >
                    <Text variant="titleMedium" style={styles.grahaTitle}>
                      {g.key} ({g.hindi})
                    </Text>
                    {isActive && (
                      <Ionicons
                        name="checkmark-circle"
                        size={18}
                        color={g.chipColor}
                      />
                    )}
                  </View>
                  <RNText style={styles.grahaTheme}>{g.theme}</RNText>
                </View>
              </View>

              <RNText style={styles.remedyText}>{g.longRemedy}</RNText>

              <Button
                mode="outlined"
                onPress={() => router.push(`/ngos?graha=${g.key}`)}
                style={styles.commonButton}
                contentStyle={{ height: 44 }}
                labelStyle={styles.commonButtonLabel}
                theme={{ colors: { outline: "rgba(255,255,255,0.2)" } }}
              >
                Donate for {g.key} Seva
              </Button>
            </View>
          );
        })}

        <View style={{ height: 80 }} />
      </ScrollView>
    </View>
  );
}

const styles = StyleSheet.create({
  container: {
    flex: 1,
    backgroundColor: "#050316",
  },
  content: {
    paddingHorizontal: 16,
    paddingTop: 16,
  },
  heroCard: {
    backgroundColor: "#151329",
    borderRadius: 20,
    padding: 20,
    marginBottom: 10,
    borderWidth: 1,
    borderColor: "rgba(255,255,255,0.08)",
  },
  heroTag: {
    color: "#a5b4fc",
    fontSize: 10,
    textTransform: "uppercase",
    letterSpacing: 1,
    marginBottom: 4,
  },
  heroTitle: { color: "#f9fafb", fontWeight: "700" },
  heroSubtitle: { color: "#9ca3af", fontSize: 13, marginTop: 4 },
  stickyHeaderContainer: {
    backgroundColor: "#050316",
    marginHorizontal: -16,
    paddingHorizontal: 16,
    marginBottom: 10,
    zIndex: 10,
    // Add shadow to separate header from content
    shadowColor: "#000",
    shadowOffset: { width: 0, height: 4 },
    shadowOpacity: 0.3,
    shadowRadius: 4,
    elevation: 5,
  },
  chipRow: {},
  chip: {
    paddingHorizontal: 16,
    paddingVertical: 8,
    borderRadius: 30,
    marginRight: 8,
    borderWidth: 1,
    justifyContent: "center",
    alignItems: "center",
  },
  chipInactive: {
    backgroundColor: "rgba(255,255,255,0.05)",
    borderColor: "rgba(255,255,255,0.1)",
  },
  chipActive: {
    backgroundColor: "rgba(255,255,255,0.15)",
  },
  chipLabel: { fontSize: 13, fontWeight: "600" },
  chipLabelInactive: { color: "#888" },
  chipLabelActive: { color: "#FFF" },
  grahaSection: {
    marginBottom: 16,
    padding: 16,
    borderRadius: 20,
    backgroundColor: "#120f26",
    borderWidth: 1,
    borderColor: "rgba(255,255,255,0.05)",
  },
  grahaHeaderRow: {
    flexDirection: "row",
    alignItems: "center",
    marginBottom: 12,
  },
  grahaIconWrapper: {
    width: 48,
    height: 48,
    borderRadius: 24,
    marginRight: 14,
    overflow: "hidden",
    borderWidth: 1,
    borderColor: "rgba(255,255,255,0.2)",
    backgroundColor: "#000",
  },
  grahaIconImage: { width: "100%", height: "100%", opacity: 0.9 },
  grahaTitle: { color: "#fff", fontWeight: "700", fontSize: 16 },
  grahaTheme: { color: "#aaa", fontSize: 13 },
  remedyText: { color: "#ddd", fontSize: 14, lineHeight: 22, marginBottom: 16 },
  commonButton: {
    backgroundColor: "rgba(255, 255, 255, 0.08)",
    borderRadius: 20,
    borderColor: "rgba(255,255,255,0.15)",
    borderWidth: 1,
    alignSelf: "flex-start",
    paddingHorizontal: 16,
    marginTop: 8,
  },
  commonButtonLabel: {
    color: "#e0e0e0",
    fontSize: 14,
    fontWeight: "600",
    textTransform: "none",
  },
});
