import React, { useState, useEffect } from 'react';
import {
  View,
  Text,
  StyleSheet,
  TouchableOpacity,
  FlatList,
  RefreshControl,
  Modal,
  TextInput,
  Alert,
  ActivityIndicator,
} from 'react-native';
import { Ionicons } from '@expo/vector-icons';
import { useAuth } from '../../contexts/AuthContext';
import axios from 'axios';
import { SafeAreaView } from 'react-native-safe-area-context';
import { format } from 'date-fns';

const EXPO_PUBLIC_BACKEND_URL = process.env.EXPO_PUBLIC_BACKEND_URL;

interface WalletData {
  user_id: string;
  fiat_balance: number;
  crypto_holdings: { [key: string]: number };
  reward_points: number;
}

interface Transaction {
  id: string;
  type: string;
  amount: number;
  description: string;
  timestamp: string;
}

export default function WalletScreen() {
  const { token } = useAuth();
  const [wallet, setWallet] = useState<WalletData | null>(null);
  const [transactions, setTransactions] = useState<Transaction[]>([]);
  const [loading, setLoading] = useState(true);
  const [refreshing, setRefreshing] = useState(false);
  const [depositModal, setDepositModal] = useState(false);
  const [depositAmount, setDepositAmount] = useState('');
  const [depositing, setDepositing] = useState(false);
  const [redeemModal, setRedeemModal] = useState(false);
  const [redeemPoints, setRedeemPoints] = useState('');
  const [redeeming, setRedeeming] = useState(false);

  useEffect(() => {
    fetchData();
  }, []);

  const fetchData = async () => {
    try {
      const [walletRes, transactionsRes] = await Promise.all([
        axios.get(`${EXPO_PUBLIC_BACKEND_URL}/api/wallet`, {
          headers: { Authorization: `Bearer ${token}` },
        }),
        axios.get(`${EXPO_PUBLIC_BACKEND_URL}/api/wallet/transactions`, {
          headers: { Authorization: `Bearer ${token}` },
        }),
      ]);

      setWallet(walletRes.data);
      setTransactions(transactionsRes.data.transactions);
    } catch (error) {
      console.error('Error fetching wallet data:', error);
    } finally {
      setLoading(false);
      setRefreshing(false);
    }
  };

  const handleDeposit = async () => {
    if (!depositAmount || parseFloat(depositAmount) <= 0) {
      Alert.alert('Error', 'Please enter a valid amount');
      return;
    }

    setDepositing(true);
    try {
      await axios.post(
        `${EXPO_PUBLIC_BACKEND_URL}/api/wallet/deposit`,
        { amount: parseFloat(depositAmount) },
        {
          headers: { Authorization: `Bearer ${token}` },
        }
      );

      Alert.alert('Success', `Deposited $${depositAmount}`);
      setDepositModal(false);
      setDepositAmount('');
      fetchData();
    } catch (error: any) {
      Alert.alert('Deposit Failed', error.response?.data?.detail || 'An error occurred');
    } finally {
      setDepositing(false);
    }
  };

  const handleRedeem = async () => {
    if (!redeemPoints || parseInt(redeemPoints) <= 0) {
      Alert.alert('Error', 'Please enter a valid number of points');
      return;
    }

    setRedeeming(true);
    try {
      await axios.post(
        `${EXPO_PUBLIC_BACKEND_URL}/api/rewards/redeem`,
        { points: parseInt(redeemPoints) },
        {
          headers: { Authorization: `Bearer ${token}` },
        }
      );

      Alert.alert('Success', `Redeemed ${redeemPoints} points!`);
      setRedeemModal(false);
      setRedeemPoints('');
      fetchData();
    } catch (error: any) {
      Alert.alert('Redemption Failed', error.response?.data?.detail || 'An error occurred');
    } finally {
      setRedeeming(false);
    }
  };

  const renderTransaction = ({ item }: { item: Transaction }) => {
    const isPositive = item.type === 'deposit' || item.type === 'reward';
    const iconName = isPositive ? 'add-circle' : 'remove-circle';
    const iconColor = isPositive ? '#10b981' : '#ef4444';

    return (
      <View style={styles.transactionCard}>
        <View style={styles.transactionLeft}>
          <Ionicons name={iconName} size={24} color={iconColor} />
          <View style={styles.transactionInfo}>
            <Text style={styles.transactionType}>{item.description}</Text>
            <Text style={styles.transactionDate}>
              {format(new Date(item.timestamp), 'MMM dd, yyyy HH:mm')}
            </Text>
          </View>
        </View>
        <Text style={[styles.transactionAmount, isPositive ? styles.positiveAmount : styles.negativeAmount]}>
          {isPositive ? '+' : '-'}${Math.abs(item.amount).toFixed(2)}
        </Text>
      </View>
    );
  };

  if (loading) {
    return (
      <View style={styles.loadingContainer}>
        <ActivityIndicator size="large" color="#6366f1" />
        <Text style={styles.loadingText}>Loading wallet...</Text>
      </View>
    );
  }

  return (
    <SafeAreaView style={styles.container} edges={['top']}>
      <View style={styles.header}>
        <Text style={styles.headerTitle}>Wallet</Text>
      </View>

      <View style={styles.balanceCard}>
        <Text style={styles.balanceLabel}>Total Balance</Text>
        <Text style={styles.balanceAmount}>${wallet?.fiat_balance.toFixed(2) || '0.00'}</Text>

        <View style={styles.rewardsRow}>
          <Ionicons name="star" size={24} color="#fbbf24" />
          <Text style={styles.rewardsText}>{wallet?.reward_points || 0} Reward Points</Text>
        </View>

        <View style={styles.actionButtons}>
          <TouchableOpacity style={styles.actionButton} onPress={() => setDepositModal(true)}>
            <Ionicons name="add" size={24} color="#fff" />
            <Text style={styles.actionButtonText}>Deposit</Text>
          </TouchableOpacity>

          <TouchableOpacity
            style={[styles.actionButton, styles.redeemButton]}
            onPress={() => setRedeemModal(true)}
          >
            <Ionicons name="gift" size={24} color="#fff" />
            <Text style={styles.actionButtonText}>Redeem</Text>
          </TouchableOpacity>
        </View>
      </View>

      <View style={styles.section}>
        <Text style={styles.sectionTitle}>Recent Transactions</Text>
      </View>

      <FlatList
        data={transactions}
        renderItem={renderTransaction}
        keyExtractor={(item) => item.id}
        contentContainerStyle={styles.listContent}
        refreshControl={
          <RefreshControl
            refreshing={refreshing}
            onRefresh={() => {
              setRefreshing(true);
              fetchData();
            }}
            tintColor="#6366f1"
          />
        }
        ListEmptyComponent={
          <View style={styles.emptyContainer}>
            <Ionicons name="receipt-outline" size={64} color="#64748b" />
            <Text style={styles.emptyText}>No transactions yet</Text>
          </View>
        }
      />

      <Modal visible={depositModal} animationType="slide" transparent>
        <View style={styles.modalOverlay}>
          <View style={styles.modalContent}>
            <View style={styles.modalHeader}>
              <Text style={styles.modalTitle}>Deposit Funds</Text>
              <TouchableOpacity onPress={() => setDepositModal(false)}>
                <Ionicons name="close" size={28} color="#fff" />
              </TouchableOpacity>
            </View>

            <Text style={styles.inputLabel}>Amount (USD)</Text>
            <TextInput
              style={styles.input}
              placeholder="0.00"
              placeholderTextColor="#64748b"
              value={depositAmount}
              onChangeText={setDepositAmount}
              keyboardType="decimal-pad"
            />

            <TouchableOpacity
              style={[styles.modalButton, depositing && styles.buttonDisabled]}
              onPress={handleDeposit}
              disabled={depositing}
            >
              <Text style={styles.modalButtonText}>{depositing ? 'Processing...' : 'Deposit'}</Text>
            </TouchableOpacity>
          </View>
        </View>
      </Modal>

      <Modal visible={redeemModal} animationType="slide" transparent>
        <View style={styles.modalOverlay}>
          <View style={styles.modalContent}>
            <View style={styles.modalHeader}>
              <Text style={styles.modalTitle}>Redeem Points</Text>
              <TouchableOpacity onPress={() => setRedeemModal(false)}>
                <Ionicons name="close" size={28} color="#fff" />
              </TouchableOpacity>
            </View>

            <Text style={styles.modalInfo}>You have {wallet?.reward_points || 0} points</Text>
            <Text style={styles.modalSubinfo}>100 points = $1.00</Text>

            <Text style={styles.inputLabel}>Points to Redeem</Text>
            <TextInput
              style={styles.input}
              placeholder="0"
              placeholderTextColor="#64748b"
              value={redeemPoints}
              onChangeText={setRedeemPoints}
              keyboardType="number-pad"
            />

            {redeemPoints && (
              <Text style={styles.conversionText}>
                You'll receive: ${(parseInt(redeemPoints) / 100).toFixed(2)}
              </Text>
            )}

            <TouchableOpacity
              style={[styles.modalButton, redeeming && styles.buttonDisabled]}
              onPress={handleRedeem}
              disabled={redeeming}
            >
              <Text style={styles.modalButtonText}>{redeeming ? 'Processing...' : 'Redeem Points'}</Text>
            </TouchableOpacity>
          </View>
        </View>
      </Modal>
    </SafeAreaView>
  );
}

