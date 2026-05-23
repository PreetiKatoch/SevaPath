import AsyncStorage from "@react-native-async-storage/async-storage";
import { LinearGradient } from "expo-linear-gradient";
import { useFocusEffect } from "expo-router";
import React, { useCallback, useState } from "react";
import {
  ActivityIndicator,
  ImageBackground,
  StyleSheet,
  Text,
  TouchableOpacity,
  View,
  TextInput,
  Alert,
  Platform,
  ScrollView,
} from "react-native";
import SignInContent from "../SignInContent";
import ApiService from "../../services/api.service";

// Conditionally import DateTimePicker only for native platforms
let DateTimePicker: any = null;
if (Platform.OS !== 'web') {
  DateTimePicker = require('@react-native-community/datetimepicker').default;
}

export default function ProfileScreen() {
  const [loading, setLoading] = useState(true);
  const [hasToken, setHasToken] = useState(false);
  const [email, setEmail] = useState<string | null>(null);
  const [panName, setPanName] = useState("");
  const [wants80G, setWants80G] = useState(false);
  const [profile, setProfile] = useState<any>(null);
  const [stats, setStats] = useState({ donations: 0, total: 0 });
  
  // Birth details state
  const [showBirthDetails, setShowBirthDetails] = useState(false);
  const [hasBirthDetails, setHasBirthDetails] = useState(false);
  const [birthDetails, setBirthDetails] = useState<any>(null);
  const [editingBirthDetails, setEditingBirthDetails] = useState(false);
  const [savingBirthDetails, setSavingBirthDetails] = useState(false);
  
  // Birth details form state
  const [birthDate, setBirthDate] = useState(new Date());
  const [birthTime, setBirthTime] = useState(new Date());
  const [birthPlace, setBirthPlace] = useState("");
  const [showDatePicker, setShowDatePicker] = useState(false);
  const [showTimePicker, setShowTimePicker] = useState(false);

  useFocusEffect(
    useCallback(() => {
      checkAuth();
    }, [])
  );

  const checkAuth = async () => {
    try {
      const token = await AsyncStorage.getItem("userToken");
      setHasToken(!!token);

      if (token) {
        await loadProfile();
        await loadBirthDetails();
        
        // Check if we should show birth details prompt
        const showPrompt = await AsyncStorage.getItem('showBirthDetailsPrompt');
        if (showPrompt === 'true') {
          setShowBirthDetails(true);
          setEditingBirthDetails(true);
          await AsyncStorage.removeItem('showBirthDetailsPrompt');
        }
      }
    } finally {
      setLoading(false);
    }
  };

  const loadProfile = async () => {
    try {
      setLoading(true);
      
      // Load profile
      const profileData = await ApiService.getDonorProfile();
      setProfile(profileData);
      setEmail(profileData.email);
      
      // Load donation stats
      const donationsResponse = await ApiService.getDonationHistory({ limit: 1000 });
      // Handle both array and paginated response
      const donations = Array.isArray(donationsResponse) ? donationsResponse : (donationsResponse.donations || []);
      const totalAmount = donations.reduce((sum: number, d: any) => sum + d.amount, 0);
      
      setStats({
        donations: donations.length,
        total: totalAmount
      });
      
      // Load local preferences
      const panNameStored = await AsyncStorage.getItem("userPanName");
      const wants80GStored = await AsyncStorage.getItem("userWants80G");
      
      setPanName(panNameStored || profileData.name || "");
      setWants80G(wants80GStored === "true");
      
      // Store email for offline access
      await AsyncStorage.setItem('userEmail', profileData.email);
    } catch (error: any) {
      console.error('Failed to load profile:', error);
      // Fallback to local storage
      const storedEmail = await AsyncStorage.getItem("userEmail");
      const panNameStored = await AsyncStorage.getItem("userPanName");
      const wants80GStored = await AsyncStorage.getItem("userWants80G");
      
      setEmail(storedEmail);
      setPanName(panNameStored || "");
      setWants80G(wants80GStored === "true");
    } finally {
      setLoading(false);
    }
  };

  const loadBirthDetails = async () => {
    try {
      const details = await ApiService.getBirthDetails();
      setBirthDetails(details);
      setHasBirthDetails(true);
      
      // Parse existing birth details for editing
      if (details.date_of_birth) {
        setBirthDate(new Date(details.date_of_birth));
      }
      if (details.time_of_birth) {
        const [hours, minutes] = details.time_of_birth.split(':');
        const timeDate = new Date();
        timeDate.setHours(parseInt(hours), parseInt(minutes));
        setBirthTime(timeDate);
      }
      if (details.place_of_birth) {
        setBirthPlace(details.place_of_birth);
      }
    } catch (error: any) {
      console.error('Birth details error:', error);
      setHasBirthDetails(false);
      setBirthDetails(null);
    }
  };

  const handleSaveBirthDetails = async () => {
    // Validate inputs
    if (!birthPlace.trim()) {
      Alert.alert('Error', 'Please enter your birth place');
      return;
    }

    try {
      setSavingBirthDetails(true);
      
      // Format date and time
      const dateStr = birthDate.toISOString().split('T')[0]; // YYYY-MM-DD
      const timeStr = `${birthTime.getHours().toString().padStart(2, '0')}:${birthTime.getMinutes().toString().padStart(2, '0')}:00`; // HH:MM:SS
      
      await ApiService.saveBirthDetails({
        date_of_birth: dateStr,
        time_of_birth: timeStr,
        place_of_birth: birthPlace.trim(),
      });
      
      // Signal AstroSeva to refresh data on next focus
      await AsyncStorage.setItem('birthDetailsUpdated', 'true');
      
      // Reload birth details
      await loadBirthDetails();
      
      setEditingBirthDetails(false);
      Alert.alert(
        'Success',
        'Birth details saved! You can now view your personalized remedies in AstroSeva.',
        [
          { text: 'OK', style: 'default' }
        ]
      );
    } catch (error: any) {
      console.error('Failed to save birth details:', error);
      Alert.alert('Error', error.message || 'Failed to save birth details');
    } finally {
      setSavingBirthDetails(false);
    }
  };

  const handleLogout = async () => {
    try {
      // Call API logout
      await ApiService.logout();
      
      // Clear local state
      setHasToken(false);
      setProfile(null);
      setEmail(null);
    } catch (error) {
      console.error('Logout error:', error);
      // Still clear local state even if API call fails
      await AsyncStorage.multiRemove([
        "userToken",
        "userEmail",
        "userWants80G",
        "userPanName",
        "userPanNumber",
      ]);
      setHasToken(false);
    }
  };

  if (loading) {
    return (
      <View style={styles.center}>
        <ActivityIndicator size="large" color="#fa820b" />
      </View>
    );
  }

  if (!hasToken) {
    return <SignInContent onSignedIn={checkAuth} />;
  }

  const name = panName || (email ? email.split("@")[0] : "Sevak");

  return (
    <ImageBackground
      source={require("../../assets/images/bluebkgrd.png")}
      style={styles.background}
      resizeMode="cover"
    >
      {/* Beautiful Gradient Overlay */}
      <LinearGradient
        colors={[
          "rgba(33, 27, 59, 0.85)", // Dark purple top
          "rgba(250, 130, 11, 0.3)", // Orange fade middle
          "rgba(33, 27, 59, 0.75)", // Dark purple bottom
        ]}
        style={styles.gradientOverlay}
        locations={[0, 0.4, 1]}
        pointerEvents="none"
      />

      <ScrollView style={styles.container} contentContainerStyle={styles.scrollContent}>
        {/* Hero Greeting */}
        <Text style={styles.heroText}>🙏 Namaste, {name} 🙏</Text>
        <Text style={styles.subHero}>You have been a consistent Sevak</Text>

        {/* Main Profile Card */}
        <View style={styles.profileCard}>
          {/* Profile Picture */}
          <View style={styles.avatarContainer}>
            <View style={styles.avatar}>
              <Text style={styles.avatarText}>
                {name.charAt(0).toUpperCase()}
              </Text>
            </View>
          </View>

          {/* Profile Details */}
          <View style={styles.profileInfo}>
            <Text style={styles.profileName}>{name}</Text>
            <Text style={styles.profileEmail}>{email}</Text>

            {/* 80G Badge */}
            {wants80G && (
              <View style={styles.badgeContainer}>
                <View style={styles.g80GBadge}>
                  <Text style={styles.badgeText}>🟢 80G Enabled</Text>
                </View>
              </View>
            )}
          </View>

          {/* Stats */}
          <View style={styles.statsRow}>
            <View style={styles.statItem}>
              <Text style={styles.statNumber}>{stats.donations}</Text>
              <Text style={styles.statLabel}>Donations</Text>
            </View>
            <View style={styles.statItem}>
              <Text style={styles.statNumber}>₹{stats.total}</Text>
              <Text style={styles.statLabel}>Total Given</Text>
            </View>
          </View>
        </View>

        {/* Birth Details Section */}
        <View style={styles.sectionCard}>
          <TouchableOpacity
            style={styles.sectionHeader}
            onPress={() => setShowBirthDetails(!showBirthDetails)}
          >
            <Text style={styles.sectionTitle}>🌟 Birth Details for AstroSeva</Text>
            <Text style={styles.expandIcon}>{showBirthDetails ? '▼' : '▶'}</Text>
          </TouchableOpacity>

          {showBirthDetails && (
            <View style={styles.sectionContent}>
              {!editingBirthDetails && hasBirthDetails ? (
                // Display existing birth details
                <View>
                  <View style={styles.detailRow}>
                    <Text style={styles.detailLabel}>Birth Date:</Text>
                    <Text style={styles.detailValue}>{birthDetails?.date_of_birth}</Text>
                  </View>
                  <View style={styles.detailRow}>
                    <Text style={styles.detailLabel}>Birth Time:</Text>
                    <Text style={styles.detailValue}>{birthDetails?.time_of_birth}</Text>
                  </View>
                  <View style={styles.detailRow}>
                    <Text style={styles.detailLabel}>Birth Place:</Text>
                    <Text style={styles.detailValue}>{birthDetails?.place_of_birth}</Text>
                  </View>
                  <TouchableOpacity
                    style={styles.editButton}
                    onPress={() => setEditingBirthDetails(true)}
                  >
                    <Text style={styles.editButtonText}>Edit Birth Details</Text>
                  </TouchableOpacity>
                </View>
              ) : (
                // Edit/Add birth details form
                <View>
                  <Text style={styles.formLabel}>Birth Date</Text>
                  {Platform.OS === 'web' ? (
                    // Web: Use native HTML5 date picker for proper UX
                    <View style={styles.dateInput}>
                      <input
                        type="date"
                        value={birthDate.toISOString().split('T')[0]}
                        max={new Date().toISOString().split('T')[0]}
                        onChange={(e: any) => {
                          const date = new Date(e.target.value + 'T00:00:00');
                          if (!isNaN(date.getTime())) {
                            setBirthDate(date);
                          }
                        }}
                        style={{
                          width: '100%',
                          height: 40,
                          fontSize: 16,
                          color: '#333',
                          backgroundColor: 'transparent',
                          border: 'none',
                          outline: 'none',
                          fontFamily: 'inherit',
                        } as any}
                      />
                    </View>
                  ) : (
                    // Native: Use native date picker
                    <>
                      <TouchableOpacity
                        style={styles.dateInput}
                        onPress={() => setShowDatePicker(true)}
                      >
                        <Text style={styles.dateText}>{birthDate.toDateString()}</Text>
                      </TouchableOpacity>
                      {showDatePicker && DateTimePicker && (
                        <DateTimePicker
                          value={birthDate}
                          mode="date"
                          display="default"
                          onChange={(event: any, selectedDate?: Date) => {
                            setShowDatePicker(Platform.OS === 'ios');
                            if (selectedDate) {
                              setBirthDate(selectedDate);
                            }
                          }}
                          maximumDate={new Date()}
                        />
                      )}
                    </>
                  )}

                  <Text style={styles.formLabel}>Birth Time</Text>
                  {Platform.OS === 'web' ? (
                    // Web: Use native HTML5 time picker for proper UX
                    <View style={styles.dateInput}>
                      <input
                        type="time"
                        value={`${birthTime.getHours().toString().padStart(2, '0')}:${birthTime.getMinutes().toString().padStart(2, '0')}`}
                        onChange={(e: any) => {
                          const [hours, minutes] = (e.target.value || '').split(':');
                          if (hours !== undefined && minutes !== undefined) {
                            const time = new Date();
                            time.setHours(parseInt(hours), parseInt(minutes), 0, 0);
                            setBirthTime(time);
                          }
                        }}
                        style={{
                          width: '100%',
                          height: 40,
                          fontSize: 16,
                          color: '#333',
                          backgroundColor: 'transparent',
                          border: 'none',
                          outline: 'none',
                          fontFamily: 'inherit',
                        } as any}
                      />
                    </View>
                  ) : (
                    // Native: Use native time picker
                    <>
                      <TouchableOpacity
                        style={styles.dateInput}
                        onPress={() => setShowTimePicker(true)}
                      >
                        <Text style={styles.dateText}>
                          {birthTime.toLocaleTimeString('en-US', { hour: '2-digit', minute: '2-digit' })}
                        </Text>
                      </TouchableOpacity>
                      {showTimePicker && DateTimePicker && (
                        <DateTimePicker
                          value={birthTime}
                          mode="time"
                          display="default"
                          onChange={(event: any, selectedTime?: Date) => {
                            setShowTimePicker(Platform.OS === 'ios');
                            if (selectedTime) {
                              setBirthTime(selectedTime);
                            }
                          }}
                        />
                      )}
                    </>
                  )}

                  <Text style={styles.formLabel}>Birth Place</Text>
                  <TextInput
                    style={styles.textInput}
                    value={birthPlace}
                    onChangeText={setBirthPlace}
                    placeholder="e.g., Mumbai, India"
                    placeholderTextColor="#999"
                  />

                  <View style={styles.formButtons}>
                    <TouchableOpacity
                      style={[styles.formButton, styles.saveButton]}
                      onPress={handleSaveBirthDetails}
                      disabled={savingBirthDetails}
                    >
                      {savingBirthDetails ? (
                        <ActivityIndicator size="small" color="#fff" />
                      ) : (
                        <Text style={styles.saveButtonText}>Save</Text>
                      )}
                    </TouchableOpacity>
                    {hasBirthDetails && (
                      <TouchableOpacity
                        style={[styles.formButton, styles.cancelButton]}
                        onPress={() => setEditingBirthDetails(false)}
                      >
                        <Text style={styles.cancelButtonText}>Cancel</Text>
                      </TouchableOpacity>
                    )}
                  </View>
                </View>
              )}
            </View>
          )}
        </View>

        {/* Logout Button */}
        <TouchableOpacity style={styles.logoutButton} onPress={handleLogout}>
          <Text style={styles.logoutText}>✨ Log out & Start Fresh</Text>
        </TouchableOpacity>

        {/* Motivational Footer */}
        <Text style={styles.footerText}>
          "Seva is the highest form of devotion"
          {"\n"}
          <Text style={styles.footerSub}>– Keep shining! 🌟</Text>
        </Text>
      </ScrollView>
    </ImageBackground>
  );
}

