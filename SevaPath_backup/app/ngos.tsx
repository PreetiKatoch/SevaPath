import { Ionicons } from "@expo/vector-icons";
import { LinearGradient } from "expo-linear-gradient"; // Import this!
import { useLocalSearchParams, useRouter } from "expo-router";
import React, { useEffect, useMemo, useState } from "react";
import { ActivityIndicator, Alert, RefreshControl, ScrollView, StyleSheet, TouchableOpacity, View } from "react-native";
import { Button, Surface, Text } from "react-native-paper";
import ApiService from "../services/api.service";

type CauseKey = "gau" | "education" | "all";

type NGO = {
  id: string;
  name: string;
  cause: CauseKey;
  location: string;
  blurb: string;
};

export default function NGOsScreen() {
  const router = useRouter();
  const params = useLocalSearchParams<{ cause?: string | string[]; planet?: string | string[] }>();

  const selectedCause: CauseKey =
    Array.isArray(params.cause) && params.cause.length > 0
      ? (params.cause[0] as CauseKey)
      : (params.cause as CauseKey) || "all";

  const selectedPlanet: string | null =
    Array.isArray(params.planet) && params.planet.length > 0
      ? params.planet[0]
      : (params.planet as string) || null;

  const [ngos, setNgos] = useState<NGO[]>([]);
  const [loading, setLoading] = useState(true);
  const [refreshing, setRefreshing] = useState(false);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    loadNGOs();
  }, [selectedCause, selectedPlanet]);

  const loadNGOs = async () => {
    try {
      setLoading(true);
      setError(null);
      
      // If planet filter is present, use planet-based search
      if (selectedPlanet) {
        console.log('Searching NGOs for planet:', selectedPlanet);
        const response = await ApiService.searchNGOsByPlanet(selectedPlanet);
        
        // Handle search API response format (has results array)
        const ngoList = response.results || response;
        
        // Map API response to display format
        const mappedNGOs = ngoList.map((ngo: any) => ({
          id: ngo.id,
          name: ngo.name,
          cause: (ngo.causes && ngo.causes[0]) || 'gau',
          location: `${ngo.city}, ${ngo.state}`,
          blurb: ngo.description ? ngo.description.substring(0, 100) + '...' : 'Supporting community welfare',
        }));
        
        setNgos(mappedNGOs);
      } else {
        // Regular cause-based search
        const searchParams: any = { limit: 50 };
        
        // Add cause filter if not "all"
        if (selectedCause !== 'all') {
          searchParams.cause = selectedCause;
        }
        
        const response = await ApiService.getNGOs(searchParams);
        
        // Handle search API response format (has results array)
        const ngoList = response.results || response;
        
        // Map API response to display format
        const mappedNGOs = ngoList.map((ngo: any) => ({
          id: ngo.id,
          name: ngo.name,
          cause: (ngo.causes && ngo.causes[0]) || 'gau',
          location: `${ngo.city}, ${ngo.state}`,
          blurb: ngo.description ? ngo.description.substring(0, 100) + '...' : 'Supporting community welfare',
        }));
        
        setNgos(mappedNGOs);
      }
    } catch (error: any) {
      console.error('Failed to load NGOs:', error);
      setError(error.message || 'Failed to load NGOs');
      Alert.alert('Error', 'Failed to load NGOs. Please try again.');
    } finally {
      setLoading(false);
    }
  };

  const onRefresh = async () => {
    setRefreshing(true);
    await loadNGOs();
    setRefreshing(false);
  };

  const filteredNGOs = useMemo(() => {
    return ngos;
  }, [ngos]);

  const setCause = (cause: CauseKey) => {
    router.replace({
      pathname: "../ngos",
      params: cause === "all" ? {} : { cause },
    });
  };

  const handleDonate = (ngoId: string) => {
    router.push({
      pathname: "/donate",
      params: {
        ngoId,
        cause: selectedCause === "all" ? "gau" : selectedCause,
      },
    });
  };

  return (
    <View style={styles.container}>
      {/* 1. Rich Gradient Header */}
      <LinearGradient
        colors={["#211b3b", "#4a3b7d"]}
        start={{ x: 0, y: 0 }}
        end={{ x: 1, y: 1 }}
        style={styles.gradientHeader}
      >
        <Text variant="headlineSmall" style={styles.headerTitle}>
          {selectedPlanet ? `NGOs for ${selectedPlanet} Remedy` : 'NGOs for Your Seva'}
        </Text>
        <Text style={styles.headerSubtitle}>
          {selectedPlanet 
            ? `Supporting ${selectedPlanet} dasha remedies through verified NGOs.`
            : 'Verified partners for Gau Seva & Education.'}
        </Text>

        {/* Filter Chips inside Header - only show if not filtering by planet */}
        {!selectedPlanet && (
          <ScrollView
            horizontal
            showsHorizontalScrollIndicator={false}
            style={styles.chipScroll}
          >
            {["all", "gau", "education"].map((c) => {
              const isActive = selectedCause === c;
              return (
                <TouchableOpacity
                  key={c}
                  onPress={() => setCause(c as CauseKey)}
                  style={[
                    styles.customChip,
                    isActive ? styles.activeChip : styles.inactiveChip,
                  ]}
                >
                  <Text
                    style={[
                      styles.chipText,
                      isActive ? styles.activeChipText : styles.inactiveChipText,
                    ]}
                  >
                    {c === "all"
                      ? "All Causes"
                      : c === "gau"
                      ? "🐄 Gau Seva"
                      : "📚 Education"}
                  </Text>
                </TouchableOpacity>
              );
            })}
          </ScrollView>
        )}
      </LinearGradient>

      {/* Content List */}
      <ScrollView 
        contentContainerStyle={styles.listContent}
        refreshControl={
          <RefreshControl refreshing={refreshing} onRefresh={onRefresh} />
        }
      >
        {loading && ngos.length === 0 ? (
          <View style={styles.loadingContainer}>
            <ActivityIndicator size="large" color="#fa820b" />
            <Text style={styles.loadingText}>Loading NGOs...</Text>
          </View>
        ) : filteredNGOs.length === 0 ? (
          <View style={styles.emptyContainer}>
            <Ionicons name="search-outline" size={48} color="#ccc" />
            <Text style={styles.emptyText}>No NGOs found</Text>
          </View>
        ) : (
          filteredNGOs.map((ngo) => (
          <Surface key={ngo.id} style={styles.richCard} elevation={2}>
            <View style={styles.cardRow}>
              {/* 2. Big Icon on Left */}
              <View
                style={[
                  styles.iconBox,
                  {
                    backgroundColor:
                      ngo.cause === "gau" ? "#FFF3E0" : "#E3F2FD",
                  },
                ]}
              >
                <Text style={{ fontSize: 28 }}>
                  {ngo.cause === "gau" ? "🐄" : "🎓"}
                </Text>
              </View>

              <View style={styles.cardText}>
                <Text variant="titleMedium" style={styles.ngoName}>
                  {ngo.name}
                </Text>
                <View
                  style={{
                    flexDirection: "row",
                    alignItems: "center",
                    marginTop: 2,
                  }}
                >
                  <Ionicons name="location-sharp" size={12} color="#666" />
                  <Text style={styles.ngoLocation}> {ngo.location}</Text>
                </View>
                <Text style={styles.ngoBlurb} numberOfLines={2}>
                  {ngo.blurb}
                </Text>
              </View>
            </View>

            {/* 3. Actions Row */}
            <View style={styles.actionRow}>
              <TouchableOpacity
                onPress={() => router.push(`../ngos/${ngo.id}`)}
              >
                <Text style={styles.textLink}>Read More</Text>
              </TouchableOpacity>

              <Button
                mode="contained"
                onPress={() => handleDonate(ngo.id)}
                contentStyle={{ height: 40 }}
                labelStyle={{ fontSize: 13, fontWeight: "700" }}
                style={styles.donateBtn}
              >
                Donate
              </Button>
            </View>
          </Surface>
          ))
        )}
        <View style={{ height: 40 }} />
      </ScrollView>
    </View>
  );
}

