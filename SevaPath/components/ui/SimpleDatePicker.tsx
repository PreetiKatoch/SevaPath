import React, { useEffect, useMemo, useState } from "react";
import { Modal, StyleSheet, Text, TouchableOpacity, View } from "react-native";
import { colors, radius, spacing } from "@/constants/sevapath-theme";
import WheelColumn, { WHEEL_ITEM_HEIGHT } from "./WheelColumn";

const MONTH_LABELS = [
  "Jan", "Feb", "Mar", "Apr", "May", "Jun",
  "Jul", "Aug", "Sep", "Oct", "Nov", "Dec",
];

function daysInMonth(year: number, monthIndex: number) {
  return new Date(year, monthIndex + 1, 0).getDate();
}

type Props = {
  visible: boolean;
  value: Date;
  minimumDate?: Date;
  maximumDate?: Date;
  title?: string;
  onClose: () => void;
  onChange: (date: Date) => void;
};

/**
 * Pure-JS date picker (day/month/year wheels) -- replaces
 * @react-native-community/datetimepicker, which needs a native build and
 * silently fails to render in Expo Go under the New Architecture.
 */
export default function SimpleDatePicker({
  visible,
  value,
  minimumDate,
  maximumDate,
  title = "Select Date",
  onClose,
  onChange,
}: Props) {
  const [day, setDay] = useState(value.getDate());
  const [month, setMonth] = useState(value.getMonth());
  const [year, setYear] = useState(value.getFullYear());

  // Reset the wheels to the incoming value each time the picker opens.
  useEffect(() => {
    if (visible) {
      setDay(value.getDate());
      setMonth(value.getMonth());
      setYear(value.getFullYear());
    }
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [visible]);

  const minYear = minimumDate?.getFullYear() ?? new Date().getFullYear() - 100;
  const maxYear = maximumDate?.getFullYear() ?? new Date().getFullYear();

  const years = useMemo(
    () =>
      Array.from({ length: maxYear - minYear + 1 }, (_, i) => {
        const y = minYear + i;
        return { label: String(y), value: y };
      }),
    [minYear, maxYear],
  );

  const months = useMemo(
    () => MONTH_LABELS.map((label, i) => ({ label, value: i })),
    [],
  );

  const days = useMemo(() => {
    const count = daysInMonth(year, month);
    return Array.from({ length: count }, (_, i) => ({ label: String(i + 1), value: i + 1 }));
  }, [year, month]);

  // Clamp day when switching to a shorter month (e.g. 31 -> Feb).
  useEffect(() => {
    const maxDay = daysInMonth(year, month);
    if (day > maxDay) setDay(maxDay);
  }, [year, month, day]);

  const handleDone = () => {
    onChange(new Date(year, month, day));
    onClose();
  };

  return (
    <Modal visible={visible} transparent animationType="slide" onRequestClose={onClose}>
      <View style={styles.overlay}>
        <View style={styles.sheet}>
          <View style={styles.header}>
            <TouchableOpacity onPress={onClose} hitSlop={8}>
              <Text style={styles.headerBtn}>Cancel</Text>
            </TouchableOpacity>
            <Text style={styles.headerTitle}>{title}</Text>
            <TouchableOpacity onPress={handleDone} hitSlop={8}>
              <Text style={[styles.headerBtn, styles.headerBtnPrimary]}>Done</Text>
            </TouchableOpacity>
          </View>

          <View style={styles.wheelRow}>
            <WheelColumn items={days} selectedValue={day} onSelect={setDay} />
            <WheelColumn items={months} selectedValue={month} onSelect={setMonth} />
            <WheelColumn items={years} selectedValue={year} onSelect={setYear} />

            {/* Center selection band, purely visual. */}
            <View pointerEvents="none" style={styles.centerBand} />
          </View>
        </View>
      </View>
    </Modal>
  );
}

const styles = StyleSheet.create({
  overlay: {
    flex: 1,
    backgroundColor: "rgba(0,0,0,0.4)",
    justifyContent: "flex-end",
  },
  sheet: {
    backgroundColor: colors.surface,
    borderTopLeftRadius: radius.xl,
    borderTopRightRadius: radius.xl,
    paddingBottom: spacing.xl,
  },
  header: {
    flexDirection: "row",
    justifyContent: "space-between",
    alignItems: "center",
    padding: spacing.lg,
    borderBottomWidth: 1,
    borderBottomColor: colors.border,
  },
  headerTitle: { fontSize: 15, fontWeight: "700", color: colors.ink[900] },
  headerBtn: { fontSize: 15, fontWeight: "600", color: colors.ink[500] },
  headerBtnPrimary: { color: colors.purple[600], fontWeight: "800" },
  wheelRow: {
    flexDirection: "row",
    paddingHorizontal: spacing.lg,
    marginTop: spacing.sm,
    position: "relative",
  },
  centerBand: {
    position: "absolute",
    left: spacing.lg,
    right: spacing.lg,
    top: WHEEL_ITEM_HEIGHT * 2,
    height: WHEEL_ITEM_HEIGHT,
    borderTopWidth: 1,
    borderBottomWidth: 1,
    borderColor: colors.border,
  },
});
