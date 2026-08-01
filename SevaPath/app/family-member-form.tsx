import { MaterialCommunityIcons } from "@expo/vector-icons";
import { LinearGradient } from "expo-linear-gradient";
import { useLocalSearchParams, useRouter } from "expo-router";
import React, { useEffect, useState } from "react";
import {
  ActivityIndicator,
  Alert,
  KeyboardAvoidingView,
  Modal,
  Platform,
  ScrollView,
  StyleSheet,
  Text,
  TextInput,
  TouchableOpacity,
  View,
} from "react-native";
import { useTranslation } from "react-i18next";
import ApiService from "../services/api.service";
import SimpleDatePicker from "@/components/ui/SimpleDatePicker";
import SimpleTimePicker from "@/components/ui/SimpleTimePicker";
import PlaceAutocompleteInput from "@/components/ui/PlaceAutocompleteInput";
import { goBack } from "@/utils/navigation";

type RelationshipType = "Child" | "Spouse" | "Parent" | "Sibling" | "Grandparent" | "Grandchild" | "Other";

interface FormData {
  name: string;
  relationship_type: RelationshipType;
  birth_date: Date;
  birth_time: Date;
  birth_place: string;
}

interface FormErrors {
  name?: string;
  relationship_type?: string;
  birth_date?: string;
  birth_time?: string;
  birth_place?: string;
}