const styles = StyleSheet.create({
  container: { flex: 1, backgroundColor: "#f5f7fa" },

  // Header Styles
  gradientHeader: {
    paddingTop: 20, // adjust for status bar
    paddingBottom: 20,
    paddingHorizontal: 20,
    borderBottomLeftRadius: 24,
    borderBottomRightRadius: 24,
  },
  headerTitle: {
    color: "#fff",
    fontWeight: "800",
    fontSize: 22,
  },
  headerSubtitle: {
    color: "#e0e0e0",
    fontSize: 14,
    marginTop: 4,
    marginBottom: 16,
  },
  chipScroll: { flexDirection: "row" },
  customChip: {
    paddingHorizontal: 16,
    paddingVertical: 8,
    borderRadius: 20,
    marginRight: 10,
    borderWidth: 1,
  },
  activeChip: {
    backgroundColor: "#fa820b",
    borderColor: "#fa820b",
  },
  inactiveChip: {
    backgroundColor: "rgba(255,255,255,0.1)",
    borderColor: "rgba(255,255,255,0.3)",
  },
  chipText: { fontSize: 13, fontWeight: "600" },
  activeChipText: { color: "#fff" },
  inactiveChipText: { color: "#e0e0e0" },

  // List Styles
  listContent: { padding: 16 },

  // Rich Card Styles
  richCard: {
    backgroundColor: "#fff",
    borderRadius: 16,
    padding: 16,
    marginBottom: 16,
    borderWidth: 1,
    borderColor: "#f0f0f0",
  },
  cardRow: {
    flexDirection: "row",
    alignItems: "flex-start",
  },
  iconBox: {
    width: 56,
    height: 56,
    borderRadius: 12,
    justifyContent: "center",
    alignItems: "center",
    marginRight: 14,
  },
  cardText: { flex: 1 },
  ngoName: { fontWeight: "700", color: "#333", fontSize: 17 },
  ngoLocation: { fontSize: 12, color: "#666", fontWeight: "500" },
  ngoBlurb: { fontSize: 13, color: "#555", marginTop: 6, lineHeight: 18 },

  actionRow: {
    flexDirection: "row",
    justifyContent: "space-between",
    alignItems: "center",
    marginTop: 16,
    paddingTop: 12,
    borderTopWidth: 1,
    borderTopColor: "#f0f0f0",
  },
  textLink: { color: "#211b3b", fontWeight: "600", fontSize: 14 },
  donateBtn: {
    backgroundColor: "#fa820b",
    borderRadius: 20,
    paddingHorizontal: 12,
  },

  loadingContainer: {
    flex: 1,
    justifyContent: 'center',
    alignItems: 'center',
    paddingVertical: 60,
  },
  loadingText: {
    marginTop: 12,
    fontSize: 14,
    color: '#666',
  },
  emptyContainer: {
    flex: 1,
    justifyContent: 'center',
    alignItems: 'center',
    paddingVertical: 60,
  },
  emptyText: {
    marginTop: 12,
    fontSize: 16,
    color: '#666',
    fontWeight: '600',
  },
});
