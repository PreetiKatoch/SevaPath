import React, { useEffect, useState } from 'react';
import {
  View,
  Text,
  TouchableOpacity,
  Modal,
  StyleSheet,
  ScrollView,
  ActivityIndicator,
  Alert,
} from 'react-native';
import { Ionicons } from '@expo/vector-icons';
import ApiService from '../services/api.service';

export interface Beneficiary {
  id?: string; // undefined for "Self"
  name: string;
  type: 'self' | 'family_member';
  relationship?: string;
}

interface BeneficiarySelectorProps {
  selectedBeneficiary: Beneficiary;
  onBeneficiaryChange: (beneficiary: Beneficiary) => void;
  disabled?: boolean;
}

export default function BeneficiarySelector({
  selectedBeneficiary,
  onBeneficiaryChange,
  disabled = false,
}: BeneficiarySelectorProps) {
  const [modalVisible, setModalVisible] = useState(false);
  const [familyMembers, setFamilyMembers] = useState<any[]>([]);
  const [loading, setLoading] = useState(false);

  useEffect(() => {
    if (modalVisible) {
      loadFamilyMembers();
    }
  }, [modalVisible]);

  const loadFamilyMembers = async () => {
    try {
      setLoading(true);
      const response = await ApiService.getFamilyMembers();
      setFamilyMembers(response.family_members || []);
    } catch (error: any) {
      console.error('Failed to load family members:', error);
      Alert.alert('Error', 'Failed to load family members');
    } finally {
      setLoading(false);
    }
  };

  const handleSelectBeneficiary = (beneficiary: Beneficiary) => {
    onBeneficiaryChange(beneficiary);
    setModalVisible(false);
  };

  const selfBeneficiary: Beneficiary = {
    name: 'Self',
    type: 'self',
  };

  return (
    <View style={styles.container}>
      <Text style={styles.label}>Donation For</Text>
      
      <TouchableOpacity
        style={[styles.selector, disabled && styles.selectorDisabled]}
        onPress={() => !disabled && setModalVisible(true)}
        disabled={disabled}
      >
        <View style={styles.selectorContent}>
          <View style={styles.beneficiaryInfo}>
            <Ionicons
              name={selectedBeneficiary.type === 'self' ? 'person' : 'people'}
              size={20}
              color="#fa820b"
              style={styles.icon}
            />
            <View>
              <Text style={styles.beneficiaryName}>
                {selectedBeneficiary.name}
              </Text>
              {selectedBeneficiary.relationship && (
                <Text style={styles.beneficiaryRelationship}>
                  {selectedBeneficiary.relationship}
                </Text>
              )}
            </View>
          </View>
          <Ionicons name="chevron-down" size={20} color="#666" />
        </View>
      </TouchableOpacity>

      <Modal
        visible={modalVisible}
        transparent
        animationType="slide"
        onRequestClose={() => setModalVisible(false)}
      >
        <View style={styles.modalOverlay}>
          <View style={styles.modalContent}>
            <View style={styles.modalHeader}>
              <Text style={styles.modalTitle}>Select Beneficiary</Text>
              <TouchableOpacity
                onPress={() => setModalVisible(false)}
                style={styles.closeButton}
              >
                <Ionicons name="close" size={24} color="#666" />
              </TouchableOpacity>
            </View>

            {loading ? (
              <View style={styles.loadingContainer}>
                <ActivityIndicator size="large" color="#fa820b" />
                <Text style={styles.loadingText}>Loading family members...</Text>
              </View>
            ) : (
              <ScrollView style={styles.beneficiaryList}>
                {/* Self Option */}
                <TouchableOpacity
                  style={[
                    styles.beneficiaryItem,
                    selectedBeneficiary.type === 'self' && styles.beneficiaryItemSelected,
                  ]}
                  onPress={() => handleSelectBeneficiary(selfBeneficiary)}
                >
                  <View style={styles.beneficiaryItemContent}>
                    <View style={styles.iconContainer}>
                      <Ionicons name="person" size={24} color="#fa820b" />
                    </View>
                    <View style={styles.beneficiaryDetails}>
                      <Text style={styles.beneficiaryItemName}>Self</Text>
                      <Text style={styles.beneficiaryItemSubtext}>
                        Donation for yourself
                      </Text>
                    </View>
                  </View>
                  {selectedBeneficiary.type === 'self' && (
                    <Ionicons name="checkmark-circle" size={24} color="#10b981" />
                  )}
                </TouchableOpacity>

                {/* Family Members */}
                {familyMembers.length > 0 && (
                  <View style={styles.sectionHeader}>
                    <Text style={styles.sectionHeaderText}>Family Members</Text>
                  </View>
                )}

                {familyMembers.map((member) => {
                  const isSelected =
                    selectedBeneficiary.type === 'family_member' &&
                    selectedBeneficiary.id === member.id;

                  return (
                    <TouchableOpacity
                      key={member.id}
                      style={[
                        styles.beneficiaryItem,
                        isSelected && styles.beneficiaryItemSelected,
                      ]}
                      onPress={() =>
                        handleSelectBeneficiary({
                          id: member.id,
                          name: member.name,
                          type: 'family_member',
                          relationship: member.relationship_type,
                        })
                      }
                    >
                      <View style={styles.beneficiaryItemContent}>
                        <View style={styles.iconContainer}>
                          <Ionicons name="people" size={24} color="#7c3aed" />
                        </View>
                        <View style={styles.beneficiaryDetails}>
                          <Text style={styles.beneficiaryItemName}>
                            {member.name}
                          </Text>
                          <Text style={styles.beneficiaryItemSubtext}>
                            {member.relationship_type}
                          </Text>
                        </View>
                      </View>
                      {isSelected && (
                        <Ionicons name="checkmark-circle" size={24} color="#10b981" />
                      )}
                    </TouchableOpacity>
                  );
                })}

                {familyMembers.length === 0 && (
                  <View style={styles.emptyState}>
                    <Ionicons name="people-outline" size={48} color="#ccc" />
                    <Text style={styles.emptyStateText}>
                      No family members added yet
                    </Text>
                    <Text style={styles.emptyStateSubtext}>
                      Add family members to make donations on their behalf
                    </Text>
                  </View>
                )}
              </ScrollView>
            )}
          </View>
        </View>
      </Modal>
    </View>
  );
}

