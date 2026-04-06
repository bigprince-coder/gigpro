import React, { useState } from 'react';
import {
  View,
  Text,
  StyleSheet,
  TextInput,
  TouchableOpacity,
  FlatList,
  Modal,
  Alert,
  ActivityIndicator,
} from 'react-native';
import { Ionicons } from '@expo/vector-icons';
import { useAuth } from '../../contexts/AuthContext';
import axios from 'axios';
import { SafeAreaView } from 'react-native-safe-area-context';

const EXPO_PUBLIC_BACKEND_URL = process.env.EXPO_PUBLIC_BACKEND_URL;

interface Flight {
  id: string;
  airline: string;
  flight_number: string;
  origin: string;
  destination: string;
  departure_time: string;
  arrival_time: string;
  duration: string;
  price: number;
  stops: number;
}

export default function FlightsScreen() {
  const { token } = useAuth();
  const [origin, setOrigin] = useState('');
  const [destination, setDestination] = useState('');
  const [passengers, setPassengers] = useState('1');
  const [flights, setFlights] = useState<Flight[]>([]);
  const [searching, setSearching] = useState(false);
  const [bookingModal, setBookingModal] = useState(false);
  const [selectedFlight, setSelectedFlight] = useState<Flight | null>(null);
  const [booking, setBooking] = useState(false);

  const handleSearch = async () => {
    if (!origin || !destination) {
      Alert.alert('Error', 'Please enter origin and destination');
      return;
    }

    setSearching(true);
    try {
      const response = await axios.post(
        `${EXPO_PUBLIC_BACKEND_URL}/api/flights/search`,
        {
          origin,
          destination,
          departure_date: '2025-08-01',
          passengers: parseInt(passengers),
        },
        {
          headers: { Authorization: `Bearer ${token}` },
        }
      );

      setFlights(response.data.flights);
    } catch (error) {
      Alert.alert('Error', 'Failed to search flights');
    } finally {
      setSearching(false);
    }
  };

  const handleBook = async () => {
    if (!selectedFlight) return;

    setBooking(true);
    try {
      await axios.post(
        `${EXPO_PUBLIC_BACKEND_URL}/api/flights/book`,
        {
          flight_id: selectedFlight.id,
          passengers: parseInt(passengers),
        },
        {
          headers: { Authorization: `Bearer ${token}` },
        }
      );

      Alert.alert('Success', 'Flight booked successfully! +20 reward points');
      setBookingModal(false);
      setSelectedFlight(null);
    } catch (error: any) {
      Alert.alert('Booking Failed', error.response?.data?.detail || 'An error occurred');
    } finally {
      setBooking(false);
    }
  };

  const openBookingModal = (flight: Flight) => {
    setSelectedFlight(flight);
    setBookingModal(true);
  };

  const renderFlight = ({ item }: { item: Flight }) => (
    <View style={styles.flightCard}>
      <View style={styles.flightHeader}>
        <Text style={styles.airline}>{item.airline}</Text>
        <Text style={styles.flightNumber}>{item.flight_number}</Text>
      </View>

      <View style={styles.flightRoute}>
        <View style={styles.routePoint}>
          <Text style={styles.routeTime}>{item.departure_time}</Text>
          <Text style={styles.routeCode}>{item.origin}</Text>
        </View>

        <View style={styles.routeMiddle}>
          <View style={styles.routeLine} />
          <Ionicons name="airplane" size={24} color="#6366f1" />
          <View style={styles.routeLine} />
        </View>

        <View style={styles.routePoint}>
          <Text style={styles.routeTime}>{item.arrival_time}</Text>
          <Text style={styles.routeCode}>{item.destination}</Text>
        </View>
      </View>

      <View style={styles.flightDetails}>
        <View style={styles.detailItem}>
          <Ionicons name="time" size={16} color="#94a3b8" />
          <Text style={styles.detailText}>{item.duration}</Text>
        </View>
        <View style={styles.detailItem}>
          <Ionicons name="location" size={16} color="#94a3b8" />
          <Text style={styles.detailText}>
            {item.stops === 0 ? 'Non-stop' : `${item.stops} stop${item.stops > 1 ? 's' : ''}`}
          </Text>
        </View>
      </View>

      <View style={styles.flightFooter}>
        <Text style={styles.price}>${item.price.toFixed(2)}</Text>
        <TouchableOpacity style={styles.bookButton} onPress={() => openBookingModal(item)}>
          <Text style={styles.bookButtonText}>Book Flight</Text>
        </TouchableOpacity>
      </View>
    </View>
  );

  return (
    <SafeAreaView style={styles.container} edges={['top']}>
      <View style={styles.header}>
        <Text style={styles.headerTitle}>Flight Booking</Text>
      </View>

      <View style={styles.searchForm}>
        <View style={styles.inputGroup}>
          <Text style={styles.label}>From</Text>
          <TextInput
            style={styles.input}
            placeholder="Origin (e.g., NYC)"
            placeholderTextColor="#64748b"
            value={origin}
            onChangeText={setOrigin}
          />
        </View>

        <View style={styles.inputGroup}>
          <Text style={styles.label}>To</Text>
          <TextInput
            style={styles.input}
            placeholder="Destination (e.g., LAX)"
            placeholderTextColor="#64748b"
            value={destination}
            onChangeText={setDestination}
          />
        </View>

        <View style={styles.inputGroup}>
          <Text style={styles.label}>Passengers</Text>
          <TextInput
            style={styles.input}
            placeholder="1"
            placeholderTextColor="#64748b"
            value={passengers}
            onChangeText={setPassengers}
            keyboardType="number-pad"
          />
        </View>

        <TouchableOpacity
          style={[styles.searchButton, searching && styles.buttonDisabled]}
          onPress={handleSearch}
          disabled={searching}
        >
          <Ionicons name="search" size={20} color="#fff" />
          <Text style={styles.searchButtonText}>{searching ? 'Searching...' : 'Search Flights'}</Text>
        </TouchableOpacity>
      </View>

      {searching ? (
        <View style={styles.loadingContainer}>
          <ActivityIndicator size="large" color="#6366f1" />
          <Text style={styles.loadingText}>Searching flights...</Text>
        </View>
      ) : (
        <FlatList
          data={flights}
          renderItem={renderFlight}
          keyExtractor={(item) => item.id}
          contentContainerStyle={styles.listContent}
          ListEmptyComponent={
            <View style={styles.emptyContainer}>
              <Ionicons name="airplane-outline" size={64} color="#64748b" />
              <Text style={styles.emptyText}>No flights found</Text>
              <Text style={styles.emptySubtext}>Try searching for a route</Text>
            </View>
          }
        />
      )}

      <Modal visible={bookingModal} animationType="slide" transparent>
        <View style={styles.modalOverlay}>
          <View style={styles.modalContent}>
            <View style={styles.modalHeader}>
              <Text style={styles.modalTitle}>Confirm Booking</Text>
              <TouchableOpacity onPress={() => setBookingModal(false)}>
                <Ionicons name="close" size={28} color="#fff" />
              </TouchableOpacity>
            </View>

            {selectedFlight && (
              <>
                <View style={styles.bookingSummary}>
                  <Text style={styles.summaryText}>
                    {selectedFlight.airline} {selectedFlight.flight_number}
                  </Text>
                  <Text style={styles.summaryRoute}>
                    {selectedFlight.origin} → {selectedFlight.destination}
                  </Text>
                  <Text style={styles.summaryDetail}>
                    Departure: {selectedFlight.departure_time}
                  </Text>
                  <Text style={styles.summaryDetail}>Passengers: {passengers}</Text>
                  <Text style={styles.summaryTotal}>
                    Total: ${(selectedFlight.price * parseInt(passengers)).toFixed(2)}
                  </Text>
                </View>

                <TouchableOpacity
                  style={[styles.confirmButton, booking && styles.buttonDisabled]}
                  onPress={handleBook}
                  disabled={booking}
                >
                  <Text style={styles.confirmButtonText}>
                    {booking ? 'Processing...' : 'Confirm & Pay'}
                  </Text>
                </TouchableOpacity>
              </>
            )}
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
  header: {
    paddingHorizontal: 24,
    paddingVertical: 16,
  },
  headerTitle: {
    fontSize: 28,
    fontWeight: 'bold',
    color: '#fff',
  },
  searchForm: {
    backgroundColor: '#1e293b',
    marginHorizontal: 24,
    padding: 16,
    borderRadius: 16,
    marginBottom: 16,
  },
  inputGroup: {
    marginBottom: 16,
  },
  label: {
    fontSize: 14,
    fontWeight: '600',
    color: '#fff',
    marginBottom: 8,
  },
  input: {
    backgroundColor: '#0f172a',
    borderWidth: 1,
    borderColor: '#334155',
    borderRadius: 8,
    padding: 12,
    fontSize: 16,
    color: '#fff',
  },
  searchButton: {
    backgroundColor: '#6366f1',
    flexDirection: 'row',
    justifyContent: 'center',
    alignItems: 'center',
    paddingVertical: 12,
    borderRadius: 8,
    gap: 8,
  },
  searchButtonText: {
    color: '#fff',
    fontSize: 16,
    fontWeight: '600',
  },
  buttonDisabled: {
    opacity: 0.6,
  },
  loadingContainer: {
    flex: 1,
    justifyContent: 'center',
    alignItems: 'center',
  },
  loadingText: {
    marginTop: 16,
    color: '#94a3b8',
    fontSize: 16,
  },
  listContent: {
    paddingHorizontal: 24,
    paddingBottom: 24,
  },
  flightCard: {
    backgroundColor: '#1e293b',
    borderRadius: 16,
    padding: 16,
    marginBottom: 16,
  },
  flightHeader: {
    flexDirection: 'row',
    justifyContent: 'space-between',
    marginBottom: 16,
  },
  airline: {
    fontSize: 18,
    fontWeight: 'bold',
    color: '#fff',
  },
  flightNumber: {
    fontSize: 14,
    color: '#94a3b8',
  },
  flightRoute: {
    flexDirection: 'row',
    justifyContent: 'space-between',
    alignItems: 'center',
    marginBottom: 16,
  },
  routePoint: {
    flex: 1,
  },
  routeTime: {
    fontSize: 20,
    fontWeight: 'bold',
    color: '#fff',
  },
  routeCode: {
    fontSize: 14,
    color: '#94a3b8',
  },
  routeMiddle: {
    flexDirection: 'row',
    alignItems: 'center',
    paddingHorizontal: 16,
  },
  routeLine: {
    width: 24,
    height: 2,
    backgroundColor: '#334155',
  },
  flightDetails: {
    flexDirection: 'row',
    gap: 16,
    marginBottom: 16,
  },
  detailItem: {
    flexDirection: 'row',
    alignItems: 'center',
    gap: 4,
  },
  detailText: {
    color: '#94a3b8',
    fontSize: 14,
  },
  flightFooter: {
    flexDirection: 'row',
    justifyContent: 'space-between',
    alignItems: 'center',
    paddingTop: 16,
    borderTopWidth: 1,
    borderTopColor: '#334155',
  },
  price: {
    fontSize: 24,
    fontWeight: 'bold',
    color: '#10b981',
  },
  bookButton: {
    backgroundColor: '#6366f1',
    paddingHorizontal: 24,
    paddingVertical: 12,
    borderRadius: 8,
  },
  bookButtonText: {
    color: '#fff',
    fontSize: 16,
    fontWeight: '600',
  },
  emptyContainer: {
    alignItems: 'center',
    justifyContent: 'center',
    paddingVertical: 64,
  },
  emptyText: {
    fontSize: 20,
    fontWeight: 'bold',
    color: '#fff',
    marginTop: 16,
  },
  emptySubtext: {
    fontSize: 14,
    color: '#64748b',
    marginTop: 8,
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
  bookingSummary: {
    backgroundColor: '#0f172a',
    padding: 16,
    borderRadius: 12,
    marginBottom: 24,
  },
  summaryText: {
    fontSize: 18,
    fontWeight: 'bold',
    color: '#fff',
    marginBottom: 8,
  },
  summaryRoute: {
    fontSize: 16,
    color: '#cbd5e1',
    marginBottom: 12,
  },
  summaryDetail: {
    fontSize: 14,
    color: '#94a3b8',
    marginBottom: 4,
  },
  summaryTotal: {
    fontSize: 20,
    fontWeight: 'bold',
    color: '#10b981',
    marginTop: 8,
  },
  confirmButton: {
    backgroundColor: '#6366f1',
    paddingVertical: 16,
    borderRadius: 12,
    alignItems: 'center',
  },
  confirmButtonText: {
    color: '#fff',
    fontSize: 18,
    fontWeight: 'bold',
  },
});