import AsyncStorage from "@react-native-async-storage/async-storage";
import { useFocusEffect, useRouter } from "expo-router";
import React, { useCallback, useEffect, useState } from "react";
import { StyleSheet, Text, TouchableOpacity, View } from "react-native";
import { useTranslation } from "react-i18next";

import { setAppLanguage } from "@/i18n/language";

const COLORS = { primary: "#fa820bff" };

export default function HomeHeader() {
  "use no memo";
  const router = useRouter();
  const { i18n } = useTranslation("home");
  const [userName, setUserName] = useState("");
  const [isLoggedIn, setIsLoggedIn] = useState(false);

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

  const toggleLanguage = () => {
    const next = i18n.language === "en" ? "hi" : "en";
    setAppLanguage(next as "en" | "hi");
  };

  const isHindi = i18n.language === "hi";
  const displayName = userName || "";

  const LangToggle = (
    <TouchableOpacity onPress={toggleLanguage} style={styles.langToggle}>
      <Text style={[styles.langOption, !isHindi && styles.langActive]}>English</Text>
      <Text style={styles.langSep}>|</Text>
      <Text style={[styles.langOption, isHindi && styles.langActive]}>हिंदी</Text>
    </TouchableOpacity>
  );

  return (
    <View style={styles.header}>
      <View style={styles.titleBlock}>
        <TouchableOpacity onPress={() => router.push("/about-sevapath")} style={styles.brandRow}>
          <Text style={styles.appName}>SevaPath</Text>
        </TouchableOpacity>
      </View>

      {isLoggedIn ? (
        <View style={[styles.rightGroup, styles.rightShift]}>
          {LangToggle}
          <TouchableOpacity
            onPress={() => router.push("/(tabs)/profile")}
            style={styles.avatarCircle}
          >
            <Text style={styles.avatarInitial}>
              {(displayName || "S").charAt(0).toUpperCase()}
            </Text>
          </TouchableOpacity>
        </View>
      ) : (
        <View style={styles.rightShift}>{LangToggle}</View>
      )}
    </View>
  );
}

const styles = StyleSheet.create({
  header: {
    flexDirection: "row",
    justifyContent: "space-between",
    alignItems: "flex-end",
    paddingTop: 6,
    paddingBottom: 0,
  },
  titleBlock: {
    flexDirection: "column",
  },
  brandRow: {
    flexDirection: "row",
    alignItems: "center",
    gap: 6,
  },
  appName: {
    color: COLORS.primary,
    fontWeight: "700",
    fontSize: 22,
  },
  rightGroup: {
    flexDirection: "row",
    alignItems: "center",
    gap: 10,
  },
  langToggle: {
    flexDirection: "row",
    alignItems: "center",
    gap: 6,
    backgroundColor: COLORS.primary,
    borderRadius: 20,
    paddingHorizontal: 14,
    paddingVertical: 7,
  },
  langOption: {
    color: "rgba(255,255,255,0.45)",
    fontSize: 13,
    fontWeight: "600",
  },
  langActive: {
    color: "#fff",
    fontWeight: "800",
    opacity: 1,
  },
  langSep: {
    color: "rgba(255,255,255,0.35)",
    fontSize: 12,
  },
  avatarCircle: {
    width: 34,
    height: 34,
    borderRadius: 17,
    backgroundColor: COLORS.primary,
    alignItems: "center",
    justifyContent: "center",
  },
  avatarInitial: {
    color: "#fff",
    fontWeight: "700",
    fontSize: 14,
  },
  rightShift: {
    marginBottom: 2,
  },
});
