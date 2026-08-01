import { MaterialCommunityIcons } from "@expo/vector-icons";
import { LinearGradient } from "expo-linear-gradient";
import { useRouter } from "expo-router";
import React, { useEffect, useState } from "react";
import {
  ActivityIndicator,
  Alert,
  RefreshControl,
  ScrollView,
  StyleSheet,
  Text,
  TouchableOpacity,
  View,
} from "react-native";
import { useTranslation } from "react-i18next";
import ApiService from "../services/api.service";
import { goBack } from "@/utils/navigation";

interface FamilyMemberListItem {
  id: string;
  name: string;
  relationship_type: string;
  has_complete_birth_details: boolean;
  current_mahadasha?: string;
}

export default function FamilyMembersScreen() {
  const router = useRouter();
  const { t } = useTranslation("family");
  const [familyMembers, setFamilyMembers] = useState<FamilyMemberListItem[]>([]);
  const [loading, setLoading] = useState(true);
  const [refreshing, setRefreshing] = useState(false);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    loadFamilyMembers();
  }, []);

  const loadFamilyMembers = async () => {
    try {
      setError(null);
      const response: any = await ApiService.getFamilyMembers();
      setFamilyMembers(response.family_members || []);
    } catch (err: any) {
      console.error("Failed to load family members:", err);
      setError(err.message || "Failed to load family members");
    } finally {
      setLoading(false);
    }
  };

  const handleRefresh = async () => {
    setRefreshing(true);
    await loadFamilyMembers();
    setRefreshing(false);
  };

  const handleMemberPress = (id: string) => {
    router.push(`/family-member-detail?id=${id}`);
  };

  const handleAddMember = () => {
    router.push("/family-member-form");
  };

  const getRelationshipIcon = (relationship: string) => {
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

  const renderEmptyState = () => (
    <View style={styles.emptyContainer}>
      <View style={styles.emptyIconCircle}>
        <MaterialCommunityIcons
          name="account-multiple-plus"
          size={64}
          color="#9ca3af"
        />
      </View>
      <Text style={styles.emptyTitle}>{t("list.emptyTitle")}</Text>
      <Text style={styles.emptyText}>{t("list.emptyBody")}</Text>
      <TouchableOpacity style={styles.emptyButton} onPress={handleAddMember}>
        <LinearGradient
          colors={["#fa820b", "#e67e22"]}
          style={styles.emptyButtonGradient}
        >
          <MaterialCommunityIcons
            name="plus"
            size={20}
            color="#fff"
            style={{ marginRight: 8 }}
          />
          <Text style={styles.emptyButtonText}>{t("list.addFirst")}</Text>
        </LinearGradient>
      </TouchableOpacity>
    </View>
  );

  const renderErrorState = () => (
    <View style={styles.emptyContainer}>
      <View style={styles.errorIconCircle}>
        <MaterialCommunityIcons
          name="alert-circle"
          size={64}
          color="#ef4444"
        />
      </View>
      <Text style={styles.emptyTitle}>{t("list.loadFailedTitle")}</Text>
      <Text style={styles.emptyText}>{error}</Text>
      <TouchableOpacity
        style={styles.retryButton}
        onPress={() => {
          setLoading(true);
          loadFamilyMembers();
        }}
      >
        <Text style={styles.retryButtonText}>{t("list.tryAgain")}</Text>
      </TouchableOpacity>
    </View>
  );

  const renderFamilyMember = (member: FamilyMemberListItem) => (
    <TouchableOpacity
      key={member.id}
      style={styles.memberCard}
      onPress={() => handleMemberPress(member.id)}
      activeOpacity={0.7}
    >
      <View style={styles.memberIconContainer}>
        <MaterialCommunityIcons
          name={getRelationshipIcon(member.relationship_type) as any}
          size={28}
          color="#fa820b"
        />
      </View>
      <View style={styles.memberInfo}>
        <View style={styles.memberHeader}>
          <Text style={styles.memberName}>{member.name}</Text>
          {!member.has_complete_birth_details && (
            <View style={styles.incompleteBadge}>
              <MaterialCommunityIcons
                name="alert-circle"
                size={14}
                color="#f59e0b"
              />
            </View>
          )}
        </View>
        <Text style={styles.memberRelationship}>
          {t(`relationships.${member.relationship_type}`, { defaultValue: member.relationship_type })}
        </Text>
        {member.current_mahadasha && (
          <View style={styles.dashaContainer}>
            <MaterialCommunityIcons
              name="star-circle"
              size={14}
              color="#7c3aed"
            />
            <Text style={styles.dashaText}>{t("list.dashaSuffix", { planet: member.current_mahadasha })}</Text>
          </View>
        )}
      </View>
      <MaterialCommunityIcons
        name="chevron-right"
        size={24}
        color="#d1d5db"
      />
    </TouchableOpacity>
  );

  return (
    <LinearGradient colors={["#1a162e", "#2a2250"]} style={{ flex: 1 }}>
      <View style={styles.container}>
        {/* Header */}
        <View style={styles.header}>
          <TouchableOpacity
            style={styles.backButton}
            onPress={() => goBack(router)}
          >
            <MaterialCommunityIcons
              name="arrow-left"
              size={24}
              color="#fff"
            />
          </TouchableOpacity>
          <Text style={styles.headerTitle}>{t("list.headerTitle")}</Text>
          <View style={{ width: 40 }} />
        </View>

        {/* Content */}
        {loading ? (
          <View style={styles.loadingContainer}>
            <ActivityIndicator size="large" color="#fa820b" />
            <Text style={styles.loadingText}>{t("list.loadingText")}</Text>
          </View>
        ) : error ? (
          renderErrorState()
        ) : familyMembers.length === 0 ? (
          renderEmptyState()
        ) : (
          <>
            {/* Count Header */}
            <View style={styles.countHeader}>
              <Text style={styles.countText}>
                {t("list.memberCount", { count: familyMembers.length })}
              </Text>
            </View>

            {/* Family Members List */}
            <ScrollView
              style={styles.scrollView}
              contentContainerStyle={styles.scrollContent}
              refreshControl={
                <RefreshControl
                  refreshing={refreshing}
                  onRefresh={handleRefresh}
                  tintColor="#fa820b"
                  colors={["#fa820b"]}
                />
              }
            >
              {familyMembers.map(renderFamilyMember)}
            </ScrollView>
          </>
        )}

        {/* Floating Action Button */}
        {!loading && !error && (
          <TouchableOpacity
            style={styles.fab}
            onPress={handleAddMember}
            activeOpacity={0.8}
          >
            <LinearGradient
              colors={["#fa820b", "#e67e22"]}
              style={styles.fabGradient}
            >
              <MaterialCommunityIcons name="plus" size={28} color="#fff" />
            </LinearGradient>
          </TouchableOpacity>
        )}
      </View>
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
  countHeader: {
    paddingHorizontal: 20,
    paddingVertical: 12,
  },
  countText: {
    fontSize: 14,
    fontWeight: "600",
    color: "#d1d5db",
    textTransform: "uppercase",
    letterSpacing: 0.5,
  },
  scrollView: {
    flex: 1,
  },
  scrollContent: {
    padding: 16,
    paddingBottom: 100,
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
  emptyContainer: {
    flex: 1,
    justifyContent: "center",
    alignItems: "center",
    paddingHorizontal: 40,
  },
  emptyIconCircle: {
    width: 120,
    height: 120,
    borderRadius: 60,
    backgroundColor: "rgba(255, 255, 255, 0.05)",
    alignItems: "center",
    justifyContent: "center",
    marginBottom: 24,
  },
  errorIconCircle: {
    width: 120,
    height: 120,
    borderRadius: 60,
    backgroundColor: "rgba(239, 68, 68, 0.1)",
    alignItems: "center",
    justifyContent: "center",
    marginBottom: 24,
  },
  emptyTitle: {
    fontSize: 24,
    fontWeight: "700",
    color: "#fff",
    marginBottom: 12,
    textAlign: "center",
  },
  emptyText: {
    fontSize: 16,
    color: "#9ca3af",
    textAlign: "center",
    lineHeight: 24,
    marginBottom: 32,
  },
  emptyButton: {
    borderRadius: 16,
    overflow: "hidden",
    shadowColor: "#fa820b",
    shadowOffset: { width: 0, height: 4 },
    shadowOpacity: 0.3,
    shadowRadius: 8,
    elevation: 8,
  },
  emptyButtonGradient: {
    flexDirection: "row",
    alignItems: "center",
    paddingVertical: 16,
    paddingHorizontal: 32,
  },
  emptyButtonText: {
    fontSize: 16,
    fontWeight: "700",
    color: "#fff",
  },
  retryButton: {
    backgroundColor: "rgba(255, 255, 255, 0.1)",
    paddingVertical: 12,
    paddingHorizontal: 32,
    borderRadius: 12,
    borderWidth: 1,
    borderColor: "rgba(255, 255, 255, 0.2)",
  },
  retryButtonText: {
    fontSize: 16,
    fontWeight: "600",
    color: "#fff",
  },
  memberCard: {
    flexDirection: "row",
    alignItems: "center",
    backgroundColor: "rgba(255, 255, 255, 0.95)",
    borderRadius: 16,
    padding: 16,
    marginBottom: 12,
    shadowColor: "#000",
    shadowOffset: { width: 0, height: 2 },
    shadowOpacity: 0.1,
    shadowRadius: 4,
    elevation: 3,
  },
  memberIconContainer: {
    width: 56,
    height: 56,
    borderRadius: 28,
    backgroundColor: "#fff8e1",
    alignItems: "center",
    justifyContent: "center",
    marginRight: 16,
  },
  memberInfo: {
    flex: 1,
  },
  memberHeader: {
    flexDirection: "row",
    alignItems: "center",
    marginBottom: 4,
  },
  memberName: {
    fontSize: 18,
    fontWeight: "700",
    color: "#1f2937",
    marginRight: 8,
  },
  incompleteBadge: {
    width: 20,
    height: 20,
    borderRadius: 10,
    backgroundColor: "#fef3c7",
    alignItems: "center",
    justifyContent: "center",
  },
  memberRelationship: {
    fontSize: 14,
    color: "#6b7280",
    marginBottom: 4,
  },
  dashaContainer: {
    flexDirection: "row",
    alignItems: "center",
    marginTop: 4,
  },
  dashaText: {
    fontSize: 13,
    color: "#7c3aed",
    fontWeight: "600",
    marginLeft: 4,
  },
  fab: {
    position: "absolute",
    bottom: 24,
    right: 24,
    width: 64,
    height: 64,
    borderRadius: 32,
    shadowColor: "#fa820b",
    shadowOffset: { width: 0, height: 4 },
    shadowOpacity: 0.4,
    shadowRadius: 8,
    elevation: 8,
  },
  fabGradient: {
    width: 64,
    height: 64,
    borderRadius: 32,
    alignItems: "center",
    justifyContent: "center",
  },
});
