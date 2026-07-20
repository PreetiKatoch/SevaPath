import React from "react";
import { ScrollView, StyleSheet, View } from "react-native";
import { useRouter } from "expo-router";

import PlanetAvatar from "@/components/ui/PlanetAvatar";
import SectionHeader from "@/components/ui/SectionHeader";
import { GRAHAS } from "@/app/staticdata/aboutgrahas";
import { spacing } from "@/constants/sevapath-theme";

type Props = {
  /** Highlight the donor's current-Mahadasha planet, if known. */
  activeGraha?: string | null;
  title: string;
};

/**
 * "Explore by Planet" row on Home — supersedes the old NavagrahaCard carousel with a
 * simpler icon row built on the shared PlanetAvatar primitive. Routes to the interim
 * navgraha-remedies screen until the dedicated Planet Detail screen ships.
 */
export default function PlanetRow({ activeGraha, title }: Props) {
  const router = useRouter();

  return (
    <View>
      <SectionHeader title={title} />
      <ScrollView horizontal showsHorizontalScrollIndicator={false} contentContainerStyle={styles.row}>
        {GRAHAS.map((g) => (
          <PlanetAvatar
            key={g.key}
            grahaKey={g.key}
            icon={g.icon}
            chipColor={g.chipColor}
            active={activeGraha === g.key}
            onPress={() => router.push(`/navgraha-remedies?graha=${g.key}`)}
          />
        ))}
      </ScrollView>
    </View>
  );
}

const styles = StyleSheet.create({
  row: {
    gap: spacing.md,
    paddingRight: spacing.lg,
  },
});
