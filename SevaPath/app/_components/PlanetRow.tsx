import React from "react";
import {
  ScrollView,
  StyleSheet,
  Text,
  TouchableOpacity,
  View,
} from "react-native";
import { useRouter } from "expo-router";
import { useTranslation } from "react-i18next";
import { MaterialCommunityIcons } from "@expo/vector-icons";
import { LinearGradient } from "expo-linear-gradient";

import PlanetAvatar from "@/components/ui/PlanetAvatar";
import SectionHeader from "@/components/ui/SectionHeader";
import PremiumCard from "@/components/ui/PremiumCard";
import { GRAHAS } from "@/app/staticdata/aboutgrahas";
import { colors, radius, spacing, type } from "@/constants/sevapath-theme";
import { useHomeScale } from "@/utils/useHomeScale";

type Props = {
  /** Highlight the donor's current-Mahadasha planet, if known. */
  activeGraha?: string | null;
  title: string;
};

/**
 * "Explore by Planet" row on Home — a horizontally scrolling carousel of all
 * 9 grahas plus a trailing "All Planets" tile (linking to the full-list
 * screen), built on the shared PlanetAvatar primitive. A right-edge fade
 * signals there's more to scroll to, since the row is intentionally wider
 * than the screen rather than paginated.
 */
export default function PlanetRow({ activeGraha, title }: Props) {
  const router = useRouter();
  const { t, i18n } = useTranslation("home");
  const scale = useHomeScale();
  const isHindi = i18n.language === "hi";
  const avatarSize = 50 * scale;

  return (
    <View>
      <PremiumCard padded={false} style={[styles.card, { padding: spacing.sm * scale }]}>
        <SectionHeader
          title={title}
          actionLabel={t("viewAll") + " ›"}
          onPressAction={() => router.push("/all-planets")}
        />
        <ScrollView
          horizontal
          showsHorizontalScrollIndicator={false}
          contentContainerStyle={[
            styles.row,
            { gap: (spacing.sm + 10) * scale },
          ]}
        >
          {GRAHAS.map((g) => (
            <PlanetAvatar
              key={g.key}
              grahaKey={g.key}
              label={isHindi ? g.hindi : g.key}
              icon={g.icon}
              chipColor={g.chipColor}
              active={activeGraha === g.key}
              size={avatarSize}
              onPress={() => router.push(`/planet/${g.key}`)}
            />
          ))}

          <TouchableOpacity
            style={[styles.allItem, { width: 56 * scale }]}
            onPress={() => router.push("/all-planets")}
            activeOpacity={0.8}
          >
            <View
              style={[
                styles.allCircle,
                {
                  width: avatarSize,
                  height: avatarSize,
                  borderRadius: avatarSize / 2,
                },
              ]}
            >
              <MaterialCommunityIcons
                name="dots-grid"
                size={24 * scale}
                color={colors.purple[600]}
              />
            </View>
            <Text
              style={[
                styles.allLabel,
                { fontSize: (type.caption.fontSize - 1) * scale },
              ]}
              numberOfLines={1}
            >
              {t("allPlanets")}
            </Text>
          </TouchableOpacity>
        </ScrollView>

        {/* Fade + chevron hint that this row scrolls -- it's wider than the screen. */}
        <LinearGradient
          colors={["transparent", colors.surface]}
          start={{ x: 0, y: 0 }}
          end={{ x: 1, y: 0 }}
          style={styles.edgeFade}
          pointerEvents="none"
        >
          <MaterialCommunityIcons
            name="chevron-right"
            size={18}
            color={colors.ink[500]}
          />
        </LinearGradient>
      </PremiumCard>
    </View>
  );
}

const styles = StyleSheet.create({
  card: {
    borderRadius: radius.lg,
    borderColor: colors.purple[100],
  },
  row: {
    paddingRight: spacing.xxl,
  },
  edgeFade: {
    position: "absolute",
    right: 0,
    top: 0,
    bottom: 0,
    width: 36,
    alignItems: "flex-end",
    justifyContent: "center",
  },
  allItem: {
    alignItems: "center",
  },
  allCircle: {
    backgroundColor: colors.purple[100],
    alignItems: "center",
    justifyContent: "center",
  },
  allLabel: {
    marginTop: 4,
    fontWeight: "600",
    color: colors.ink[700],
  },
});
