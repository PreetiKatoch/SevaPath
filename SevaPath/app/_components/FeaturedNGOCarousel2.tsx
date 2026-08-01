import React, { useCallback, useEffect, useRef, useState } from "react";
import {
  Animated,
  Easing,
  FlatList,
  Image,
  StyleSheet,
  Text,
  TouchableOpacity,
  View,
  useWindowDimensions,
} from "react-native";
import { useRouter } from "expo-router";
import { useTranslation } from "react-i18next";

import ApiService from "@/services/api.service";
import { GRAHAS } from "@/app/staticdata/aboutgrahas";
import SectionHeader from "@/components/ui/SectionHeader";
import { colors, radius, spacing } from "@/constants/sevapath-theme";
import { useHomeScale } from "@/utils/useHomeScale";
import { readNGOCache, writeNGOCache } from "@/utils/ngoCache";

const CARD_GAP = 2;
const AVATAR_SIZE = 32;

const CAUSE_PLANET: { keyword: string; planet: string }[] = [
  { keyword: "educat", planet: "Guru" },
  { keyword: "vidya", planet: "Guru" },
  { keyword: "school", planet: "Guru" },
  { keyword: "girl_edu", planet: "Guru" },
  { keyword: "food", planet: "Chandra" },
  { keyword: "anna", planet: "Chandra" },
  { keyword: "hunger", planet: "Chandra" },
  { keyword: "child", planet: "Chandra" },
  { keyword: "blood", planet: "Mangal" },
  { keyword: "rakta", planet: "Mangal" },
  { keyword: "veteran", planet: "Mangal" },
  { keyword: "health", planet: "Surya" },
  { keyword: "medic", planet: "Surya" },
  { keyword: "elder", planet: "Surya" },
  { keyword: "animal", planet: "Shani" },
  { keyword: "gau", planet: "Shani" },
  { keyword: "cow", planet: "Shani" },
  { keyword: "pashu", planet: "Shani" },
  { keyword: "women", planet: "Shukra" },
  { keyword: "mahila", planet: "Shukra" },
  { keyword: "environ", planet: "Budh" },
  { keyword: "tree", planet: "Budh" },
  { keyword: "disab", planet: "Ketu" },
  { keyword: "tribal", planet: "Rahu" },
  { keyword: "rural", planet: "Rahu" },
];

const trimNGOName = (name: string) =>
  name
    .replace(/\s+(Foundation|Trust|Society|Organisati?on)$/i, "")
    .replace(/\s*\([^)]*\)\s*$/, "")
    .trim();

const formatCause = (cause: string) =>
  cause.replace(/_/g, " ").replace(/women empowerment/i, "Women Welfare");

function derivePlanetKey(causes: string[]): string {
  const combined = causes.join(" ").toLowerCase();
  for (const { keyword, planet } of CAUSE_PLANET) {
    if (combined.includes(keyword)) return planet;
  }
  return "Guru";
}

function getCauseImageSource(causes: string[]): any {
  // Use only the primary cause so the image always matches what's shown
  const p = (causes[0] ?? "").toLowerCase().replace(/_/g, " ");

  if (
    p.includes("educat") ||
    p.includes("school") ||
    p.includes("vidya") ||
    p.includes("child")
  )
    return require("@/assets/images/causes/cause-education.png");
  if (
    p.includes("food") ||
    p.includes("hunger") ||
    p.includes("anna") ||
    p.includes("nutrition")
  )
    return require("@/assets/images/causes/cause-food.png");
  if (
    p.includes("elder") ||
    p.includes("senior") ||
    p.includes("health") ||
    p.includes("medic") ||
    p.includes("hospital")
  )
    return require("@/assets/images/causes/cause-health.png");
  if (
    p.includes("animal") ||
    p.includes("cow") ||
    p.includes("gau") ||
    p.includes("pashu") ||
    p.includes("wildlife")
  )
    return require("@/assets/images/causes/cause-animals.png");
  if (
    p.includes("environ") ||
    p.includes("tree") ||
    p.includes("forest") ||
    p.includes("climate")
  )
    return require("@/assets/images/causes/cause-environment.png");
  if (
    p.includes("women") ||
    p.includes("mahila") ||
    p.includes("girl") ||
    p.includes("maternal")
  )
    return require("@/assets/images/causes/cause-women-care.png");
  if (p.includes("blood") || p.includes("rakta"))
    return require("@/assets/images/causes/cause-blood.png");
  if (
    p.includes("veteran") ||
    p.includes("soldier") ||
    p.includes("military") ||
    p.includes("army") ||
    p.includes("hero") ||
    p.includes("defence") ||
    p.includes("defense")
  )
    return require("@/assets/images/causes/cause-veterans.png");

  return require("@/assets/images/causes/cause-general.png");
}

