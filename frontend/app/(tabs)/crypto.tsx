import React, { useState, useEffect } from 'react';
import {
  View,
  Text,
  StyleSheet,
  FlatList,
  TouchableOpacity,
  RefreshControl,
  ActivityIndicator,
  Alert,
  Modal,
  TextInput,
} from 'react-native';
import { Ionicons } from '@expo/vector-icons';
import { useAuth } from '../../contexts/AuthContext';
import axios from 'axios';
import { SafeAreaView } from 'react-native-safe-area-context';

const EXPO_PUBLIC_BACKEND_URL = process.env.EXPO_PUBLIC_BACKEND_URL;

interface CryptoAsset {
  symbol: string;
  name: string;
  current_price: number;
  change_24h: number;
}

export default function CryptoScreen() {
  const { token } = useAuth();
  const [assets, setAssets] = useState<CryptoAsset[]>([]);
  const [portfolio, setPortfolio] = useState<any>({});
  const [loading, setLoading] = useState(true);
  const [refreshing, setRefreshing] = useState(false);
  const [tradeModal, setTradeModal] = useState(false);
  const [selectedAsset, setSelectedAsset] = useState<CryptoAsset | null>(null);
  const [tradeType, setTradeType] = useState<'buy' | 'sell'>('buy');
  const [amount, setAmount] = useState('');
  const [trading, setTrading] = useState(false);

  useEffect(() => {
    fetchData();
  }, []);

  const fetchData = async () => {
    try {
      const [pricesRes, portfolioRes] = await Promise.all([
        axios.get(`${EXPO_PUBLIC_BACKEND_URL}/api/crypto/prices`, {
          headers: { Authorization: `Bearer ${token}` },
        }),
        axios.get(`${EXPO_PUBLIC_BACKEND_URL}/api/crypto/portfolio`, {
          headers: { Authorization: `Bearer ${token}` },
        }),
      ]);

      setAssets(pricesRes.data.assets);
      setPortfolio(portfolioRes.data);
    } catch (error) {
      console.error('Error fetching crypto data:', error);
    } finally {
      setLoading(false);
      setRefreshing(false);
    }
  };

  const handleTrade = async () => {
    if (!selectedAsset || !amount || parseFloat(amount) <= 0) {
      Alert.alert('Error', 'Please enter a valid amount');
      return;
    }

    setTrading(true);
    try {
      await axios.post(
        `${EXPO_PUBLIC_BACKEND_URL}/api/crypto/trade`,
        {
          asset: selectedAsset.symbol,
          type: tradeType,
          amount: parseFloat(amount),
        },
        {
          headers: { Authorization: `Bearer ${token}` },
        }
      );

      Alert.alert('Success', `${tradeType === 'buy' ? 'Bought' : 'Sold'} ${amount} ${selectedAsset.symbol}`);
      setTradeModal(false);
      setAmount('');
      fetchData();
    } catch (error: any) {
      Alert.alert('Trade Failed', error.response?.data?.detail || 'An error occurred');
    } finally {
      setTrading(false);
    }
  };

  const openTradeModal = (asset: CryptoAsset, type: 'buy' | 'sell') => {
    setSelectedAsset(asset);
    setTradeType(type);
    setTradeModal(true);
  };

  const renderAsset = ({ item }: { item: CryptoAsset }) => {
    const holding = portfolio.holdings?.[item.symbol] || 0;
    const holdingValue = holding * item.current_price;

    return (
      <View style={styles.assetCard}>
        <View style={styles.assetHeader}>
          <View style={styles.assetInfo}>
            <Text style={styles.assetSymbol}>{item.symbol}</Text>
            <Text style={styles.assetName}>{item.name}</Text>
          </View>
          <View style={styles.assetPriceContainer}>
            <Text style={styles.assetPrice}>${item.current_price.toLocaleString()}</Text>
            <View style={[styles.changeBadge, item.change_24h >= 0 ? styles.changePositive : styles.changeNegative]}>
              <Ionicons
                name={item.change_24h >= 0 ? 'trending-up' : 'trending-down'}
                size={14}
                color={item.change_24h >= 0 ? '#10b981' : '#ef4444'}
              />
              <Text style={[styles.changeText, item.change_24h >= 0 ? styles.changePositiveText : styles.changeNegativeText]}>
                {Math.abs(item.change_24h).toFixed(2)}%
              </Text>
            </View>
          </View>
        </View>

        {holding > 0 && (
          <View style={styles.holdingInfo}>
            <Text style={styles.holdingText}>
              You own: {holding.toFixed(6)} {item.symbol}
            </Text>
            <Text style={styles.holdingValue}>${holdingValue.toFixed(2)}</Text>
          </View>
        )}

        <View style={styles.actionButtons}>
          <TouchableOpacity
            style={[styles.actionButton, styles.buyButton]}
            onPress={() => openTradeModal(item, 'buy')}
          >
            <Ionicons name="add-circle" size={20} color="#fff" />
            <Text style={styles.actionButtonText}>Buy</Text>
          </TouchableOpacity>

          <TouchableOpacity
            style={[styles.actionButton, styles.sellButton]}
            onPress={() => openTradeModal(item, 'sell')}
          >
            <Ionicons name="remove-circle" size={20} color="#fff" />
            <Text style={styles.actionButtonText}>Sell</Text>
          </TouchableOpacity>
        </View>
      </View>
    );
  };

  if (loading) {
    return (
      <View style={styles.loadingContainer}>
        <ActivityIndicator size="large" color="#6366f1" />
        <Text style={styles.loadingText}>Loading crypto markets...</Text>
      </View>
    );
  }

  return (
    <SafeAreaView style={styles.container} edges={['top']}>
      <View style={styles.header}>
        <Text style={styles.headerTitle}>Crypto Trading</Text>
      </View>

      <View style={styles.portfolioSummary}>
        <Text style={styles.portfolioLabel}>Total Portfolio Value</Text>
        <Text style={styles.portfolioValue}>${portfolio.total_value?.toFixed(2) || '0.00'}</Text>
      </View>

      <FlatList
        data={assets}
        renderItem={renderAsset}
        keyExtractor={(item) => item.symbol}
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
      />

      <Modal visible={tradeModal} animationType="slide" transparent>
        <View style={styles.modalOverlay}>
          <View style={styles.modalContent}>
            <View style={styles.modalHeader}>
              <Text style={styles.modalTitle}>
                {tradeType === 'buy' ? 'Buy' : 'Sell'} {selectedAsset?.symbol}
              </Text>
              <TouchableOpacity onPress={() => setTradeModal(false)}>
                <Ionicons name="close" size={28} color="#fff" />
              </TouchableOpacity>
            </View>

            <Text style={styles.modalPrice}>
              Current Price: ${selectedAsset?.current_price.toLocaleString()}
            </Text>

            <Text style={styles.inputLabel}>Amount ({selectedAsset?.symbol})</Text>
            <TextInput
              style={styles.input}
              placeholder="0.00"
              placeholderTextColor="#64748b"
              value={amount}
              onChangeText={setAmount}
              keyboardType="decimal-pad"
            />

            {amount && selectedAsset && (
              <Text style={styles.totalText}>
                Total: ${(parseFloat(amount) * selectedAsset.current_price).toFixed(2)}
              </Text>
            )}

            <TouchableOpacity
              style={[styles.tradeButton, trading && styles.buttonDisabled]}
              onPress={handleTrade}
              disabled={trading}
            >
              <Text style={styles.tradeButtonText}>
                {trading ? 'Processing...' : `${tradeType === 'buy' ? 'Buy' : 'Sell'} ${selectedAsset?.symbol}`}
              </Text>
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
  portfolioSummary: {
    backgroundColor: '#1e293b',
    marginHorizontal: 24,
    padding: 24,
    borderRadius: 16,
    marginBottom: 16,
    alignItems: 'center',
  },
  portfolioLabel: {
    fontSize: 14,
    color: '#94a3b8',
    marginBottom: 8,
  },
  portfolioValue: {
    fontSize: 36,
    fontWeight: 'bold',
    color: '#10b981',
  },
  listContent: {
    paddingHorizontal: 24,
    paddingBottom: 24,
  },
  assetCard: {
    backgroundColor: '#1e293b',
    borderRadius: 16,
    padding: 16,
    marginBottom: 16,
  },
  assetHeader: {
    flexDirection: 'row',
    justifyContent: 'space-between',
    marginBottom: 12,
  },
  assetInfo: {
    flex: 1,
  },
  assetSymbol: {
    fontSize: 20,
    fontWeight: 'bold',
    color: '#fff',
  },
  assetName: {
    fontSize: 14,
    color: '#94a3b8',
    marginTop: 2,
  },
  assetPriceContainer: {
    alignItems: 'flex-end',
  },
  assetPrice: {
    fontSize: 18,
    fontWeight: 'bold',
    color: '#fff',
    marginBottom: 4,
  },
  changeBadge: {
    flexDirection: 'row',
    alignItems: 'center',
    paddingHorizontal: 8,
    paddingVertical: 4,
    borderRadius: 6,
    gap: 4,
  },
  changePositive: {
    backgroundColor: 'rgba(16, 185, 129, 0.1)',
  },
  changeNegative: {
    backgroundColor: 'rgba(239, 68, 68, 0.1)',
  },
  changeText: {
    fontSize: 12,
    fontWeight: '600',
  },
  changePositiveText: {
    color: '#10b981',
  },
  changeNegativeText: {
    color: '#ef4444',
  },
  holdingInfo: {
    flexDirection: 'row',
    justifyContent: 'space-between',
    marginBottom: 12,
    paddingTop: 12,
    borderTopWidth: 1,
    borderTopColor: '#334155',
  },
  holdingText: {
    fontSize: 14,
    color: '#cbd5e1',
  },
  holdingValue: {
    fontSize: 14,
    fontWeight: '600',
    color: '#10b981',
  },
  actionButtons: {
    flexDirection: 'row',
    gap: 12,
  },
  actionButton: {
    flex: 1,
    flexDirection: 'row',
    justifyContent: 'center',
    alignItems: 'center',
    paddingVertical: 12,
    borderRadius: 8,
    gap: 8,
  },
  buyButton: {
    backgroundColor: '#10b981',
  },
  sellButton: {
    backgroundColor: '#ef4444',
  },
  actionButtonText: {
    color: '#fff',
    fontSize: 16,
    fontWeight: '600',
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
    marginBottom: 16,
  },
  modalTitle: {
    fontSize: 24,
    fontWeight: 'bold',
    color: '#fff',
  },
  modalPrice: {
    fontSize: 16,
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
  totalText: {
    fontSize: 16,
    color: '#cbd5e1',
    textAlign: 'right',
    marginBottom: 24,
  },
  tradeButton: {
    backgroundColor: '#6366f1',
    paddingVertical: 16,
    borderRadius: 12,
    alignItems: 'center',
  },
  buttonDisabled: {
    opacity: 0.6,
  },
  tradeButtonText: {
    color: '#fff',
    fontSize: 18,
    fontWeight: 'bold',
  },
});