export default function FamilyMemberFormScreen() {
  const router = useRouter();
  const { t } = useTranslation("family");
  const params = useLocalSearchParams();
  const { id, mode } = params as { id?: string; mode?: string };
  const isEditMode = mode === "edit" && id;

  const [loading, setLoading] = useState(isEditMode);
  const [submitting, setSubmitting] = useState(false);
  const [showDatePicker, setShowDatePicker] = useState(false);
  const [showTimePicker, setShowTimePicker] = useState(false);
  const [showRelationshipPicker, setShowRelationshipPicker] = useState(false);

  const [formData, setFormData] = useState<FormData>({
    name: "",
    relationship_type: "Child",
    birth_date: new Date(),
    birth_time: new Date(),
    birth_place: "",
  });

  const [errors, setErrors] = useState<FormErrors>({});

  useEffect(() => {
    if (isEditMode) {
      loadFamilyMember();
    }
  }, [id]);

  const loadFamilyMember = async () => {
    try {
      const data: any = await ApiService.getFamilyMemberById(id!);
      
      // Parse date and time from strings
      const birthDate = new Date(data.birth_date);
      const [hours, minutes] = data.birth_time.split(":");
      const birthTime = new Date();
      birthTime.setHours(parseInt(hours), parseInt(minutes), 0);

      setFormData({
        name: data.name,
        relationship_type: data.relationship_type,
        birth_date: birthDate,
        birth_time: birthTime,
        birth_place: data.birth_place,
      });
    } catch (err: any) {
      console.error("Failed to load family member:", err);
      Alert.alert(t("detail.errorTitle"), err.message || t("form.loadFailedBody"));
      goBack(router);
    } finally {
      setLoading(false);
    }
  };

  const validateForm = (): boolean => {
    const newErrors: FormErrors = {};

    // Validate name
    if (!formData.name.trim()) {
      newErrors.name = t("form.nameRequired");
    } else if (formData.name.trim().length < 2) {
      newErrors.name = t("form.nameTooShort");
    } else if (formData.name.trim().length > 200) {
      newErrors.name = t("form.nameTooLong");
    }

    // Validate relationship type
    if (!formData.relationship_type) {
      newErrors.relationship_type = t("form.relationshipRequired");
    }

    // Validate birth date
    const today = new Date();
    today.setHours(0, 0, 0, 0);
    const birthDate = new Date(formData.birth_date);
    birthDate.setHours(0, 0, 0, 0);

    if (birthDate > today) {
      newErrors.birth_date = t("form.birthDateFuture");
    } else if (formData.birth_date.getFullYear() < 1900) {
      newErrors.birth_date = t("form.birthDateTooOld");
    }

    // Validate birth place
    if (!formData.birth_place.trim()) {
      newErrors.birth_place = t("form.birthPlaceRequired");
    } else if (formData.birth_place.trim().length < 2) {
      newErrors.birth_place = t("form.birthPlaceTooShort");
    } else if (formData.birth_place.trim().length > 200) {
      newErrors.birth_place = t("form.birthPlaceTooLong");
    }

    setErrors(newErrors);
    return Object.keys(newErrors).length === 0;
  };

  const handleSubmit = async () => {
    if (!validateForm()) {
      Alert.alert(t("form.validationErrorTitle"), t("form.validationErrorBody"));
      return;
    }

    try {
      setSubmitting(true);

      // Format date and time for API
      const birthDateStr = formData.birth_date.toISOString().split("T")[0];
      const birthTimeStr = `${formData.birth_time.getHours().toString().padStart(2, "0")}:${formData.birth_time.getMinutes().toString().padStart(2, "0")}:00`;

      const payload = {
        name: formData.name.trim(),
        relationship_type: formData.relationship_type,
        birth_date: birthDateStr,
        birth_time: birthTimeStr,
        birth_place: formData.birth_place.trim(),
      };

      if (isEditMode) {
        await ApiService.updateFamilyMember(id!, payload);
        Alert.alert(
          t("detail.deleteSuccessTitle"),
          t("form.updateSuccessBody"),
          [{ text: "OK", onPress: () => goBack(router) }]
        );
      } else {
        await ApiService.createFamilyMember(payload);
        Alert.alert(
          t("detail.deleteSuccessTitle"),
          t("form.addSuccessBody"),
          [{ text: "OK", onPress: () => goBack(router) }]
        );
      }
    } catch (err: any) {
      console.error("Failed to save family member:", err);
      Alert.alert(t("detail.errorTitle"), err.message || t("form.saveFailedBody"));
    } finally {
      setSubmitting(false);
    }
  };

  const handleDateChange = (selectedDate: Date) => {
    setFormData({ ...formData, birth_date: selectedDate });
    // Clear date error when user selects a date
    if (errors.birth_date) {
      setErrors({ ...errors, birth_date: undefined });
    }
  };

  const handleTimeChange = (selectedTime: Date) => {
    setFormData({ ...formData, birth_time: selectedTime });
  };

  const formatDate = (date: Date) => {
    return date.toLocaleDateString("en-IN", {
      day: "numeric",
      month: "short",
      year: "numeric",
    });
  };

  const formatTime = (date: Date) => {
    const hours = date.getHours();
    const minutes = date.getMinutes();
    const ampm = hours >= 12 ? "PM" : "AM";
    const displayHour = hours % 12 || 12;
    return `${displayHour}:${minutes.toString().padStart(2, "0")} ${ampm}`;
  };

  const relationshipOptions: RelationshipType[] = [
    "Child",
    "Spouse",
    "Parent",
    "Sibling",
    "Grandparent",
    "Grandchild",
    "Other",
  ];

  const getRelationshipIcon = (relationship: RelationshipType) => {
    const icons: { [key: string]: string } = {
      Child: "human-child",
      Spouse: "heart",
      Parent: "human-male-female",
      Sibling: "account-group",
      Grandparent: "account-supervisor",
      Grandchild: "baby-face",
      Other: "account",
    };
    return icons[relationship] || "account";
  };

  if (loading) {
    return (
      <LinearGradient colors={["#1a162e", "#2a2250"]} style={{ flex: 1 }}>
        <View style={styles.container}>
          <View style={styles.header}>
            <TouchableOpacity
              style={styles.backButton}
              onPress={() => goBack(router)}
            >
              <MaterialCommunityIcons name="arrow-left" size={24} color="#fff" />
            </TouchableOpacity>
            <Text style={styles.headerTitle}>
              {isEditMode ? t("form.editTitle") : t("form.addTitle")}
            </Text>
            <View style={{ width: 40 }} />
          </View>
          <View style={styles.loadingContainer}>
            <ActivityIndicator size="large" color="#fa820b" />
            <Text style={styles.loadingText}>{t("form.loading")}</Text>
          </View>
        </View>
      </LinearGradient>
    );
  }

  return (
    <LinearGradient colors={["#1a162e", "#2a2250"]} style={{ flex: 1 }}>
      <KeyboardAvoidingView
        style={{ flex: 1 }}
        behavior={Platform.OS === "ios" ? "padding" : undefined}
      >
        <View style={styles.container}>
          {/* Header */}
          <View style={styles.header}>
            <TouchableOpacity
              style={styles.backButton}
              onPress={() => goBack(router)}
            >
              <MaterialCommunityIcons name="arrow-left" size={24} color="#fff" />
            </TouchableOpacity>
            <Text style={styles.headerTitle}>
              {isEditMode ? t("form.editTitle") : t("form.addTitle")}
            </Text>
            <View style={{ width: 40 }} />
          </View>

          {/* Form */}
          <ScrollView
            style={styles.scrollView}
            contentContainerStyle={styles.scrollContent}
            keyboardShouldPersistTaps="handled"
          >
            <View style={styles.formCard}>
              {/* Name Field */}
              <View style={styles.formGroup}>
                <Text style={styles.label}>
                  {t("form.nameLabel")} <Text style={styles.required}>*</Text>
                </Text>
                <View style={[styles.inputContainer, errors.name && styles.inputError]}>
                  <MaterialCommunityIcons
                    name="account"
                    size={20}
                    color={errors.name ? "#ef4444" : "#9ca3af"}
                    style={styles.inputIcon}
                  />
                  <TextInput
                    style={styles.input}
                    placeholder={t("form.namePlaceholder")}
                    placeholderTextColor="#9ca3af"
                    value={formData.name}
                    onChangeText={(text) => {
                      setFormData({ ...formData, name: text });
                      if (errors.name) {
                        setErrors({ ...errors, name: undefined });
                      }
                    }}
                    maxLength={200}
                  />
                </View>
                {errors.name && (
                  <Text style={styles.errorText}>{errors.name}</Text>
                )}
              </View>

              {/* Relationship Field */}
              <View style={styles.formGroup}>
                <Text style={styles.label}>
                  {t("form.relationshipLabel")} <Text style={styles.required}>*</Text>
                </Text>
                <TouchableOpacity
                  style={[styles.inputContainer, errors.relationship_type && styles.inputError]}
                  onPress={() => setShowRelationshipPicker(true)}
                >
                  <MaterialCommunityIcons
                    name={getRelationshipIcon(formData.relationship_type) as any}
                    size={20}
                    color={errors.relationship_type ? "#ef4444" : "#9ca3af"}
                    style={styles.inputIcon}
                  />
                  <Text style={styles.dateTimeText}>{t(`relationships.${formData.relationship_type}`)}</Text>
                  <MaterialCommunityIcons
                    name="chevron-down"
                    size={20}
                    color="#9ca3af"
                  />
                </TouchableOpacity>
                {errors.relationship_type && (
                  <Text style={styles.errorText}>{errors.relationship_type}</Text>
                )}
              </View>

              {/* Birth Date Field */}
              <View style={styles.formGroup}>
                <Text style={styles.label}>
                  {t("form.dateOfBirthLabel")} <Text style={styles.required}>*</Text>
                </Text>
                <TouchableOpacity
                  style={[styles.inputContainer, errors.birth_date && styles.inputError]}
                  onPress={() => setShowDatePicker(true)}
                >
                  <MaterialCommunityIcons
                    name="calendar"
                    size={20}
                    color={errors.birth_date ? "#ef4444" : "#9ca3af"}
                    style={styles.inputIcon}
                  />
                  <Text style={styles.dateTimeText}>{formatDate(formData.birth_date)}</Text>
                  <MaterialCommunityIcons
                    name="chevron-down"
                    size={20}
                    color="#9ca3af"
                  />
                </TouchableOpacity>
                {errors.birth_date && (
                  <Text style={styles.errorText}>{errors.birth_date}</Text>
                )}
              </View>

              {/* Birth Time Field */}
              <View style={styles.formGroup}>
                <Text style={styles.label}>
                  {t("form.timeOfBirthLabel")} <Text style={styles.required}>*</Text>
                </Text>
                <TouchableOpacity
                  style={styles.inputContainer}
                  onPress={() => setShowTimePicker(true)}
                >
                  <MaterialCommunityIcons
                    name="clock-outline"
                    size={20}
                    color="#9ca3af"
                    style={styles.inputIcon}
                  />
                  <Text style={styles.dateTimeText}>{formatTime(formData.birth_time)}</Text>
                  <MaterialCommunityIcons
                    name="chevron-down"
                    size={20}
                    color="#9ca3af"
                  />
                </TouchableOpacity>
              </View>

              {/* Birth Place Field */}
              <View style={styles.formGroup}>
                <Text style={styles.label}>
                  {t("form.placeOfBirthLabel")} <Text style={styles.required}>*</Text>
                </Text>
                <View style={[styles.inputContainer, errors.birth_place && styles.inputError]}>
                  <MaterialCommunityIcons
                    name="map-marker"
                    size={20}
                    color={errors.birth_place ? "#ef4444" : "#9ca3af"}
                    style={styles.inputIcon}
                  />
                  <View style={{ flex: 1 }}>
                    <PlaceAutocompleteInput
                      style={styles.input}
                      placeholder={t("form.placePlaceholder")}
                      placeholderTextColor="#9ca3af"
                      value={formData.birth_place}
                      onChangeText={(text) => {
                        setFormData({ ...formData, birth_place: text });
                        if (errors.birth_place) {
                          setErrors({ ...errors, birth_place: undefined });
                        }
                      }}
                      maxLength={200}
                    />
                  </View>
                </View>
                {errors.birth_place && (
                  <Text style={styles.errorText}>{errors.birth_place}</Text>
                )}
              </View>

              {/* Info Box */}
              <View style={styles.infoBox}>
                <MaterialCommunityIcons
                  name="information"
                  size={20}
                  color="#3b82f6"
                />
                <Text style={styles.infoText}>{t("form.infoText")}</Text>
              </View>
            </View>

            {/* Action Buttons */}
            <View style={styles.actionButtons}>
              <TouchableOpacity
                style={styles.cancelButton}
                onPress={() => goBack(router)}
                disabled={submitting}
              >
                <Text style={styles.cancelButtonText}>{t("form.cancel")}</Text>
              </TouchableOpacity>

              <TouchableOpacity
                style={styles.saveButton}
                onPress={handleSubmit}
                disabled={submitting}
              >
                <LinearGradient
                  colors={["#fa820b", "#e67e22"]}
                  style={styles.saveButtonGradient}
                >
                  {submitting ? (
                    <ActivityIndicator color="#fff" size="small" />
                  ) : (
                    <>
                      <MaterialCommunityIcons
                        name="check"
                        size={20}
                        color="#fff"
                      />
                      <Text style={styles.saveButtonText}>
                        {isEditMode ? t("form.update") : t("form.save")}
                      </Text>
                    </>
                  )}
                </LinearGradient>
              </TouchableOpacity>
            </View>
          </ScrollView>

          {/* Date Picker */}
          <SimpleDatePicker
            visible={showDatePicker}
            value={formData.birth_date}
            maximumDate={new Date()}
            minimumDate={new Date(1900, 0, 1)}
            title={t("form.dateOfBirthLabel")}
            onClose={() => setShowDatePicker(false)}
            onChange={handleDateChange}
          />

          {/* Time Picker */}
          <SimpleTimePicker
            visible={showTimePicker}
            value={formData.birth_time}
            title={t("form.timeOfBirthLabel")}
            onClose={() => setShowTimePicker(false)}
            onChange={handleTimeChange}
          />

          {/* Relationship Picker Modal */}
          <Modal
            visible={showRelationshipPicker}
            transparent
            animationType="slide"
            onRequestClose={() => setShowRelationshipPicker(false)}
          >
            <View style={styles.modalOverlay}>
              <View style={styles.relationshipModal}>
                <View style={styles.relationshipModalHeader}>
                  <Text style={styles.relationshipModalTitle}>{t("form.selectRelationship")}</Text>
                  <TouchableOpacity
                    onPress={() => setShowRelationshipPicker(false)}
                    style={styles.relationshipModalClose}
                  >
                    <MaterialCommunityIcons name="close" size={24} color="#6b7280" />
                  </TouchableOpacity>
                </View>
                <ScrollView style={styles.relationshipOptions}>
                  {relationshipOptions.map((option) => (
                    <TouchableOpacity
                      key={option}
                      style={[
                        styles.relationshipOption,
                        formData.relationship_type === option && styles.relationshipOptionActive,
                      ]}
                      onPress={() => {
                        setFormData({ ...formData, relationship_type: option });
                        if (errors.relationship_type) {
                          setErrors({ ...errors, relationship_type: undefined });
                        }
                        setShowRelationshipPicker(false);
                      }}
                    >
                      <MaterialCommunityIcons
                        name={getRelationshipIcon(option) as any}
                        size={24}
                        color={formData.relationship_type === option ? "#fa820b" : "#6b7280"}
                      />
                      <Text
                        style={[
                          styles.relationshipOptionText,
                          formData.relationship_type === option && styles.relationshipOptionTextActive,
                        ]}
                      >
                        {t(`relationships.${option}`)}
                      </Text>
                      {formData.relationship_type === option && (
                        <MaterialCommunityIcons name="check" size={24} color="#fa820b" />
                      )}
                    </TouchableOpacity>
                  ))}
                </ScrollView>
              </View>
            </View>
          </Modal>
        </View>
      </KeyboardAvoidingView>
    </LinearGradient>
  );
}