const styles = StyleSheet.create({
  background: {
    flex: 1,
  },
  gradientOverlay: {
    ...StyleSheet.absoluteFillObject, // Covers entire screen
    zIndex: 1,
  },
  container: {
    flex: 1,
    padding: 24,
    paddingTop: 80,
    zIndex: 2, // Above gradient
  },
  scrollContent: {
    paddingBottom: 40,
  },
  center: {
    flex: 1,
    justifyContent: "center",
    alignItems: "center",
  },

  // Hero Section
  heroText: {
    fontSize: 28,
    fontWeight: "800",
    color: "#fff", // Changed to white for better contrast
    textAlign: "center",
    marginBottom: 8,
    lineHeight: 34,
    textShadowColor: "rgba(0,0,0,0.5)",
    textShadowOffset: { width: 0, height: 2 },
    textShadowRadius: 4,
  },
  subHero: {
    fontSize: 16,
    color: "#ffd700", // Gold color for better visibility
    textAlign: "center",
    fontWeight: "600",
    marginBottom: 40,
    textShadowColor: "rgba(0,0,0,0.5)",
    textShadowOffset: { width: 0, height: 1 },
    textShadowRadius: 2,
  },

  // Main Profile Card - More contrast
  profileCard: {
    backgroundColor: "rgba(255, 255, 255, 0.95)",
    borderRadius: 24,
    padding: 32,
    marginBottom: 32,
    shadowColor: "#000",
    shadowOffset: { width: 0, height: 10 },
    shadowOpacity: 0.2,
    shadowRadius: 20,
    elevation: 12,
    alignItems: "center",
  },
  avatarContainer: {
    marginBottom: 24,
  },
  avatar: {
    width: 100,
    height: 100,
    borderRadius: 50,
    backgroundColor: "#fa820b",
    justifyContent: "center",
    alignItems: "center",
    shadowColor: "#fa820b",
    shadowOffset: { width: 0, height: 4 },
    shadowOpacity: 0.4,
    shadowRadius: 8,
    elevation: 8,
  },
  avatarText: {
    color: "#fff",
    fontSize: 36,
    fontWeight: "800",
  },
  profileInfo: {
    alignItems: "center",
    marginBottom: 24,
  },
  profileName: {
    fontSize: 24,
    fontWeight: "800",
    color: "#211b3b",
    marginBottom: 4,
  },
  profileEmail: {
    fontSize: 16,
    color: "#666",
    marginBottom: 16,
    fontWeight: "500",
  },
  badgeContainer: {
    alignItems: "center",
  },
  g80GBadge: {
    backgroundColor: "#d4edda",
    paddingHorizontal: 16,
    paddingVertical: 8,
    borderRadius: 20,
  },
  badgeText: {
    color: "#155724",
    fontSize: 13,
    fontWeight: "700",
  },

  // Stats
  statsRow: {
    flexDirection: "row",
    gap: 24,
  },
  statItem: {
    alignItems: "center",
    flex: 1,
  },
  statNumber: {
    fontSize: 28,
    fontWeight: "800",
    color: "#211b3b",
    marginBottom: 4,
  },
  statLabel: {
    fontSize: 14,
    color: "#666",
    fontWeight: "600",
  },

  // Logout
  logoutButton: {
    backgroundColor: "rgba(255, 255, 255, 0.95)",
    borderRadius: 16,
    paddingVertical: 16,
    paddingHorizontal: 24,
    alignItems: "center",
    marginBottom: 24,
    borderWidth: 1,
    borderColor: "rgba(255,255,255,0.3)",
    shadowColor: "#000",
    shadowOffset: { width: 0, height: 4 },
    shadowOpacity: 0.15,
    shadowRadius: 8,
    elevation: 6,
  },
  logoutText: {
    color: "#666",
    fontSize: 16,
    fontWeight: "600",
  },

  // Footer
  footerText: {
    fontSize: 16,
    color: "#fff",
    textAlign: "center",
    fontStyle: "italic",
    lineHeight: 24,
    textShadowColor: "rgba(0,0,0,0.7)",
    textShadowOffset: { width: 0, height: 1 },
    textShadowRadius: 2,
  },
  footerSub: {
    fontSize: 14,
    color: "#fa820b",
    fontWeight: "700",
  },

  // Birth Details Section
  sectionCard: {
    backgroundColor: "rgba(255, 255, 255, 0.95)",
    borderRadius: 16,
    marginBottom: 24,
    overflow: "hidden",
    shadowColor: "#000",
    shadowOffset: { width: 0, height: 4 },
    shadowOpacity: 0.15,
    shadowRadius: 8,
    elevation: 6,
  },
  sectionHeader: {
    flexDirection: "row",
    justifyContent: "space-between",
    alignItems: "center",
    padding: 16,
    backgroundColor: "#f8f9fa",
  },
  sectionTitle: {
    fontSize: 16,
    fontWeight: "700",
    color: "#211b3b",
  },
  expandIcon: {
    fontSize: 14,
    color: "#666",
  },
  sectionContent: {
    padding: 16,
  },
  detailRow: {
    flexDirection: "row",
    justifyContent: "space-between",
    paddingVertical: 8,
    borderBottomWidth: 1,
    borderBottomColor: "#f0f0f0",
  },
  detailLabel: {
    fontSize: 14,
    color: "#666",
    fontWeight: "600",
  },
  detailValue: {
    fontSize: 14,
    color: "#211b3b",
    fontWeight: "500",
  },
  editButton: {
    backgroundColor: "#fa820b",
    borderRadius: 8,
    paddingVertical: 12,
    alignItems: "center",
    marginTop: 16,
  },
  editButtonText: {
    color: "#fff",
    fontSize: 14,
    fontWeight: "600",
  },
  formLabel: {
    fontSize: 14,
    color: "#211b3b",
    fontWeight: "600",
    marginTop: 12,
    marginBottom: 6,
  },
  dateInput: {
    backgroundColor: "#f8f9fa",
    borderRadius: 8,
    padding: 12,
    borderWidth: 1,
    borderColor: "#e0e0e0",
  },
  dateText: {
    fontSize: 14,
    color: "#211b3b",
  },
  textInput: {
    backgroundColor: "#f8f9fa",
    borderRadius: 8,
    padding: 12,
    borderWidth: 1,
    borderColor: "#e0e0e0",
    fontSize: 14,
    color: "#211b3b",
  },
  formButtons: {
    flexDirection: "row",
    gap: 12,
    marginTop: 16,
  },
  formButton: {
    flex: 1,
    borderRadius: 8,
    paddingVertical: 12,
    alignItems: "center",
  },
  saveButton: {
    backgroundColor: "#fa820b",
  },
  saveButtonText: {
    color: "#fff",
    fontSize: 14,
    fontWeight: "600",
  },
  cancelButton: {
    backgroundColor: "#f0f0f0",
  },
  cancelButtonText: {
    color: "#666",
    fontSize: 14,
    fontWeight: "600",
  },
});