const styles = StyleSheet.create({
  container: {
    marginBottom: 20,
  },
  label: {
    fontSize: 13,
    fontWeight: '600',
    color: '#888',
    marginBottom: 12,
    textTransform: 'uppercase',
  },
  selector: {
    backgroundColor: '#f5f5f5',
    borderRadius: 12,
    padding: 16,
    borderWidth: 1,
    borderColor: '#e0e0e0',
  },
  selectorDisabled: {
    opacity: 0.5,
  },
  selectorContent: {
    flexDirection: 'row',
    justifyContent: 'space-between',
    alignItems: 'center',
  },
  beneficiaryInfo: {
    flexDirection: 'row',
    alignItems: 'center',
    flex: 1,
  },
  icon: {
    marginRight: 12,
  },
  beneficiaryName: {
    fontSize: 16,
    fontWeight: '600',
    color: '#333',
  },
  beneficiaryRelationship: {
    fontSize: 13,
    color: '#666',
    marginTop: 2,
  },
  modalOverlay: {
    flex: 1,
    backgroundColor: 'rgba(0, 0, 0, 0.5)',
    justifyContent: 'flex-end',
  },
  modalContent: {
    backgroundColor: '#fff',
    borderTopLeftRadius: 24,
    borderTopRightRadius: 24,
    maxHeight: '80%',
    paddingBottom: 20,
  },
  modalHeader: {
    flexDirection: 'row',
    justifyContent: 'space-between',
    alignItems: 'center',
    padding: 20,
    borderBottomWidth: 1,
    borderBottomColor: '#f0f0f0',
  },
  modalTitle: {
    fontSize: 20,
    fontWeight: '700',
    color: '#333',
  },
  closeButton: {
    padding: 4,
  },
  loadingContainer: {
    padding: 40,
    alignItems: 'center',
  },
  loadingText: {
    marginTop: 12,
    fontSize: 14,
    color: '#666',
  },
  beneficiaryList: {
    padding: 16,
  },
  sectionHeader: {
    paddingVertical: 12,
    paddingHorizontal: 4,
  },
  sectionHeaderText: {
    fontSize: 13,
    fontWeight: '600',
    color: '#888',
    textTransform: 'uppercase',
  },
  beneficiaryItem: {
    flexDirection: 'row',
    justifyContent: 'space-between',
    alignItems: 'center',
    padding: 16,
    backgroundColor: '#f9f9f9',
    borderRadius: 12,
    marginBottom: 8,
    borderWidth: 2,
    borderColor: 'transparent',
  },
  beneficiaryItemSelected: {
    backgroundColor: '#fff8e1',
    borderColor: '#fa820b',
  },
  beneficiaryItemContent: {
    flexDirection: 'row',
    alignItems: 'center',
    flex: 1,
  },
  iconContainer: {
    width: 48,
    height: 48,
    borderRadius: 24,
    backgroundColor: '#fff',
    justifyContent: 'center',
    alignItems: 'center',
    marginRight: 12,
  },
  beneficiaryDetails: {
    flex: 1,
  },
  beneficiaryItemName: {
    fontSize: 16,
    fontWeight: '600',
    color: '#333',
  },
  beneficiaryItemSubtext: {
    fontSize: 13,
    color: '#666',
    marginTop: 2,
  },
  emptyState: {
    padding: 40,
    alignItems: 'center',
  },
  emptyStateText: {
    fontSize: 16,
    fontWeight: '600',
    color: '#666',
    marginTop: 16,
    textAlign: 'center',
  },
  emptyStateSubtext: {
    fontSize: 13,
    color: '#999',
    marginTop: 8,
    textAlign: 'center',
  },
});