type GrahaConfig = (typeof GRAHAS)[number];

function PlanetBadge({ graha, scale, isHindi }: { graha: GrahaConfig; scale: number; isHindi: boolean }) {
  const shimmer = useRef(new Animated.Value(0)).current;

  useEffect(() => {
    const loop = Animated.loop(
      Animated.sequence([
        Animated.delay(2800),
        Animated.timing(shimmer, {
          toValue: 1,
          duration: 550,
          easing: Easing.out(Easing.ease),
          useNativeDriver: false, // false so overflow:hidden clips the streak on Android
        }),
        Animated.timing(shimmer, {
          toValue: 0,
          duration: 0,
          useNativeDriver: false,
        }),
      ]),
    );
    loop.start();
    return () => loop.stop();
  }, [shimmer]);

  const streakX = shimmer.interpolate({
    inputRange: [0, 1],
    outputRange: [-30, 72],
  });

  return (
    <View
      style={[
        styles.planetPill,
        { backgroundColor: graha.chipColor + "CC", overflow: "hidden" },
      ]}
    >
      <Text style={[styles.planetPillText, { fontSize: 9 * scale }]}>
        {isHindi ? graha.hindi : graha.key}
      </Text>
      {/* Shimmer streak — sweeps diagonally like a "NEW" badge glare */}
      <Animated.View
        pointerEvents="none"
        style={{
          position: "absolute",
          top: 0,
          bottom: 0,
          width: 14,
          backgroundColor: "rgba(255,255,255,0.52)",
          transform: [{ translateX: streakX }, { skewX: "-18deg" }],
        }}
      />
    </View>
  );
}

type NGOItem = {
  id: string;
  name: string;
  causes: string[];
  planetKey: string;
  imageSource: any;
};

type Props = { title: string };

