import { Ionicons } from "@expo/vector-icons";
import AsyncStorage from "@react-native-async-storage/async-storage";
import { LinearGradient } from "expo-linear-gradient"; // Import Gradient
import { useRouter } from "expo-router";
import React, { useEffect, useState } from "react";
import { useTranslation } from "react-i18next";

import {
  ActivityIndicator,
  Alert,
  Image,
  KeyboardAvoidingView,
  Platform,
  ScrollView,
  StyleSheet,
  Text,
  TextInput,
  TouchableOpacity,
  View,
} from "react-native";
import ApiService from "../services/api.service";

type Props = {
  onSignedIn?: () => void;
};

export default function SignInContent({ onSignedIn }: Props) {
  const { t } = useTranslation("auth");
  const [phoneNumber, setPhoneNumber] = useState("");
  const [password, setPassword] = useState("");
  const [showPassword, setShowPassword] = useState(false);
  const [loading, setLoading] = useState(true);
  const [isLoggedIn, setIsLoggedIn] = useState(false);
  const [userPhone, setUserPhone] = useState("");
  const [signInLoading, setSignInLoading] = useState(false);
  const [wants80G, setWants80G] = useState(false);
  const [panName, setPanName] = useState("");
  const [panNumber, setPanNumber] = useState("");
  const router = useRouter();

  const checkAuthStatus = async () => {
    try {
      const token = await AsyncStorage.getItem("userToken");
      const storedPhone = await AsyncStorage.getItem("userPhone");
      console.log("🔍 Auth check:", { token: !!token, phone: storedPhone });

      if (token && storedPhone) {
        setIsLoggedIn(true);
        setUserPhone(storedPhone);
        setLoading(false);
        return;
      }
    } catch (error) {
      console.log("Auth check failed:", error);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    checkAuthStatus();
  }, []);

  const handleSignIn = async () => {
    if (signInLoading) return;

    if (!phoneNumber.trim() || !password.trim()) {
      Alert.alert(t("signIn.missingInfoTitle"), t("signIn.missingInfoBody"));
      return;
    }

    if (wants80G && (!panName.trim() || !panNumber.trim())) {
      Alert.alert(t("signIn.missing80GTitle"), t("signIn.missing80GBody"));
      return;
    }

    setSignInLoading(true);

    try {
      // Use real API with phone number
      const result = await ApiService.login(phoneNumber.trim(), password.trim());
      
      // Token is automatically stored by ApiService
      // Store additional user preferences
      await AsyncStorage.multiSet([
        ['userWants80G', wants80G.toString()],
        ['userPanName', panName.trim()],
        ['userPanNumber', panNumber.trim()],
        ['userPhone', phoneNumber.trim()],
      ]);

      setIsLoggedIn(true);
      setUserPhone(phoneNumber.trim());

      // Clear form
      setPhoneNumber("");
      setPassword("");
      setPanName("");
      setPanNumber("");
      setWants80G(false);

      router.replace("/(tabs)");
    } catch (err: any) {
      console.error("❌ SignIn Error:", err);
      Alert.alert(t("signIn.signInFailedTitle"), err.message || t("common:retry"));
    } finally {
      setSignInLoading(false);
    }
  };

  const handleGoogleSignIn = () => {
    Alert.alert(t("signIn.comingSoonTitle"), t("signIn.comingSoonBody"));
  };

  const handleForgotPassword = () => {
    Alert.alert(t("signIn.forgotPasswordTitle"), t("signIn.forgotPasswordBody"));
  };

  if (loading) {
    return (
      <View style={[styles.container, styles.centerContent]}>
        <ActivityIndicator size="large" color="#211b3b" />
      </View>
    );
  }

  return (
    // Added LinearGradient Background
    <LinearGradient
      colors={["#f3e7e9", "#e3eeff"]} // Soft light gradient
      style={styles.container}
    >
      <KeyboardAvoidingView
        behavior={Platform.OS === "ios" ? "padding" : "height"}
        style={{ flex: 1 }}
      >
        <ScrollView
          contentContainerStyle={styles.scrollContent}
          keyboardShouldPersistTaps="handled"
        >
          {/* THE CARD CONTAINER */}
          <View style={styles.cardContainer}>
            <View style={styles.headerContainer}>
              {/* Removed Image, kept Titles */}
              <Text style={styles.title}>{t("signIn.title")}</Text>
              <Text style={styles.subtitle}>{t("signIn.subtitle")}</Text>
            </View>

            {/* Phone Number */}
            <View style={styles.inputGroup}>
              <Text style={styles.label}>{t("signIn.phoneLabel")}</Text>
              <View style={styles.inputWrapper}>
                <Ionicons
                  name="call-outline"
                  size={20}
                  color="#666"
                  style={styles.inputIcon}
                />
                <TextInput
                  style={styles.input}
                  placeholder={t("signIn.phonePlaceholder")}
                  value={phoneNumber}
                  onChangeText={setPhoneNumber}
                  keyboardType="phone-pad"
                  autoCapitalize="none"
                  autoCorrect={false}
                />
              </View>
            </View>

            {/* Password */}
            <View style={styles.inputGroup}>
              <Text style={styles.label}>{t("signIn.passwordLabel")}</Text>
              <View style={styles.inputWrapper}>
                <Ionicons
                  name="lock-closed-outline"
                  size={20}
                  color="#666"
                  style={styles.inputIcon}
                />
                <TextInput
                  style={styles.input}
                  placeholder={t("signIn.passwordPlaceholder")}
                  value={password}
                  onChangeText={setPassword}
                  secureTextEntry={!showPassword}
                />
                <TouchableOpacity
                  onPress={() => setShowPassword((prev) => !prev)}
                >
                  <Ionicons
                    name={showPassword ? "eye-off-outline" : "eye-outline"}
                    size={20}
                    color="#666"
                  />
                </TouchableOpacity>
              </View>
              <TouchableOpacity
                style={styles.forgotPassLink}
                onPress={handleForgotPassword}
              >
                <Text style={styles.forgotPassText}>{t("signIn.forgotPassword")}</Text>
              </TouchableOpacity>
            </View>

            {/* 80G opt-in checkbox */}
            <View style={styles.checkboxRow}>
              <TouchableOpacity
                onPress={() => setWants80G((prev) => !prev)}
                style={styles.checkboxBox}
              >
                {wants80G && (
                  <Ionicons name="checkmark" size={18} color="#211b3b" />
                )}
              </TouchableOpacity>
              <Text style={styles.checkboxText}>{t("signIn.wants80G")}</Text>
            </View>

            {/* Extra fields appear only if wants80G */}
            {wants80G && (
              <>
                <View style={styles.inputGroup}>
                  <Text style={styles.label}>{t("signIn.panNameLabel")}</Text>
                  <View style={styles.inputWrapper}>
                    <Ionicons
                      name="person-outline"
                      size={20}
                      color="#666"
                      style={styles.inputIcon}
                    />
                    <TextInput
                      style={styles.input}
                      placeholder={t("signIn.panNamePlaceholder")}
                      value={panName}
                      onChangeText={setPanName}
                      autoCapitalize="words"
                    />
                  </View>
                </View>

                <View style={styles.inputGroup}>
                  <Text style={styles.label}>{t("signIn.panNumberLabel")}</Text>
                  <View style={styles.inputWrapper}>
                    <Ionicons
                      name="card-outline"
                      size={20}
                      color="#666"
                      style={styles.inputIcon}
                    />
                    <TextInput
                      style={styles.input}
                      placeholder={t("signIn.panNumberPlaceholder")}
                      value={panNumber}
                      onChangeText={setPanNumber}
                      autoCapitalize="characters"
                      maxLength={10}
                    />
                  </View>
                </View>
              </>
            )}

            {/* Sign In */}
            <TouchableOpacity
              style={[styles.signInButton, signInLoading && { opacity: 0.8 }]}
              onPress={handleSignIn}
              disabled={signInLoading}
            >
              {signInLoading ? (
                <ActivityIndicator color="#fff" />
              ) : (
                <Text style={styles.signInButtonText}>{t("signIn.submit")}</Text>
              )}
            </TouchableOpacity>

            <View style={styles.dividerContainer}>
              <View style={styles.dividerLine} />
              <Text style={styles.dividerText}>{t("signIn.or")}</Text>
              <View style={styles.dividerLine} />
            </View>

            <TouchableOpacity
              style={styles.socialButton}
              onPress={handleGoogleSignIn}
            >
              <Image
                source={require("../assets/images/googlelogo.png")}
                style={styles.socialIcon}
              />
              <Text style={styles.socialButtonText}>{t("signIn.continueWithGoogle")}</Text>
            </TouchableOpacity>

            <View style={styles.footer}>
              <Text style={styles.footerText}>{t("signIn.noAccount")}</Text>
              <TouchableOpacity onPress={() => router.push("/register")}>
                <Text style={styles.linkText}>{t("signIn.signUp")}</Text>
              </TouchableOpacity>
            </View>
          </View>
        </ScrollView>
      </KeyboardAvoidingView>
    </LinearGradient>
  );
}

