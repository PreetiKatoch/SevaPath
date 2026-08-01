import React, { useEffect, useRef } from "react";
import { ScrollView, StyleSheet, Text, TouchableOpacity, View } from "react-native";
import { colors } from "@/constants/sevapath-theme";

export const WHEEL_ITEM_HEIGHT = 40;
const VISIBLE_ITEMS = 5;

export type WheelItem = { label: string; value: number };

type Props = {
  items: WheelItem[];
  selectedValue: number;
  onSelect: (value: number) => void;
};

/**
 * Single scrollable, tap-to-select column used by SimpleDatePicker/SimpleTimePicker.
 * Pure React Native (ScrollView + TouchableOpacity) -- no native module, so it works
 * identically in Expo Go and in a compiled build.
 */
export default function WheelColumn({ items, selectedValue, onSelect }: Props) {
  const scrollRef = useRef<ScrollView>(null);

  useEffect(() => {
    const index = items.findIndex((item) => item.value === selectedValue);
    if (index >= 0) {
      scrollRef.current?.scrollTo({ y: index * WHEEL_ITEM_HEIGHT, animated: false });
    }
    // Re-center only when the list itself changes (e.g. days-in-month) or on mount.
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [items.length]);

  return (
    <View style={styles.wrapper}>
      <ScrollView
        ref={scrollRef}
        showsVerticalScrollIndicator={false}
        contentContainerStyle={{
          paddingVertical: (WHEEL_ITEM_HEIGHT * (VISIBLE_ITEMS - 1)) / 2,
        }}
      >
        {items.map((item) => {
          const active = item.value === selectedValue;
          return (
            <TouchableOpacity
              key={item.value}
              style={styles.item}
              activeOpacity={0.6}
              onPress={() => onSelect(item.value)}
            >
              <Text style={[styles.itemText, active && styles.itemTextActive]}>{item.label}</Text>
            </TouchableOpacity>
          );
        })}
      </ScrollView>
    </View>
  );
}

const styles = StyleSheet.create({
  wrapper: {
    flex: 1,
    height: WHEEL_ITEM_HEIGHT * VISIBLE_ITEMS,
  },
  item: {
    height: WHEEL_ITEM_HEIGHT,
    alignItems: "center",
    justifyContent: "center",
  },
  itemText: {
    fontSize: 16,
    color: colors.ink[300],
    fontWeight: "500",
  },
  itemTextActive: {
    fontSize: 18,
    color: colors.ink[900],
    fontWeight: "800",
  },
});