export default function FeaturedNGOCarousel({ title }: Props) {
  const router = useRouter();
  const { t, i18n } = useTranslation("home");
  const isHindi = i18n.language === "hi";
  const scale = useHomeScale();
  const { width: windowWidth } = useWindowDimensions();

  const cardWidth = (windowWidth - spacing.lg * 2) * 0.42;
  const avatarSize = AVATAR_SIZE * scale;
  const imageHeight = 80 * scale;

  const [ngos, setNgos] = useState<NGOItem[]>([]);
  const [activeIndex, setActiveIndex] = useState(0);

  useEffect(() => {
    const toItems = (list: any[]): NGOItem[] =>
      list.slice(0, 10).map((ngo: any) => ({
        id: ngo.id,
        name: ngo.name,
        causes: ngo.causes ?? [],
        planetKey: derivePlanetKey(ngo.causes ?? []),
        imageSource: getCauseImageSource(ngo.causes ?? []),
      }));

    // Show cached data immediately, then refresh in background
    readNGOCache().then((cached) => {
      if (cached?.length) setNgos(toItems(cached));
    });

    ApiService.getNGOs({ limit: 50 })
      .then((response: any) => {
        const list: any[] = Array.isArray(response)
          ? response
          : (response.results ?? response.ngos ?? []);
        if (list.length) {
          setNgos(toItems(list));
          writeNGOCache(list); // shared cache for both NGO screens
        }
      })
      .catch((err) => console.error("Featured NGOs:", err));
  }, []);

  const onViewableItemsChanged = useRef(({ viewableItems }: any) => {
    if (viewableItems.length > 0) setActiveIndex(viewableItems[0].index ?? 0);
  }).current;

  const viewabilityConfig = useRef({ itemVisiblePercentThreshold: 50 }).current;

  if (ngos.length === 0) return null;

  return (
    <View>
      <SectionHeader
        title={title}
        actionLabel={t("viewAll") + " ›"}
        onPressAction={() => router.push("/ngos")}
      />

      {/* Carousel — break out of parent horizontal padding to reach screen edges */}
      <View style={{ marginHorizontal: -spacing.lg }}>
        <FlatList
          data={ngos}
          keyExtractor={(item) => item.id}
          horizontal
          showsHorizontalScrollIndicator={false}
          snapToInterval={cardWidth + CARD_GAP * scale}
          decelerationRate="fast"
          onViewableItemsChanged={onViewableItemsChanged}
          viewabilityConfig={viewabilityConfig}
          contentContainerStyle={{
            paddingHorizontal: spacing.lg,
            gap: CARD_GAP * scale,
          }}
          renderItem={({ item }) => {
            const graha = GRAHAS.find((g) => g.key === item.planetKey);
            return (
              <TouchableOpacity
                style={[styles.card, { width: cardWidth }]}
                activeOpacity={0.85}
                onPress={() => router.push(`/ngos/${item.id}`)}
              >
                <View style={[styles.imageBanner, { height: imageHeight }]}>
                  <Image
                    source={item.imageSource}
                    style={{ width: "100%", height: "100%" }}
                    resizeMode="cover"
                  />
                </View>

                <View
                  style={[
                    styles.body,
                    {
                      paddingTop: 4 * scale,
                      paddingHorizontal: 8 * scale,
                      paddingBottom: 4 * scale,
                    },
                  ]}
                >
                  <Text
                    style={[styles.ngoName, { fontSize: 12 * scale }]}
                    numberOfLines={2}
                  >
                    {trimNGOName(item.name)}
                  </Text>
                  <View
                    style={[
                      styles.causeRow,
                      { marginTop: 3 * scale, gap: 4 * scale },
                    ]}
                  >
                    {item.causes[0] ? (
                      <Text
                        style={[styles.causeName, { fontSize: 10 * scale }]}
                        numberOfLines={1}
                      >
                        {formatCause(item.causes[0])}
                      </Text>
                    ) : null}
                    {graha && (
                      <>
                        <Text
                          style={[styles.causeSep, { fontSize: 10 * scale }]}
                        >
                          •
                        </Text>
                        <PlanetBadge graha={graha} scale={scale} isHindi={isHindi} />
                      </>
                    )}
                  </View>
                </View>
              </TouchableOpacity>
            );
          }}
        />
      </View>

      {/* Dots */}
      <View style={[styles.dots, { marginTop: 4 * scale, gap: 5 * scale }]}>
        {ngos.map((_, i) => (
          <View
            key={i}
            style={[
              styles.dot,
              { height: 5 * scale, borderRadius: 3 * scale },
              i === activeIndex
                ? { width: 14 * scale, backgroundColor: colors.purple[600] }
                : { width: 5 * scale, backgroundColor: colors.ink[500] },
            ]}
          />
        ))}
      </View>
    </View>
  );
}

const styles = StyleSheet.create({
  card: {
    borderRadius: radius.xl,
    overflow: "hidden",
    backgroundColor: colors.white,
    borderWidth: 1,
    borderColor: colors.purple[100],
    shadowColor: "#000",
    shadowOffset: { width: 0, height: 2 },
    shadowOpacity: 0.08,
    shadowRadius: 8,
    elevation: 3,
  },
  imageBanner: {
    width: "100%",
    backgroundColor: colors.white,
  },
  causeRow: {
    flexDirection: "row",
    alignItems: "center",
    flexWrap: "wrap",
  },
  causeSep: {
    color: colors.ink[300],
  },
  planetPill: {
    borderRadius: 20,
    paddingHorizontal: 6,
    paddingVertical: 2,
  },
  planetPillText: {
    color: colors.ink[900],
    fontWeight: "700",
  },
  body: {
    backgroundColor: colors.white,
  },
  ngoName: {
    fontWeight: "800",
    color: colors.ink[900],
  },
  causeName: {
    color: colors.ink[500],
    textTransform: "capitalize",
  },
  dots: {
    flexDirection: "row",
    justifyContent: "center",
    alignItems: "center",
  },
  dot: {
    borderRadius: 3,
  },
});