const styles = StyleSheet.create({
  container: { flex: 1 },
  centerContent: { justifyContent: "center", alignItems: "center" },
  scrollContent: {
    flexGrow: 1,
    justifyContent: "center",
    padding: 20, // Add padding around the card
  },

  // NEW: The Card Container Style
  cardContainer: {
    backgroundColor: "#fff",
    borderRadius: 24,
    padding: 24,
    width: "100%",
    maxWidth: 400, // Keeps it nice on Web/Tablets
    alignSelf: "center",
    shadowColor: "#000",
    shadowOffset: { width: 0, height: 10 },
    shadowOpacity: 0.1,
    shadowRadius: 20,
    elevation: 10,
  },

  headerContainer: { alignItems: "center", marginBottom: 24 },
  // Removed illustration style

  title: {
    fontSize: 26,
    fontWeight: "800",
    color: "#211b3b",
    marginBottom: 8,
    textAlign: "center",
  },
  subtitle: {
    fontSize: 15,
    color: "#666",
    marginBottom: 10,
    textAlign: "center",
  },
  inputGroup: { marginBottom: 16 },
  label: {
    fontSize: 14,
    fontWeight: "600",
    color: "#333",
    marginBottom: 6,
    marginLeft: 4,
  },
  inputWrapper: {
    flexDirection: "row",
    alignItems: "center",
    backgroundColor: "#f9f9f9",
    borderRadius: 12,
    paddingHorizontal: 16,
    height: 52,
    borderWidth: 1,
    borderColor: "#e0e0e0",
  },
  inputIcon: { marginRight: 12 },
  input: { flex: 1, fontSize: 16, color: "#333" },
  forgotPassLink: { alignSelf: "flex-end", marginTop: 8 },
  forgotPassText: {
    color: "#211b3b",
    fontWeight: "600",
    fontSize: 13,
  },
  checkboxRow: {
    flexDirection: "row",
    alignItems: "center",
    marginBottom: 20,
  },
  checkboxBox: {
    width: 22,
    height: 22,
    borderRadius: 6,
    borderWidth: 1.5,
    borderColor: "#211b3b",
    alignItems: "center",
    justifyContent: "center",
    marginRight: 10,
    backgroundColor: "#fff",
  },
  checkboxText: {
    flex: 1,
    fontSize: 13,
    color: "#444",
  },
  signInButton: {
    backgroundColor: "#211b3b",
    height: 52,
    borderRadius: 16,
    justifyContent: "center",
    alignItems: "center",
    marginTop: 8,
    shadowColor: "#211b3b",
    shadowOffset: { width: 0, height: 4 },
    shadowOpacity: 0.3,
    shadowRadius: 8,
    elevation: 4,
  },
  signInButtonText: {
    color: "#fff",
    fontSize: 16,
    fontWeight: "700",
  },
  dividerContainer: {
    flexDirection: "row",
    alignItems: "center",
    marginVertical: 20,
  },
  dividerLine: { flex: 1, height: 1, backgroundColor: "#eee" },
  dividerText: { marginHorizontal: 16, color: "#aaa", fontSize: 13 },
  socialButton: {
    flexDirection: "row",
    alignItems: "center",
    justifyContent: "center",
    backgroundColor: "#fff",
    borderWidth: 1,
    borderColor: "#ddd",
    height: 52,
    borderRadius: 16,
    marginBottom: 20,
  },
  socialIcon: { width: 80, height: 36, marginRight: 8, resizeMode: "contain" }, // Fixed icon resizing
  socialButtonText: { fontSize: 15, fontWeight: "600", color: "#333" },
  footer: { flexDirection: "row", justifyContent: "center" },
  footerText: { color: "#666", fontSize: 14 },
  linkText: { color: "#211b3b", fontWeight: "700", fontSize: 14 },
});
