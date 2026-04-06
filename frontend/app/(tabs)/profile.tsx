import React, { useState } from 'react';
import {
  View,
  Text,
  StyleSheet,
  TouchableOpacity,
  ScrollView,
  TextInput,
  Alert,
  Share,
} from 'react-native';
import { Ionicons } from '@expo/vector-icons';
import { useAuth } from '../../contexts/AuthContext';
import { useRouter } from 'expo-router';
import { SafeAreaView } from 'react-native-safe-area-context';
import axios from 'axios';

const EXPO_PUBLIC_BACKEND_URL = process.env.EXPO_PUBLIC_BACKEND_URL;

export default function ProfileScreen() {
  const { user, logout, token } = useAuth();
  const router = useRouter();
  const [referralCode, setReferralCode] = useState('');
  const [applying, setApplying] = useState(false);
  const [upgrading, setUpgrading] = useState(false);

  const handleLogout = async () => {
    Alert.alert(
      'Logout',
      'Are you sure you want to logout?',
      [
        { text: 'Cancel', style: 'cancel' },
        {
          text: 'Logout',
          style: 'destructive',
          onPress: async () => {
            await logout();
            router.replace('/(auth)/login');
          },
        },
      ]
    );
  };

  const handleApplyReferral = async () => {
    if (!referralCode) {
      Alert.alert('Error', 'Please enter a referral code');
      return;
    }

    setApplying(true);
    try {
      await axios.post(
        `${EXPO_PUBLIC_BACKEND_URL}/api/referrals/apply`,
        { referral_code: referralCode },
        {
          headers: { Authorization: `Bearer ${token}` },
        }
      );

      Alert.alert('Success', 'Referral code applied! Your referrer received a bonus.');
      setReferralCode('');
    } catch (error: any) {
      Alert.alert('Error', error.response?.data?.detail || 'Failed to apply referral code');
    } finally {
      setApplying(false);
    }
  };

  const handleShareReferral = async () => {
    try {
      await Share.share({
        message: `Join me on GigPro! Use my referral code: ${user?.referral_code} to get started and we both earn bonuses!`,
      });
    } catch (error) {
      console.error('Error sharing:', error);
    }
  };

  const handleUpgradeToPro = async () => {
    Alert.alert(
      'Upgrade to Pro',
      'Upgrade to Pro for $9.99/month and unlock premium features!\n\n• Access to all gig jobs\n• Priority support\n• Advanced analytics\n• Exclusive crypto insights',
      [
        { text: 'Cancel', style: 'cancel' },
        {
          text: 'Upgrade',
          onPress: async () => {
            setUpgrading(true);
            try {
              await axios.post(
                `${EXPO_PUBLIC_BACKEND_URL}/api/subscription/upgrade-to-pro`,
                {},
                {
                  headers: { Authorization: `Bearer ${token}` },
                }
              );

              Alert.alert('Success', 'You are now a Pro member!');
            } catch (error: any) {
              Alert.alert('Upgrade Failed', error.response?.data?.detail || 'An error occurred');
            } finally {
              setUpgrading(false);
            }
          },
        },
      ]
    );
  };

  return (
    <SafeAreaView style={styles.container} edges={['top']}>
      <ScrollView contentContainerStyle={styles.scrollContent}>
        <View style={styles.header}>
          <Text style={styles.headerTitle}>Profile</Text>
        </View>

        <View style={styles.profileCard}>
          <View style={styles.avatarContainer}>
            <Ionicons name="person-circle" size={80} color="#6366f1" />
          </View>
          <Text style={styles.userName}>{user?.full_name}</Text>
          <Text style={styles.userEmail}>{user?.email}</Text>

          {user?.tier === 'pro' ? (
            <View style={styles.proBadge}>
              <Ionicons name="star" size={16} color="#fbbf24" />
              <Text style={styles.proText}>PRO MEMBER</Text>
            </View>
          ) : (
            <TouchableOpacity
              style={styles.upgradeButton}
              onPress={handleUpgradeToPro}
              disabled={upgrading}
            >
              <Ionicons name="rocket" size={20} color="#fff" />
              <Text style={styles.upgradeButtonText}>
                {upgrading ? 'Processing...' : 'Upgrade to Pro'}
              </Text>
            </TouchableOpacity>
          )}
        </View>

        <View style={styles.section}>
          <Text style={styles.sectionTitle}>Your Referral Code</Text>
          <View style={styles.referralCard}>
            <View style={styles.referralCodeContainer}>
              <Text style={styles.referralCode}>{user?.referral_code}</Text>
            </View>
            <TouchableOpacity style={styles.shareButton} onPress={handleShareReferral}>
              <Ionicons name="share-social" size={20} color="#fff" />
              <Text style={styles.shareButtonText}>Share</Text>
            </TouchableOpacity>
          </View>
          <Text style={styles.referralInfo}>
            Invite friends and earn $10 bonus when they sign up!
          </Text>
        </View>

        <View style={styles.section}>
          <Text style={styles.sectionTitle}>Apply Referral Code</Text>
          <View style={styles.applyReferralContainer}>
            <TextInput
              style={styles.referralInput}
              placeholder="Enter code"
              placeholderTextColor="#64748b"
              value={referralCode}
              onChangeText={setReferralCode}
              autoCapitalize="characters"
            />
            <TouchableOpacity
              style={[styles.applyButton, applying && styles.buttonDisabled]}
              onPress={handleApplyReferral}
              disabled={applying}
            >
              <Text style={styles.applyButtonText}>{applying ? 'Applying...' : 'Apply'}</Text>
            </TouchableOpacity>
          </View>
        </View>

        <View style={styles.section}>
          <Text style={styles.sectionTitle}>App Information</Text>
          <View style={styles.infoCard}>
            <View style={styles.infoRow}>
              <Text style={styles.infoLabel}>Version</Text>
              <Text style={styles.infoValue}>1.0.0</Text>
            </View>
            <View style={styles.infoRow}>
              <Text style={styles.infoLabel}>Account Type</Text>
              <Text style={[styles.infoValue, user?.tier === 'pro' && styles.proValue]}>
                {user?.tier?.toUpperCase()}
              </Text>
            </View>
          </View>
        </View>

        <View style={styles.section}>
          <TouchableOpacity style={styles.menuItem}>
            <Ionicons name="help-circle-outline" size={24} color="#6366f1" />
            <Text style={styles.menuText}>Help & Support</Text>
            <Ionicons name="chevron-forward" size={24} color="#64748b" />
          </TouchableOpacity>

          <TouchableOpacity style={styles.menuItem}>
            <Ionicons name="document-text-outline" size={24} color="#6366f1" />
            <Text style={styles.menuText}>Terms & Privacy</Text>
            <Ionicons name="chevron-forward" size={24} color="#64748b" />
          </TouchableOpacity>

          <TouchableOpacity style={[styles.menuItem, styles.logoutItem]} onPress={handleLogout}>
            <Ionicons name="log-out-outline" size={24} color="#ef4444" />
            <Text style={[styles.menuText, styles.logoutText]}>Logout</Text>
            <Ionicons name="chevron-forward" size={24} color="#ef4444" />
          </TouchableOpacity>
        </View>
      </ScrollView>
    </SafeAreaView>
  );
}