const styles = StyleSheet.create({
  container: {
    flex: 1,
    backgroundColor: '#0f172a',
  },
  loadingContainer: {
    flex: 1,
    backgroundColor: '#0f172a',
    justifyContent: 'center',
    alignItems: 'center',
  },
  loadingText: {
    marginTop: 16,
    color: '#94a3b8',
    fontSize: 16,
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
  balanceCard: {
    backgroundColor: '#1e293b',
    marginHorizontal: 24,
    padding: 24,
    borderRadius: 16,
    marginBottom: 24,
  },
  balanceLabel: {
    fontSize: 14,
    color: '#94a3b8',
    marginBottom: 8,
  },
  balanceAmount: {
    fontSize: 40,
    fontWeight: 'bold',
    color: '#fff',
    marginBottom: 16,
  },
  rewardsRow: {
    flexDirection: 'row',
    alignItems: 'center',
    gap: 8,
    marginBottom: 24,
  },
  rewardsText: {
    fontSize: 16,
    color: '#fbbf24',
    fontWeight: '600',
  },
  actionButtons: {
    flexDirection: 'row',
    gap: 12,
  },
  actionButton: {
    flex: 1,
    backgroundColor: '#6366f1',
    flexDirection: 'row',
    justifyContent: 'center',
    alignItems: 'center',
    paddingVertical: 12,
    borderRadius: 8,
    gap: 8,
  },
  redeemButton: {
    backgroundColor: '#10b981',
  },
  actionButtonText: {
    color: '#fff',
    fontSize: 16,
    fontWeight: '600',
  },
  section: {
    paddingHorizontal: 24,
    marginBottom: 16,
  },
  sectionTitle: {
    fontSize: 20,
    fontWeight: 'bold',
    color: '#fff',
  },
  listContent: {
    paddingHorizontal: 24,
    paddingBottom: 24,
  },
  transactionCard: {
    backgroundColor: '#1e293b',
    flexDirection: 'row',
    justifyContent: 'space-between',
    alignItems: 'center',
    padding: 16,
    borderRadius: 12,
    marginBottom: 12,
  },
  transactionLeft: {
    flexDirection: 'row',
    alignItems: 'center',
    gap: 12,
    flex: 1,
  },
  transactionInfo: {
    flex: 1,
  },
  transactionType: {
    fontSize: 16,
    fontWeight: '600',
    color: '#fff',
    marginBottom: 4,
  },
  transactionDate: {
    fontSize: 12,
    color: '#94a3b8',
  },
  transactionAmount: {
    fontSize: 18,
    fontWeight: 'bold',
  },
  positiveAmount: {
    color: '#10b981',
  },
  negativeAmount: {
    color: '#ef4444',
  },
  emptyContainer: {
    alignItems: 'center',
    justifyContent: 'center',
    paddingVertical: 64,
  },
  emptyText: {
    fontSize: 18,
    color: '#64748b',
    marginTop: 16,
  },
  modalOverlay: {
    flex: 1,
    backgroundColor: 'rgba(0, 0, 0, 0.8)',
    justifyContent: 'flex-end',
  },
  modalContent: {
    backgroundColor: '#1e293b',
    borderTopLeftRadius: 24,
    borderTopRightRadius: 24,
    padding: 24,
  },
  modalHeader: {
    flexDirection: 'row',
    justifyContent: 'space-between',
    alignItems: 'center',
    marginBottom: 24,
  },
  modalTitle: {
    fontSize: 24,
    fontWeight: 'bold',
    color: '#fff',
  },
  modalInfo: {
    fontSize: 16,
    color: '#cbd5e1',
    marginBottom: 4,
  },
  modalSubinfo: {
    fontSize: 14,
    color: '#94a3b8',
    marginBottom: 24,
  },
  inputLabel: {
    fontSize: 16,
    fontWeight: '600',
    color: '#fff',
    marginBottom: 8,
  },
  input: {
    backgroundColor: '#0f172a',
    borderWidth: 1,
    borderColor: '#334155',
    borderRadius: 12,
    padding: 16,
    fontSize: 18,
    color: '#fff',
    marginBottom: 16,
  },
  conversionText: {
    fontSize: 16,
    color: '#10b981',
    textAlign: 'right',
    marginBottom: 16,
  },
  modalButton: {
    backgroundColor: '#6366f1',
    paddingVertical: 16,
    borderRadius: 12,
    alignItems: 'center',
  },
  buttonDisabled: {
    opacity: 0.6,
  },
  modalButtonText: {
    color: '#fff',
    fontSize: 18,
    fontWeight: 'bold',
  },
});