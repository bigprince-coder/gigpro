#!/usr/bin/env python3
"""
Comprehensive Backend API Testing for GigPro
Tests all backend modules according to the review request sequence
"""

import requests
import json
import time
from typing import Dict, Any, Optional

# Configuration
BASE_URL = "https://jobpay-pro.preview.emergentagent.com/api"
TEST_USERS = {
    "user1": {"email": "test@gigpro.com", "password": "password123", "full_name": "Test User One"},
    "user2": {"email": "pro@gigpro.com", "password": "password123", "full_name": "Pro User Two"}
}

class GigProAPITester:
    def __init__(self):
        self.base_url = BASE_URL
        self.tokens = {}
        self.user_data = {}
        self.test_results = []
        
    def log_result(self, test_name: str, success: bool, details: str = "", response_data: Any = None):
        """Log test results"""
        result = {
            "test": test_name,
            "success": success,
            "details": details,
            "response_data": response_data,
            "timestamp": time.strftime("%Y-%m-%d %H:%M:%S")
        }
        self.test_results.append(result)
        status = "✅ PASS" if success else "❌ FAIL"
        print(f"{status} {test_name}: {details}")
        
    def make_request(self, method: str, endpoint: str, data: Dict = None, token: str = None) -> tuple:
        """Make HTTP request with error handling"""
        url = f"{self.base_url}{endpoint}"
        headers = {"Content-Type": "application/json"}
        
        if token:
            headers["Authorization"] = f"Bearer {token}"
            
        try:
            if method.upper() == "GET":
                response = requests.get(url, headers=headers, timeout=30)
            elif method.upper() == "POST":
                response = requests.post(url, headers=headers, json=data, timeout=30)
            elif method.upper() == "PUT":
                response = requests.put(url, headers=headers, json=data, timeout=30)
            else:
                return False, f"Unsupported method: {method}", None
                
            return True, response.status_code, response.json() if response.content else {}
        except requests.exceptions.RequestException as e:
            return False, f"Request failed: {str(e)}", None
        except json.JSONDecodeError:
            return False, f"Invalid JSON response", None
            
    def test_auth_signup(self, user_key: str):
        """Test user signup"""
        user_info = TEST_USERS[user_key]
        success, status_code, response = self.make_request("POST", "/auth/signup", user_info)
        
        if success and status_code in [200, 201]:
            if "access_token" in response and "user" in response:
                self.tokens[user_key] = response["access_token"]
                self.user_data[user_key] = response["user"]
                self.log_result(f"Auth Signup ({user_key})", True, 
                              f"User created successfully with ID: {response['user']['id']}")
                return True
            else:
                self.log_result(f"Auth Signup ({user_key})", False, 
                              f"Missing required fields in response", response)
                return False
        else:
            self.log_result(f"Auth Signup ({user_key})", False, 
                          f"Status: {status_code}, Response: {response}")
            return False
            
    def test_auth_login(self, user_key: str):
        """Test user login"""
        user_info = {
            "email": TEST_USERS[user_key]["email"],
            "password": TEST_USERS[user_key]["password"]
        }
        success, status_code, response = self.make_request("POST", "/auth/login", user_info)
        
        if success and status_code == 200:
            if "access_token" in response:
                self.tokens[user_key] = response["access_token"]
                self.user_data[user_key] = response["user"]
                self.log_result(f"Auth Login ({user_key})", True, 
                              f"Login successful for {user_info['email']}")
                return True
            else:
                self.log_result(f"Auth Login ({user_key})", False, 
                              f"Missing access_token in response", response)
                return False
        else:
            self.log_result(f"Auth Login ({user_key})", False, 
                          f"Status: {status_code}, Response: {response}")
            return False
            
    def test_auth_me(self, user_key: str):
        """Test get current user profile"""
        if user_key not in self.tokens:
            self.log_result(f"Auth Me ({user_key})", False, "No token available")
            return False
            
        success, status_code, response = self.make_request("GET", "/auth/me", token=self.tokens[user_key])
        
        if success and status_code == 200:
            required_fields = ["id", "email", "full_name", "tier", "referral_code"]
            if all(field in response for field in required_fields):
                self.user_data[user_key] = response
                self.log_result(f"Auth Me ({user_key})", True, 
                              f"Profile retrieved for {response['email']}, tier: {response['tier']}")
                return True
            else:
                self.log_result(f"Auth Me ({user_key})", False, 
                              f"Missing required fields in profile", response)
                return False
        else:
            self.log_result(f"Auth Me ({user_key})", False, 
                          f"Status: {status_code}, Response: {response}")
            return False
            
    def test_jobs_get_all(self, user_key: str):
        """Test get all jobs"""
        success, status_code, response = self.make_request("GET", "/jobs", token=self.tokens[user_key])
        
        if success and status_code == 200:
            if "jobs" in response and "total" in response:
                job_count = len(response["jobs"])
                if job_count >= 15:  # Expecting 20-30 jobs
                    self.log_result(f"Jobs Get All ({user_key})", True, 
                                  f"Retrieved {job_count} jobs successfully")
                    return True
                else:
                    self.log_result(f"Jobs Get All ({user_key})", False, 
                                  f"Expected 20-30 jobs, got {job_count}")
                    return False
            else:
                self.log_result(f"Jobs Get All ({user_key})", False, 
                              f"Missing jobs or total in response", response)
                return False
        else:
            self.log_result(f"Jobs Get All ({user_key})", False, 
                          f"Status: {status_code}, Response: {response}")
            return False
            
    def test_jobs_search(self, user_key: str):
        """Test job search functionality"""
        success, status_code, response = self.make_request("GET", "/jobs?search=developer", token=self.tokens[user_key])
        
        if success and status_code == 200:
            if "jobs" in response:
                self.log_result(f"Jobs Search ({user_key})", True, 
                              f"Search returned {len(response['jobs'])} jobs")
                return True
            else:
                self.log_result(f"Jobs Search ({user_key})", False, 
                              f"Missing jobs in search response", response)
                return False
        else:
            self.log_result(f"Jobs Search ({user_key})", False, 
                          f"Status: {status_code}, Response: {response}")
            return False
            
    def test_jobs_filter_source(self, user_key: str):
        """Test job filtering by source"""
        success, status_code, response = self.make_request("GET", "/jobs?source=linkedin", token=self.tokens[user_key])
        
        if success and status_code == 200:
            self.log_result(f"Jobs Filter Source ({user_key})", True, 
                          f"Source filter returned {len(response.get('jobs', []))} jobs")
            return True
        else:
            self.log_result(f"Jobs Filter Source ({user_key})", False, 
                          f"Status: {status_code}, Response: {response}")
            return False
            
    def test_jobs_filter_remote(self, user_key: str):
        """Test job filtering by remote"""
        success, status_code, response = self.make_request("GET", "/jobs?remote=true", token=self.tokens[user_key])
        
        if success and status_code == 200:
            self.log_result(f"Jobs Filter Remote ({user_key})", True, 
                          f"Remote filter returned {len(response.get('jobs', []))} jobs")
            return True
        else:
            self.log_result(f"Jobs Filter Remote ({user_key})", False, 
                          f"Status: {status_code}, Response: {response}")
            return False
            
    def test_jobs_apply(self, user_key: str):
        """Test job application"""
        # First get a job to apply to
        success, status_code, response = self.make_request("GET", "/jobs", token=self.tokens[user_key])
        
        if not success or status_code != 200 or not response.get("jobs"):
            self.log_result(f"Jobs Apply ({user_key})", False, "Could not get jobs to apply to")
            return False
            
        job_id = response["jobs"][0]["id"]
        success, status_code, response = self.make_request("POST", f"/jobs/{job_id}/apply", 
                                                         {"notes": "Test application"}, 
                                                         token=self.tokens[user_key])
        
        if success and status_code in [200, 201]:
            if "application_id" in response:
                self.log_result(f"Jobs Apply ({user_key})", True, 
                              f"Applied to job successfully, ID: {response['application_id']}")
                return True
            else:
                self.log_result(f"Jobs Apply ({user_key})", False, 
                              f"Missing application_id in response", response)
                return False
        else:
            self.log_result(f"Jobs Apply ({user_key})", False, 
                          f"Status: {status_code}, Response: {response}")
            return False
            
    def test_jobs_applications(self, user_key: str):
        """Test get user applications"""
        success, status_code, response = self.make_request("GET", "/jobs/applications", token=self.tokens[user_key])
        
        if success and status_code == 200:
            if "applications" in response:
                self.log_result(f"Jobs Applications ({user_key})", True, 
                              f"Retrieved {len(response['applications'])} applications")
                return True
            else:
                self.log_result(f"Jobs Applications ({user_key})", False, 
                              f"Missing applications in response", response)
                return False
        else:
            self.log_result(f"Jobs Applications ({user_key})", False, 
                          f"Status: {status_code}, Response: {response}")
            return False
            
    def test_crypto_prices(self, user_key: str):
        """Test get crypto prices"""
        success, status_code, response = self.make_request("GET", "/crypto/prices", token=self.tokens[user_key])
        
        if success and status_code == 200:
            if "assets" in response and len(response["assets"]) == 6:
                assets = [asset["symbol"] for asset in response["assets"]]
                expected_assets = ["BTC", "ETH", "SOL", "BNB", "ADA", "MATIC"]
                if all(asset in assets for asset in expected_assets):
                    self.log_result(f"Crypto Prices ({user_key})", True, 
                                  f"Retrieved 6 crypto assets: {', '.join(assets)}")
                    return True
                else:
                    self.log_result(f"Crypto Prices ({user_key})", False, 
                                  f"Missing expected assets. Got: {assets}")
                    return False
            else:
                self.log_result(f"Crypto Prices ({user_key})", False, 
                              f"Expected 6 assets, got {len(response.get('assets', []))}")
                return False
        else:
            self.log_result(f"Crypto Prices ({user_key})", False, 
                          f"Status: {status_code}, Response: {response}")
            return False
            
    def test_crypto_portfolio(self, user_key: str):
        """Test get crypto portfolio"""
        success, status_code, response = self.make_request("GET", "/crypto/portfolio", token=self.tokens[user_key])
        
        if success and status_code == 200:
            if "holdings" in response and "total_value" in response:
                self.log_result(f"Crypto Portfolio ({user_key})", True, 
                              f"Portfolio value: ${response['total_value']:.2f}")
                return True
            else:
                self.log_result(f"Crypto Portfolio ({user_key})", False, 
                              f"Missing holdings or total_value", response)
                return False
        else:
            self.log_result(f"Crypto Portfolio ({user_key})", False, 
                          f"Status: {status_code}, Response: {response}")
            return False
            
    def test_wallet_deposit(self, user_key: str, amount: float):
        """Test wallet deposit"""
        success, status_code, response = self.make_request("POST", "/wallet/deposit", 
                                                         {"amount": amount}, 
                                                         token=self.tokens[user_key])
        
        if success and status_code in [200, 201]:
            if "new_balance" in response:
                self.log_result(f"Wallet Deposit ({user_key})", True, 
                              f"Deposited ${amount}, new balance: ${response['new_balance']:.2f}")
                return True
            else:
                self.log_result(f"Wallet Deposit ({user_key})", False, 
                              f"Missing new_balance in response", response)
                return False
        else:
            self.log_result(f"Wallet Deposit ({user_key})", False, 
                          f"Status: {status_code}, Response: {response}")
            return False
            
    def test_crypto_trade_buy(self, user_key: str):
        """Test crypto buy trade"""
        trade_data = {
            "asset": "BTC",
            "type": "buy",
            "amount": 0.1
        }
        success, status_code, response = self.make_request("POST", "/crypto/trade", 
                                                         trade_data, 
                                                         token=self.tokens[user_key])
        
        if success and status_code in [200, 201]:
            if "transaction_id" in response:
                self.log_result(f"Crypto Trade Buy ({user_key})", True, 
                              f"Bought 0.1 BTC, transaction: {response['transaction_id']}")
                return True
            else:
                self.log_result(f"Crypto Trade Buy ({user_key})", False, 
                              f"Missing transaction_id in response", response)
                return False
        else:
            self.log_result(f"Crypto Trade Buy ({user_key})", False, 
                          f"Status: {status_code}, Response: {response}")
            return False
            
    def test_crypto_trade_sell(self, user_key: str):
        """Test crypto sell trade"""
        trade_data = {
            "asset": "BTC",
            "type": "sell",
            "amount": 0.05
        }
        success, status_code, response = self.make_request("POST", "/crypto/trade", 
                                                         trade_data, 
                                                         token=self.tokens[user_key])
        
        if success and status_code in [200, 201]:
            if "transaction_id" in response:
                self.log_result(f"Crypto Trade Sell ({user_key})", True, 
                              f"Sold 0.05 BTC, transaction: {response['transaction_id']}")
                return True
            else:
                self.log_result(f"Crypto Trade Sell ({user_key})", False, 
                              f"Missing transaction_id in response", response)
                return False
        else:
            self.log_result(f"Crypto Trade Sell ({user_key})", False, 
                          f"Status: {status_code}, Response: {response}")
            return False
            
    def test_crypto_transactions(self, user_key: str):
        """Test get crypto transactions"""
        success, status_code, response = self.make_request("GET", "/crypto/transactions", token=self.tokens[user_key])
        
        if success and status_code == 200:
            if "transactions" in response:
                self.log_result(f"Crypto Transactions ({user_key})", True, 
                              f"Retrieved {len(response['transactions'])} transactions")
                return True
            else:
                self.log_result(f"Crypto Transactions ({user_key})", False, 
                              f"Missing transactions in response", response)
                return False
        else:
            self.log_result(f"Crypto Transactions ({user_key})", False, 
                          f"Status: {status_code}, Response: {response}")
            return False
            
    def test_flights_search(self, user_key: str):
        """Test flight search"""
        search_data = {
            "origin": "NYC",
            "destination": "LAX",
            "departure_date": "2024-02-01",
            "passengers": 2
        }
        success, status_code, response = self.make_request("POST", "/flights/search", 
                                                         search_data, 
                                                         token=self.tokens[user_key])
        
        if success and status_code in [200, 201]:
            if "flights" in response and len(response["flights"]) > 0:
                self.log_result(f"Flights Search ({user_key})", True, 
                              f"Found {len(response['flights'])} flights NYC->LAX")
                return True
            else:
                self.log_result(f"Flights Search ({user_key})", False, 
                              f"No flights found in response", response)
                return False
        else:
            self.log_result(f"Flights Search ({user_key})", False, 
                          f"Status: {status_code}, Response: {response}")
            return False
            
    def test_flights_book(self, user_key: str):
        """Test flight booking"""
        booking_data = {
            "flight_id": "test-flight-123",
            "passengers": 2
        }
        success, status_code, response = self.make_request("POST", "/flights/book", 
                                                         booking_data, 
                                                         token=self.tokens[user_key])
        
        if success and status_code in [200, 201]:
            if "booking_id" in response:
                self.log_result(f"Flights Book ({user_key})", True, 
                              f"Booked flight for 2 passengers, booking: {response['booking_id']}")
                return True
            else:
                self.log_result(f"Flights Book ({user_key})", False, 
                              f"Missing booking_id in response", response)
                return False
        else:
            self.log_result(f"Flights Book ({user_key})", False, 
                          f"Status: {status_code}, Response: {response}")
            return False
            
    def test_flights_bookings(self, user_key: str):
        """Test get flight bookings"""
        success, status_code, response = self.make_request("GET", "/flights/bookings", token=self.tokens[user_key])
        
        if success and status_code == 200:
            if "bookings" in response:
                self.log_result(f"Flights Bookings ({user_key})", True, 
                              f"Retrieved {len(response['bookings'])} bookings")
                return True
            else:
                self.log_result(f"Flights Bookings ({user_key})", False, 
                              f"Missing bookings in response", response)
                return False
        else:
            self.log_result(f"Flights Bookings ({user_key})", False, 
                          f"Status: {status_code}, Response: {response}")
            return False
            
    def test_wallet_get(self, user_key: str):
        """Test get wallet details"""
        success, status_code, response = self.make_request("GET", "/wallet", token=self.tokens[user_key])
        
        if success and status_code == 200:
            required_fields = ["user_id", "fiat_balance", "crypto_holdings", "reward_points"]
            if all(field in response for field in required_fields):
                self.log_result(f"Wallet Get ({user_key})", True, 
                              f"Balance: ${response['fiat_balance']:.2f}, Points: {response['reward_points']}")
                return True
            else:
                self.log_result(f"Wallet Get ({user_key})", False, 
                              f"Missing required wallet fields", response)
                return False
        else:
            self.log_result(f"Wallet Get ({user_key})", False, 
                          f"Status: {status_code}, Response: {response}")
            return False
            
    def test_wallet_transactions(self, user_key: str):
        """Test get wallet transactions"""
        success, status_code, response = self.make_request("GET", "/wallet/transactions", token=self.tokens[user_key])
        
        if success and status_code == 200:
            if "transactions" in response:
                self.log_result(f"Wallet Transactions ({user_key})", True, 
                              f"Retrieved {len(response['transactions'])} transactions")
                return True
            else:
                self.log_result(f"Wallet Transactions ({user_key})", False, 
                              f"Missing transactions in response", response)
                return False
        else:
            self.log_result(f"Wallet Transactions ({user_key})", False, 
                          f"Status: {status_code}, Response: {response}")
            return False
            
    def test_rewards_get(self, user_key: str):
        """Test get rewards"""
        success, status_code, response = self.make_request("GET", "/rewards", token=self.tokens[user_key])
        
        if success and status_code == 200:
            if "total_points" in response and "activities" in response:
                self.log_result(f"Rewards Get ({user_key})", True, 
                              f"Total points: {response['total_points']}, Activities: {len(response['activities'])}")
                return True
            else:
                self.log_result(f"Rewards Get ({user_key})", False, 
                              f"Missing total_points or activities", response)
                return False
        else:
            self.log_result(f"Rewards Get ({user_key})", False, 
                          f"Status: {status_code}, Response: {response}")
            return False
            
    def test_rewards_redeem(self, user_key: str):
        """Test redeem rewards"""
        success, status_code, response = self.make_request("POST", "/rewards/redeem", 
                                                         {"points": 100}, 
                                                         token=self.tokens[user_key])
        
        if success and status_code in [200, 201]:
            self.log_result(f"Rewards Redeem ({user_key})", True, 
                          f"Redeemed 100 points successfully")
            return True
        else:
            self.log_result(f"Rewards Redeem ({user_key})", False, 
                          f"Status: {status_code}, Response: {response}")
            return False
            
    def test_referrals_apply(self, user_key: str, referral_code: str):
        """Test apply referral code"""
        success, status_code, response = self.make_request("POST", "/referrals/apply", 
                                                         {"referral_code": referral_code}, 
                                                         token=self.tokens[user_key])
        
        if success and status_code in [200, 201]:
            self.log_result(f"Referrals Apply ({user_key})", True, 
                          f"Applied referral code: {referral_code}")
            return True
        else:
            self.log_result(f"Referrals Apply ({user_key})", False, 
                          f"Status: {status_code}, Response: {response}")
            return False
            
    def test_referrals_my_referrals(self, user_key: str):
        """Test get my referrals"""
        success, status_code, response = self.make_request("GET", "/referrals/my-referrals", token=self.tokens[user_key])
        
        if success and status_code == 200:
            if "referrals" in response and "total_earned" in response and "referral_code" in response:
                self.log_result(f"Referrals My Referrals ({user_key})", True, 
                              f"Referrals: {len(response['referrals'])}, Earned: ${response['total_earned']:.2f}")
                return True
            else:
                self.log_result(f"Referrals My Referrals ({user_key})", False, 
                              f"Missing required referral fields", response)
                return False
        else:
            self.log_result(f"Referrals My Referrals ({user_key})", False, 
                          f"Status: {status_code}, Response: {response}")
            return False
            
    def test_subscription_upgrade(self, user_key: str):
        """Test Pro subscription upgrade"""
        success, status_code, response = self.make_request("POST", "/subscription/upgrade-to-pro", 
                                                         {}, 
                                                         token=self.tokens[user_key])
        
        if success and status_code in [200, 201]:
            self.log_result(f"Subscription Upgrade ({user_key})", True, 
                          f"Upgraded to Pro successfully")
            return True
        else:
            self.log_result(f"Subscription Upgrade ({user_key})", False, 
                          f"Status: {status_code}, Response: {response}")
            return False
            
    def run_comprehensive_test(self):
        """Run all tests in the specified sequence"""
        print("🚀 Starting GigPro Backend API Comprehensive Testing")
        print(f"📍 Base URL: {self.base_url}")
        print("=" * 80)
        
        # 1. Authentication Tests
        print("\n📋 1. AUTHENTICATION TESTS")
        print("-" * 40)
        self.test_auth_signup("user1")
        self.test_auth_login("user1")
        self.test_auth_me("user1")
        self.test_auth_signup("user2")
        
        # 2. Jobs Module Tests (using user1 token)
        print("\n📋 2. JOBS MODULE TESTS")
        print("-" * 40)
        self.test_jobs_get_all("user1")
        self.test_jobs_search("user1")
        self.test_jobs_filter_source("user1")
        self.test_jobs_filter_remote("user1")
        self.test_jobs_apply("user1")
        self.test_jobs_applications("user1")
        
        # 3. Crypto Module Tests
        print("\n📋 3. CRYPTO MODULE TESTS")
        print("-" * 40)
        self.test_crypto_prices("user1")
        self.test_crypto_portfolio("user1")
        self.test_wallet_deposit("user1", 10000)  # Deposit funds first
        self.test_crypto_trade_buy("user1")
        self.test_crypto_portfolio("user1")  # Verify holdings updated
        self.test_crypto_trade_sell("user1")
        self.test_crypto_transactions("user1")
        
        # 4. Flight Module Tests
        print("\n📋 4. FLIGHT MODULE TESTS")
        print("-" * 40)
        self.test_flights_search("user1")
        self.test_flights_book("user1")
        self.test_flights_bookings("user1")
        
        # 5. Wallet Module Tests
        print("\n📋 5. WALLET MODULE TESTS")
        print("-" * 40)
        self.test_wallet_get("user1")
        self.test_wallet_deposit("user1", 100)
        self.test_wallet_transactions("user1")
        
        # 6. Rewards Module Tests
        print("\n📋 6. REWARDS MODULE TESTS")
        print("-" * 40)
        self.test_rewards_get("user1")
        self.test_rewards_redeem("user1")
        
        # 7. Referral System Tests
        print("\n📋 7. REFERRAL SYSTEM TESTS")
        print("-" * 40)
        # Get user1's referral code first
        if "user1" in self.user_data and "referral_code" in self.user_data["user1"]:
            referral_code = self.user_data["user1"]["referral_code"]
            self.test_auth_login("user2")  # Login as user2
            self.test_referrals_apply("user2", referral_code)
            self.test_auth_login("user1")  # Login back as user1
            self.test_referrals_my_referrals("user1")
        else:
            self.log_result("Referral System Tests", False, "Could not get user1 referral code")
        
        # 8. Subscription Tests
        print("\n📋 8. SUBSCRIPTION TESTS")
        print("-" * 40)
        self.test_auth_login("user2")  # Login as user2
        self.test_wallet_deposit("user2", 50)  # Add funds
        self.test_subscription_upgrade("user2")
        self.test_auth_me("user2")  # Verify tier changed
        
        # Generate summary
        self.generate_summary()
        
    def generate_summary(self):
        """Generate test summary"""
        print("\n" + "=" * 80)
        print("📊 TEST SUMMARY")
        print("=" * 80)
        
        total_tests = len(self.test_results)
        passed_tests = len([r for r in self.test_results if r["success"]])
        failed_tests = total_tests - passed_tests
        
        print(f"Total Tests: {total_tests}")
        print(f"✅ Passed: {passed_tests}")
        print(f"❌ Failed: {failed_tests}")
        print(f"Success Rate: {(passed_tests/total_tests)*100:.1f}%")
        
        if failed_tests > 0:
            print(f"\n❌ FAILED TESTS ({failed_tests}):")
            print("-" * 40)
            for result in self.test_results:
                if not result["success"]:
                    print(f"• {result['test']}: {result['details']}")
        
        print(f"\n✅ PASSED TESTS ({passed_tests}):")
        print("-" * 40)
        for result in self.test_results:
            if result["success"]:
                print(f"• {result['test']}: {result['details']}")

if __name__ == "__main__":
    tester = GigProAPITester()
    tester.run_comprehensive_test()