import React, { useEffect, useRef, useState } from "react";
import {
  ActivityIndicator,
  StyleSheet,
  Text,
  TextInput,
  TextInputProps,
  TouchableOpacity,
  View,
} from "react-native";

import ApiService from "@/services/api.service";
import { colors, radius, spacing } from "@/constants/sevapath-theme";

type Suggestion = { display_name: string; latitude: number; longitude: number };

type Props = Omit<TextInputProps, "onChangeText" | "value"> & {
  value: string;
  onChangeText: (text: string) => void;
};

const MIN_QUERY_LENGTH = 3;
const DEBOUNCE_MS = 400;

/**
 * Free-text place input with live suggestions from the backend's Nominatim-backed
 * /api/geo/search-places, so a birth-place entry resolves to a real, geocodable
 * place instead of failing dasha calculation later on a typo or ambiguous name.
 * Renders its own dropdown -- give the wrapping View position:relative isn't
 * needed by callers, this component handles it internally.
 */
export default function PlaceAutocompleteInput({ value, onChangeText, style, ...rest }: Props) {
  const [suggestions, setSuggestions] = useState<Suggestion[]>([]);
  const [loading, setLoading] = useState(false);
  const [focused, setFocused] = useState(false);
  const debounceRef = useRef<ReturnType<typeof setTimeout> | null>(null);
  const requestIdRef = useRef(0);

  useEffect(() => {
    if (debounceRef.current) clearTimeout(debounceRef.current);

    if (value.trim().length < MIN_QUERY_LENGTH) {
      setSuggestions([]);
      setLoading(false);
      return;
    }

    setLoading(true);
    debounceRef.current = setTimeout(async () => {
      const requestId = ++requestIdRef.current;
      try {
        const results: any = await ApiService.searchPlaces(value.trim());
        if (requestId === requestIdRef.current) {
          setSuggestions(Array.isArray(results) ? results : []);
        }
      } catch {
        if (requestId === requestIdRef.current) setSuggestions([]);
      } finally {
        if (requestId === requestIdRef.current) setLoading(false);
      }
    }, DEBOUNCE_MS);

    return () => {
      if (debounceRef.current) clearTimeout(debounceRef.current);
    };
  }, [value]);

  const handleSelect = (item: Suggestion) => {
    onChangeText(item.display_name);
    setSuggestions([]);
  };

  const showDropdown = focused && value.trim().length >= MIN_QUERY_LENGTH && (loading || suggestions.length > 0);

  return (
    <View style={styles.wrapper}>
      <TextInput
        {...rest}
        value={value}
        onChangeText={onChangeText}
        onFocus={() => setFocused(true)}
        onBlur={() => setTimeout(() => setFocused(false), 150)}
        style={style}
      />
      {showDropdown && (
        <View style={styles.dropdown}>
          {loading ? (
            <View style={styles.loadingRow}>
              <ActivityIndicator size="small" color={colors.purple[600]} />
            </View>
          ) : (
            suggestions.map((item, index) => (
              <TouchableOpacity
                key={`${item.latitude}-${item.longitude}-${index}`}
                style={styles.suggestionItem}
                onPress={() => handleSelect(item)}
              >
                <Text style={styles.suggestionText} numberOfLines={2}>
                  {item.display_name}
                </Text>
              </TouchableOpacity>
            ))
          )}
        </View>
      )}
    </View>
  );
}

const styles = StyleSheet.create({
  wrapper: { position: "relative", zIndex: 20 },
  dropdown: {
    position: "absolute",
    top: "100%",
    left: 0,
    right: 0,
    marginTop: 4,
    backgroundColor: colors.surface,
    borderRadius: radius.sm,
    borderWidth: 1,
    borderColor: colors.border,
    overflow: "hidden",
    zIndex: 30,
    elevation: 6,
    shadowColor: "#000",
    shadowOffset: { width: 0, height: 2 },
    shadowOpacity: 0.1,
    shadowRadius: 6,
  },
  loadingRow: { padding: spacing.md, alignItems: "center" },
  suggestionItem: {
    paddingVertical: spacing.sm + 2,
    paddingHorizontal: spacing.md,
    borderBottomWidth: 1,
    borderBottomColor: colors.border,
  },
  suggestionText: { fontSize: 13, color: colors.ink[900] },
});