const styles = StyleSheet.create({
  container: {
    flex: 1,
    backgroundColor: '#0f172a',
  },
  scrollContent: {
    paddingBottom: 24,
  },
  header: {
    paddingHorizontal: 24,
    paddingVertical: 16,
  },
  headerTitle: {
    fontSize: 28,
    fontWeight: 'bold',
    color: '#fff',
  },
  profileCard: {
    backgroundColor: '#1e293b',
    marginHorizontal: 24,
    padding: 24,
    borderRadius: 16,
    alignItems: 'center',
    marginBottom: 24,
  },
  avatarContainer: {
    marginBottom: 16,
  },
  userName: {
    fontSize: 24,
    fontWeight: 'bold',
    color: '#fff',
    marginBottom: 4,
  },
  userEmail: {
    fontSize: 16,
    color: '#94a3b8',
    marginBottom: 16,
  },
  proBadge: {
    flexDirection: 'row',
    alignItems: 'center',
    backgroundColor: '#334155',
    paddingHorizontal: 16,
    paddingVertical: 8,
    borderRadius: 20,
    gap: 8,
  },
  proText: {
    color: '#fbbf24',
    fontSize: 14,
    fontWeight: 'bold',
  },
  upgradeButton: {
    flexDirection: 'row',
    alignItems: 'center',
    backgroundColor: '#6366f1',
    paddingHorizontal: 24,
    paddingVertical: 12,
    borderRadius: 24,
    gap: 8,
  },
  upgradeButtonText: {
    color: '#fff',
    fontSize: 16,
    fontWeight: 'bold',
  },
  section: {
    paddingHorizontal: 24,
    marginBottom: 24,
  },
  sectionTitle: {
    fontSize: 18,
    fontWeight: 'bold',
    color: '#fff',
    marginBottom: 12,
  },
  referralCard: {
    backgroundColor: '#1e293b',
    padding: 16,
    borderRadius: 12,
    flexDirection: 'row',
    alignItems: 'center',
    gap: 12,
    marginBottom: 8,
  },
  referralCodeContainer: {
    flex: 1,
    backgroundColor: '#0f172a',
    padding: 12,
    borderRadius: 8,
  },
  referralCode: {
    fontSize: 20,
    fontWeight: 'bold',
    color: '#6366f1',
    textAlign: 'center',
    letterSpacing: 2,
  },
  shareButton: {
    backgroundColor: '#6366f1',
    flexDirection: 'row',
    alignItems: 'center',
    paddingHorizontal: 16,
    paddingVertical: 12,
    borderRadius: 8,
    gap: 8,
  },
  shareButtonText: {
    color: '#fff',
    fontSize: 14,
    fontWeight: '600',
  },
  referralInfo: {
    fontSize: 14,
    color: '#94a3b8',
    lineHeight: 20,
  },
  applyReferralContainer: {
    flexDirection: 'row',
    gap: 12,
  },
  referralInput: {
    flex: 1,
    backgroundColor: '#1e293b',
    borderWidth: 1,
    borderColor: '#334155',
    borderRadius: 8,
    padding: 12,
    fontSize: 16,
    color: '#fff',
  },
  applyButton: {
    backgroundColor: '#10b981',
    paddingHorizontal: 24,
    justifyContent: 'center',
    borderRadius: 8,
  },
  buttonDisabled: {
    opacity: 0.6,
  },
  applyButtonText: {
    color: '#fff',
    fontSize: 14,
    fontWeight: '600',
  },
  infoCard: {
    backgroundColor: '#1e293b',
    borderRadius: 12,
    padding: 16,
  },
  infoRow: {
    flexDirection: 'row',
    justifyContent: 'space-between',
    paddingVertical: 12,
    borderBottomWidth: 1,
    borderBottomColor: '#334155',
  },
  infoLabel: {
    fontSize: 16,
    color: '#94a3b8',
  },
  infoValue: {
    fontSize: 16,
    fontWeight: '600',
    color: '#fff',
  },
  proValue: {
    color: '#fbbf24',
  },
  menuItem: {
    backgroundColor: '#1e293b',
    flexDirection: 'row',
    alignItems: 'center',
    padding: 16,
    borderRadius: 12,
    marginBottom: 12,
  },
  menuText: {
    flex: 1,
    fontSize: 16,
    color: '#fff',
    marginLeft: 12,
  },
  logoutItem: {
    borderWidth: 1,
    borderColor: '#ef4444',
  },
  logoutText: {
    color: '#ef4444',
  },
});