const styles = StyleSheet.create({
  container: {
    flex: 1,
  },
  header: {
    flexDirection: "row",
    alignItems: "center",
    justifyContent: "space-between",
    paddingHorizontal: 16,
    paddingTop: 48,
    paddingBottom: 16,
  },
  backButton: {
    width: 40,
    height: 40,
    borderRadius: 20,
    backgroundColor: "rgba(255, 255, 255, 0.1)",
    alignItems: "center",
    justifyContent: "center",
  },
  headerTitle: {
    fontSize: 20,
    fontWeight: "700",
    color: "#fff",
  },
  loadingContainer: {
    flex: 1,
    justifyContent: "center",
    alignItems: "center",
  },
  loadingText: {
    marginTop: 16,
    fontSize: 16,
    color: "#d1d5db",
  },
  scrollView: {
    flex: 1,
  },
  scrollContent: {
    padding: 16,
    paddingBottom: 32,
  },
  formCard: {
    backgroundColor: "rgba(255, 255, 255, 0.95)",
    borderRadius: 20,
    padding: 20,
    marginBottom: 16,
    shadowColor: "#000",
    shadowOffset: { width: 0, height: 2 },
    shadowOpacity: 0.1,
    shadowRadius: 4,
    elevation: 3,
  },
  formGroup: {
    marginBottom: 20,
  },
  label: {
    fontSize: 14,
    fontWeight: "600",
    color: "#374151",
    marginBottom: 8,
  },
  required: {
    color: "#ef4444",
  },
  inputContainer: {
    flexDirection: "row",
    alignItems: "center",
    backgroundColor: "#f9fafb",
    borderRadius: 12,
    borderWidth: 1,
    borderColor: "#e5e7eb",
    paddingHorizontal: 12,
    height: 50,
  },
  inputError: {
    borderColor: "#ef4444",
    backgroundColor: "#fef2f2",
  },
  inputIcon: {
    marginRight: 8,
  },
  input: {
    flex: 1,
    fontSize: 16,
    color: "#1f2937",
    paddingVertical: 0,
  },
  dateTimeText: {
    flex: 1,
    fontSize: 16,
    color: "#1f2937",
  },
  errorText: {
    fontSize: 12,
    color: "#ef4444",
    marginTop: 4,
    marginLeft: 4,
  },
  infoBox: {
    flexDirection: "row",
    backgroundColor: "#eff6ff",
    borderRadius: 12,
    padding: 12,
    marginTop: 4,
  },
  infoText: {
    flex: 1,
    fontSize: 13,
    color: "#1e40af",
    marginLeft: 8,
    lineHeight: 18,
  },
  actionButtons: {
    flexDirection: "row",
    gap: 12,
  },
  cancelButton: {
    flex: 1,
    backgroundColor: "rgba(255, 255, 255, 0.95)",
    borderRadius: 16,
    paddingVertical: 16,
    alignItems: "center",
    justifyContent: "center",
    borderWidth: 1,
    borderColor: "#e5e7eb",
  },
  cancelButtonText: {
    fontSize: 16,
    fontWeight: "700",
    color: "#6b7280",
  },
  saveButton: {
    flex: 1,
    borderRadius: 16,
    overflow: "hidden",
    shadowColor: "#fa820b",
    shadowOffset: { width: 0, height: 4 },
    shadowOpacity: 0.3,
    shadowRadius: 8,
    elevation: 8,
  },
  saveButtonGradient: {
    flexDirection: "row",
    alignItems: "center",
    justifyContent: "center",
    paddingVertical: 16,
    gap: 8,
  },
  saveButtonText: {
    fontSize: 16,
    fontWeight: "700",
    color: "#fff",
  },
  modalOverlay: {
    flex: 1,
    backgroundColor: "rgba(0, 0, 0, 0.5)",
    justifyContent: "flex-end",
  },
  relationshipModal: {
    backgroundColor: "#fff",
    borderTopLeftRadius: 24,
    borderTopRightRadius: 24,
    maxHeight: "70%",
  },
  relationshipModalHeader: {
    flexDirection: "row",
    alignItems: "center",
    justifyContent: "space-between",
    padding: 20,
    borderBottomWidth: 1,
    borderBottomColor: "#e5e7eb",
  },
  relationshipModalTitle: {
    fontSize: 18,
    fontWeight: "700",
    color: "#1f2937",
  },
  relationshipModalClose: {
    width: 36,
    height: 36,
    borderRadius: 18,
    backgroundColor: "#f3f4f6",
    alignItems: "center",
    justifyContent: "center",
  },
  relationshipOptions: {
    padding: 16,
  },
  relationshipOption: {
    flexDirection: "row",
    alignItems: "center",
    padding: 16,
    borderRadius: 12,
    marginBottom: 8,
    backgroundColor: "#f9fafb",
  },
  relationshipOptionActive: {
    backgroundColor: "#fff8e1",
    borderWidth: 2,
    borderColor: "#fa820b",
  },
  relationshipOptionText: {
    flex: 1,
    fontSize: 16,
    fontWeight: "600",
    color: "#374151",
    marginLeft: 12,
  },
  relationshipOptionTextActive: {
    color: "#fa820b",
  },
});
