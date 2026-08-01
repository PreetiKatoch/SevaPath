import { Ionicons } from "@expo/vector-icons";
import { LinearGradient } from "expo-linear-gradient";
import { useRouter } from "expo-router";
import React, { useState } from "react";
import { useTranslation } from "react-i18next";
import {
  ActivityIndicator,
  Alert,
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
import { goBack } from "@/utils/navigation";

export default function RegisterScreen() {
  const router = useRouter();
  const { t } = useTranslation("auth");
  const [loading, setLoading] = useState(false);
  
  // Form fields
  const [name, setName] = useState("");
  const [email, setEmail] = useState("");
  const [phoneNumber, setPhoneNumber] = useState("");
  const [password, setPassword] = useState("");
  const [confirmPassword, setConfirmPassword] = useState("");
  const [pan, setPan] = useState("");
  const [aadhaar, setAadhaar] = useState("");
  const [address, setAddress] = useState("");
  
  // UI state
  const [showPassword, setShowPassword] = useState(false);
  const [showConfirmPassword, setShowConfirmPassword] = useState(false);

  const validateForm = () => {
    if (!name.trim()) {
      Alert.alert(t("register.validationErrorTitle"), t("register.nameRequired"));
      return false;
    }

    if (!email.trim() || !email.includes("@")) {
      Alert.alert(t("register.validationErrorTitle"), t("register.emailInvalid"));
      return false;
    }

    if (!phoneNumber.trim() || phoneNumber.length < 10) {
      Alert.alert(t("register.validationErrorTitle"), t("register.phoneInvalid"));
      return false;
    }

    if (!password.trim() || password.length < 8) {
      Alert.alert(t("register.validationErrorTitle"), t("register.passwordTooShort"));
      return false;
    }

    if (password !== confirmPassword) {
      Alert.alert(t("register.validationErrorTitle"), t("register.passwordMismatch"));
      return false;
    }

    if (!pan.trim() || pan.length !== 10) {
      Alert.alert(t("register.validationErrorTitle"), t("register.panInvalid"));
      return false;
    }

    if (!aadhaar.trim() || aadhaar.length !== 12) {
      Alert.alert(t("register.validationErrorTitle"), t("register.aadhaarInvalid"));
      return false;
    }

    return true;
  };

  const handleRegister = async () => {
    if (!validateForm()) return;
    
    setLoading(true);
    
    try {
      console.log("📝 Attempting registration...");
      
      const registrationData = {
        name: name.trim(),
        email: email.trim().toLowerCase(),
        phone_number: phoneNumber.trim(),
        password: password.trim(),
        pan: pan.trim().toUpperCase(),
        aadhaar: aadhaar.trim(),
        address: address.trim() || undefined,
        preferred_language: "en",
        privacy_settings: {
          share_contact_with_ngos: false,
          share_contact_with_third_parties: false,
          allow_marketing_communications: false,
        },
      };
      
      console.log("📤 Sending registration data:", {
        ...registrationData,
        password: "***",
        aadhaar: "***",
      });
      
      const result = await ApiService.register(registrationData);
      
      console.log("✅ Registration successful:", result);
      
      Alert.alert(
        t("register.successTitle"),
        t("register.successBody"),
        [
          {
            text: "OK",
            onPress: () => router.replace("/(tabs)/"),
          },
        ]
      );
    } catch (error: any) {
      console.error("❌ Registration error:", error);
      console.error("Error details:", {
        message: error.message,
        stack: error.stack,
      });

      Alert.alert(
        t("register.failedTitle"),
        error.message || t("register.failedTitle")
      );
    } finally {
      setLoading(false);
    }
  };

  return (
    <LinearGradient
      colors={["#f3e7e9", "#e3eeff"]}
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
          <View style={styles.cardContainer}>
            {/* Header */}
            <View style={styles.headerContainer}>
              <TouchableOpacity
                style={styles.backButton}
                onPress={() => goBack(router)}
              >
                <Ionicons name="arrow-back" size={24} color="#211b3b" />
              </TouchableOpacity>
              <Text style={styles.title}>{t("register.title")}</Text>
              <Text style={styles.subtitle}>{t("register.subtitle")}</Text>
            </View>

            {/* Name */}
            <View style={styles.inputGroup}>
              <Text style={styles.label}>{t("register.nameLabel")}</Text>
              <View style={styles.inputWrapper}>
                <Ionicons
                  name="person-outline"
                  size={20}
                  color="#666"
                  style={styles.inputIcon}
                />
                <TextInput
                  style={styles.input}
                  placeholder={t("register.namePlaceholder")}
                  value={name}
                  onChangeText={setName}
                  autoCapitalize="words"
                />
              </View>
            </View>

            {/* Email */}
            <View style={styles.inputGroup}>
              <Text style={styles.label}>{t("register.emailLabel")}</Text>
              <View style={styles.inputWrapper}>
                <Ionicons
                  name="mail-outline"
                  size={20}
                  color="#666"
                  style={styles.inputIcon}
                />
                <TextInput
                  style={styles.input}
                  placeholder={t("register.emailPlaceholder")}
                  value={email}
                  onChangeText={setEmail}
                  keyboardType="email-address"
                  autoCapitalize="none"
                  autoCorrect={false}
                />
              </View>
            </View>

            {/* Phone Number */}
            <View style={styles.inputGroup}>
              <Text style={styles.label}>{t("register.phoneLabel")}</Text>
              <View style={styles.inputWrapper}>
                <Ionicons
                  name="call-outline"
                  size={20}
                  color="#666"
                  style={styles.inputIcon}
                />
                <TextInput
                  style={styles.input}
                  placeholder={t("register.phonePlaceholder")}
                  value={phoneNumber}
                  onChangeText={setPhoneNumber}
                  keyboardType="phone-pad"
                  autoCapitalize="none"
                />
              </View>
            </View>

            {/* Password */}
            <View style={styles.inputGroup}>
              <Text style={styles.label}>{t("register.passwordLabel")}</Text>
              <View style={styles.inputWrapper}>
                <Ionicons
                  name="lock-closed-outline"
                  size={20}
                  color="#666"
                  style={styles.inputIcon}
                />
                <TextInput
                  style={styles.input}
                  placeholder={t("register.passwordPlaceholder")}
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
            </View>

            {/* Confirm Password */}
            <View style={styles.inputGroup}>
              <Text style={styles.label}>{t("register.confirmPasswordLabel")}</Text>
              <View style={styles.inputWrapper}>
                <Ionicons
                  name="lock-closed-outline"
                  size={20}
                  color="#666"
                  style={styles.inputIcon}
                />
                <TextInput
                  style={styles.input}
                  placeholder={t("register.confirmPasswordPlaceholder")}
                  value={confirmPassword}
                  onChangeText={setConfirmPassword}
                  secureTextEntry={!showConfirmPassword}
                />
                <TouchableOpacity
                  onPress={() => setShowConfirmPassword((prev) => !prev)}
                >
                  <Ionicons
                    name={showConfirmPassword ? "eye-off-outline" : "eye-outline"}
                    size={20}
                    color="#666"
                  />
                </TouchableOpacity>
              </View>
            </View>

            {/* PAN */}
            <View style={styles.inputGroup}>
              <Text style={styles.label}>{t("register.panLabel")}</Text>
              <View style={styles.inputWrapper}>
                <Ionicons
                  name="card-outline"
                  size={20}
                  color="#666"
                  style={styles.inputIcon}
                />
                <TextInput
                  style={styles.input}
                  placeholder={t("register.panPlaceholder")}
                  value={pan}
                  onChangeText={setPan}
                  autoCapitalize="characters"
                  maxLength={10}
                />
              </View>
            </View>

            {/* Aadhaar */}
            <View style={styles.inputGroup}>
              <Text style={styles.label}>{t("register.aadhaarLabel")}</Text>
              <View style={styles.inputWrapper}>
                <Ionicons
                  name="finger-print-outline"
                  size={20}
                  color="#666"
                  style={styles.inputIcon}
                />
                <TextInput
                  style={styles.input}
                  placeholder={t("register.aadhaarPlaceholder")}
                  value={aadhaar}
                  onChangeText={setAadhaar}
                  keyboardType="numeric"
                  maxLength={12}
                />
              </View>
            </View>

            {/* Address (Optional) */}
            <View style={styles.inputGroup}>
              <Text style={styles.label}>{t("register.addressLabel")}</Text>
              <View style={styles.inputWrapper}>
                <Ionicons
                  name="location-outline"
                  size={20}
                  color="#666"
                  style={styles.inputIcon}
                />
                <TextInput
                  style={styles.input}
                  placeholder={t("register.addressPlaceholder")}
                  value={address}
                  onChangeText={setAddress}
                  autoCapitalize="words"
                />
              </View>
            </View>

            {/* Register Button */}
            <TouchableOpacity
              style={[styles.registerButton, loading && { opacity: 0.8 }]}
              onPress={handleRegister}
              disabled={loading}
            >
              {loading ? (
                <ActivityIndicator color="#fff" />
              ) : (
                <Text style={styles.registerButtonText}>{t("register.submit")}</Text>
              )}
            </TouchableOpacity>

            {/* Footer */}
            <View style={styles.footer}>
              <Text style={styles.footerText}>{t("register.haveAccount")}</Text>
              <TouchableOpacity onPress={() => router.replace("/SignInContent")}>
                <Text style={styles.linkText}>{t("register.signIn")}</Text>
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
  scrollContent: {
    flexGrow: 1,
    justifyContent: "center",
    padding: 20,
  },
  cardContainer: {
    backgroundColor: "#fff",
    borderRadius: 24,
    padding: 24,
    width: "100%",
    maxWidth: 400,
    alignSelf: "center",
    shadowColor: "#000",
    shadowOffset: { width: 0, height: 10 },
    shadowOpacity: 0.1,
    shadowRadius: 20,
    elevation: 10,
  },
  headerContainer: {
    alignItems: "center",
    marginBottom: 24,
    position: "relative",
  },
  backButton: {
    position: "absolute",
    left: 0,
    top: 0,
  },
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
  registerButton: {
    backgroundColor: "#211b3b",
    height: 52,
    borderRadius: 16,
    justifyContent: "center",
    alignItems: "center",
    marginTop: 8,
    marginBottom: 20,
    shadowColor: "#211b3b",
    shadowOffset: { width: 0, height: 4 },
    shadowOpacity: 0.3,
    shadowRadius: 8,
    elevation: 4,
  },
  registerButtonText: {
    color: "#fff",
    fontSize: 16,
    fontWeight: "700",
  },
  footer: {
    flexDirection: "row",
    justifyContent: "center",
  },
  footerText: { color: "#666", fontSize: 14 },
  linkText: { color: "#211b3b", fontWeight: "700", fontSize: 14 },
});
