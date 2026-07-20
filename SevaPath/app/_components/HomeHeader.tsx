import AsyncStorage from "@react-native-async-storage/async-storage";
import { useFocusEffect, useRouter } from "expo-router"; // ✅ ADD useFocusEffect
import React, { useCallback, useEffect, useState } from "react";
import { StyleSheet, TouchableOpacity, View } from "react-native";
import { Button, Text } from "react-native-paper";
import { useTranslation } from "react-i18next";

const COLORS = {
  primary: "#fa820bff",
};

export default function HomeHeader() {
  const router = useRouter();
  const { t } = useTranslation("home");
  const [userName, setUserName] = useState("");
  const [isLoggedIn, setIsLoggedIn] = useState(false);

  // ✅ FIXED: Check auth on focus (when returning from login)
  useFocusEffect(
    useCallback(() => {
      checkAuthStatus();
    }, [])
  );

  useEffect(() => {
    checkAuthStatus();
  }, []);

  const checkAuthStatus = async () => {
    try {
      const token = await AsyncStorage.getItem("userToken");
      const name = await AsyncStorage.getItem("userName");

      if (token && name) {
        setIsLoggedIn(true);
        setUserName(name);
      } else {
        setIsLoggedIn(false);
        setUserName("");
      }
    } catch (error) {
      console.log("Header auth check failed:", error);
      setIsLoggedIn(false);
    }
  };

  const handleLogout = async () => {
    await AsyncStorage.multiRemove([
      "userToken",
      "userPhone",
      "userId",
      "userName",
      "userWants80G",
      "userPanName",
      "userPanNumber",
    ]);
    setIsLoggedIn(false);
    setUserName("");
  };

  // Display user's name (no formatting needed)
  const displayName = userName || "";

  return (
    <View style={styles.header}>
      <View style={styles.titleBlock}>
        <TouchableOpacity onPress={() => router.push("/about-sevapath")} style={styles.brandRow}>
          <Text style={styles.logo}>🪷</Text>
          <Text variant="titleLarge" style={styles.appName}>
            SevaPath
          </Text>
        </TouchableOpacity>
      </View>

      {isLoggedIn ? (
        <View style={styles.userButtonContainer}>
          <TouchableOpacity
            onPress={() => router.push("/(tabs)/profile")}
            style={styles.profileButton}
          >
            <Text style={styles.profileName}>{displayName}</Text>
          </TouchableOpacity>
          <TouchableOpacity onPress={handleLogout} style={styles.logoutButton}>
            <Text style={styles.logoutText}>{t("logout")}</Text>
          </TouchableOpacity>
        </View>
      ) : (
        <Button
          mode="outlined"
          textColor={COLORS.primary}
          style={styles.signInButton}
          compact
          onPress={() => router.push("/(tabs)/profile")} // ✅ FIXED: Go to Profile tab
        >
          {t("signIn")}
        </Button>
      )}
    </View>
  );
}

const styles = StyleSheet.create({
  header: {
    flexDirection: "row",
    justifyContent: "space-between",
    alignItems: "center",
    paddingHorizontal: 16,
    paddingTop: 25,
    paddingBottom: 10,
  },
  titleBlock: {
    flexDirection: "column",
  },
  brandRow: {
    flexDirection: "row",
    alignItems: "center",
    gap: 6,
  },
  logo: {
    fontSize: 20,
  },
  appName: {
    color: COLORS.primary,
    fontWeight: "700",
  },
  signInButton: {
    borderColor: COLORS.primary,
    borderRadius: 999,
  },
  userButtonContainer: {
    flexDirection: "row",
    alignItems: "center",
    gap: 12,
  },
  profileButton: {
    paddingHorizontal: 12,
    paddingVertical: 6,
    backgroundColor: COLORS.primary + "20", // Light primary color
    borderRadius: 20,
  },
  profileName: {
    color: COLORS.primary,
    fontWeight: "600",
    fontSize: 14,
  },
  logoutButton: {
    paddingHorizontal: 8,
    paddingVertical: 6,
    borderColor: COLORS.primary,
    borderRadius: 999,
    borderWidth: 0.5,
  },
  logoutText: {
    color: "#666",
    fontSize: 14,
    fontWeight: "500",
  },
});
