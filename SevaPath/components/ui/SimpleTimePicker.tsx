import React, { useEffect, useMemo, useState } from "react";
import { Modal, StyleSheet, Text, TouchableOpacity, View } from "react-native";
import { colors, radius, spacing } from "@/constants/sevapath-theme";
import WheelColumn, { WHEEL_ITEM_HEIGHT } from "./WheelColumn";

type Props = {
  visible: boolean;
  value: Date;
  title?: string;
  onClose: () => void;
  onChange: (date: Date) => void;
};

/**
 * Pure-JS time picker (24-hour hour/minute wheels) -- replaces
 * @react-native-community/datetimepicker for the same reason as SimpleDatePicker.
 * 24-hour format avoids AM/PM mixups, which matters for birth-time accuracy here.
 */
export default function SimpleTimePicker({ visible, value, title = "Select Time", onClose, onChange }: Props) {
  const [hour, setHour] = useState(value.getHours());
  const [minute, setMinute] = useState(value.getMinutes());

  useEffect(() => {
    if (visible) {
      setHour(value.getHours());
      setMinute(value.getMinutes());
    }
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [visible]);

  const hours = useMemo(
    () => Array.from({ length: 24 }, (_, i) => ({ label: i.toString().padStart(2, "0"), value: i })),
    [],
  );
  const minutes = useMemo(
    () => Array.from({ length: 60 }, (_, i) => ({ label: i.toString().padStart(2, "0"), value: i })),
    [],
  );

  const handleDone = () => {
    const next = new Date(value);
    next.setHours(hour, minute, 0, 0);
    onChange(next);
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
            <WheelColumn items={hours} selectedValue={hour} onSelect={setHour} />
            <Text style={styles.colon}>:</Text>
            <WheelColumn items={minutes} selectedValue={minute} onSelect={setMinute} />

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
    alignItems: "center",
    justifyContent: "center",
    paddingHorizontal: spacing.xxxl,
    marginTop: spacing.sm,
    position: "relative",
  },
  colon: { fontSize: 18, fontWeight: "800", color: colors.ink[900], marginHorizontal: spacing.sm },
  centerBand: {
    position: "absolute",
    left: spacing.xxxl,
    right: spacing.xxxl,
    top: WHEEL_ITEM_HEIGHT * 2,
    height: WHEEL_ITEM_HEIGHT,
    borderTopWidth: 1,
    borderBottomWidth: 1,
    borderColor: colors.border,
  },
});
