import requests
import sys
import json
from datetime import datetime, timedelta
import time

class OrvixComprehensiveAPITester:
    def __init__(self, base_url="https://appointment-hub-498.preview.emergentagent.com"):
        self.base_url = base_url
        self.session = requests.Session()
        self.tests_run = 0
        self.tests_passed = 0
        self.customer_session = requests.Session()
        self.owner_session = requests.Session()
        self.test_data = {}

    def log_test(self, name, success, details=""):
        """Log test results"""
        self.tests_run += 1
        if success:
            self.tests_passed += 1
            print(f"✅ {name} - PASSED")
        else:
            print(f"❌ {name} - FAILED: {details}")
        
    def run_test(self, name, method, endpoint, expected_status, data=None, session=None):
        """Run a single API test"""
        if session is None:
            session = self.session
            
        url = f"{self.base_url}/api/{endpoint}"
        headers = {'Content-Type': 'application/json'}

        try:
            if method == 'GET':
                response = session.get(url, headers=headers)
            elif method == 'POST':
                response = session.post(url, json=data, headers=headers)
            elif method == 'PUT':
                response = session.put(url, json=data, headers=headers)
            elif method == 'DELETE':
                response = session.delete(url, headers=headers)

            success = response.status_code == expected_status
            if success:
                try:
                    return True, response.json()
                except:
                    return True, response.text
            else:
                try:
                    error_detail = response.json()
                except:
                    error_detail = response.text
                self.log_test(name, False, f"Expected {expected_status}, got {response.status_code} - {error_detail}")
                return False, {}

        except Exception as e:
            self.log_test(name, False, f"Exception: {str(e)}")
            return False, {}

    def test_customer_auth_flow(self):
        """Test complete customer authentication flow"""
        print("\n🔍 Testing Customer Authentication Flow...")
        
        # Register customer
        customer_email = f"customer_{datetime.now().strftime('%H%M%S')}@test.com"
        success, response = self.run_test(
            "Customer Registration",
            "POST",
            "auth/register",
            200,
            data={
                "email": customer_email,
                "password": "customer123",
                "name": "Test Customer",
                "phone": "9876543210",
                "role": "customer"
            },
            session=self.customer_session
        )
        
        if success:
            self.test_data['customer_email'] = customer_email
            self.test_data['customer_id'] = response.get('user_id')
            self.log_test("Customer Registration", True)
            return True
        return False

    def test_owner_auth_flow(self):
        """Test complete salon owner authentication flow"""
        print("\n🔍 Testing Salon Owner Authentication Flow...")
        
        # Register salon owner
        owner_email = f"owner_{datetime.now().strftime('%H%M%S')}@test.com"
        success, response = self.run_test(
            "Salon Owner Registration",
            "POST",
            "auth/register",
            200,
            data={
                "email": owner_email,
                "password": "owner123",
                "name": "Test Owner",
                "phone": "9876543211",
                "role": "salon_owner"
            },
            session=self.owner_session
        )
        
        if success:
            self.test_data['owner_email'] = owner_email
            self.test_data['owner_id'] = response.get('user_id')
            self.log_test("Salon Owner Registration", True)
            return True
        return False

    def test_otp_authentication(self):
        """Test OTP authentication flow"""
        print("\n🔍 Testing OTP Authentication...")
        
        otp_email = f"otp_{datetime.now().strftime('%H%M%S')}@test.com"
        
        # Send OTP
        success, response = self.run_test(
            "Send OTP",
            "POST",
            "auth/send-otp",
            200,
            data={
                "email": otp_email,
                "role": "customer"
            }
        )
        
        if success and 'otp' in response:
            # Verify OTP
            success, response = self.run_test(
                "Verify OTP",
                "POST",
                "auth/verify-otp",
                200,
                data={
                    "email": otp_email,
                    "otp": response['otp'],
                    "name": "OTP Test User",
                    "phone": "9876543212"
                }
            )
            self.log_test("OTP Authentication Flow", success)
            return success
        
        self.log_test("OTP Authentication Flow", False, "OTP not received")
        return False

    def test_salon_management(self):
        """Test salon creation and management as salon owner"""
        print("\n🔍 Testing Salon Management...")
        
        # Create salon
        success, response = self.run_test(
            "Create Salon",
            "POST",
            "salons",
            200,
            data={
                "name": "Test Luxury Salon",
                "address": "123 Test Street, Delhi",
                "latitude": 28.6139,
                "longitude": 77.2090,
                "description": "A premium test salon"
            },
            session=self.owner_session
        )
        
        if success:
            self.test_data['salon_id'] = response.get('salon_id')
            self.log_test("Create Salon", True)
            
            # Add service to salon
            success, response = self.run_test(
                "Add Service to Salon",
                "POST",
                f"salons/{self.test_data['salon_id']}/services",
                200,
                data={
                    "name": "Premium Haircut",
                    "price": 500.0
                },
                session=self.owner_session
            )
            
            if success:
                self.test_data['service_id'] = response.get('id')
                self.log_test("Add Service", True)
                
                # Get salon services
                success, response = self.run_test(
                    "Get Salon Services",
                    "GET",
                    f"salons/{self.test_data['salon_id']}/services",
                    200,
                    session=self.owner_session
                )
                self.log_test("Get Salon Services", success)
                
                return True
            else:
                self.log_test("Add Service", False)
        else:
            self.log_test("Create Salon", False)
        
        return False

    def test_booking_system(self):
        """Test booking creation and management"""
        print("\n🔍 Testing Booking System...")
        
        if not self.test_data.get('salon_id') or not self.test_data.get('service_id'):
            self.log_test("Booking System", False, "Missing salon or service data")
            return False
        
        # Create booking as customer
        tomorrow = (datetime.now() + timedelta(days=1)).strftime('%Y-%m-%d')
        success, response = self.run_test(
            "Create Booking",
            "POST",
            "bookings",
            200,
            data={
                "salon_id": self.test_data['salon_id'],
                "service_ids": [self.test_data['service_id']],
                "slot_time": "14:00",
                "date": tomorrow
            },
            session=self.customer_session
        )
        
        if success:
            self.test_data['booking_id'] = response.get('booking_id')
            
            # Verify booking charge calculation
            expected_amount = 500.0  # Service price
            platform_fee = expected_amount * 0.10
            gst = platform_fee * 0.18
            expected_total = expected_amount + platform_fee + gst
            
            actual_total = response.get('total_amount', 0)
            booking_charge = response.get('booking_charge', 0)
            
            if abs(actual_total - expected_total) < 0.01:
                self.log_test("Booking Charge Calculation", True)
            else:
                self.log_test("Booking Charge Calculation", False, 
                            f"Expected {expected_total}, got {actual_total}")
            
            if booking_charge == 100.0:
                self.log_test("₹100 Booking Charge", True)
            else:
                self.log_test("₹100 Booking Charge", False, 
                            f"Expected 100.0, got {booking_charge}")
            
            self.log_test("Create Booking", True)
            return True
        else:
            self.log_test("Create Booking", False)
        
        return False

    def test_payment_integration(self):
        """Test payment system integration"""
        print("\n🔍 Testing Payment Integration...")
        
        if not self.test_data.get('booking_id'):
            self.log_test("Payment Integration", False, "No booking ID available")
            return False
        
        # Create checkout session
        success, response = self.run_test(
            "Create Checkout Session",
            "POST",
            "payments/checkout",
            200,
            data={
                "booking_id": self.test_data['booking_id'],
                "origin_url": "https://test.com"
            },
            session=self.customer_session
        )
        
        if success and 'url' in response and 'session_id' in response:
            self.test_data['session_id'] = response['session_id']
            self.log_test("Stripe Checkout Creation", True)
            
            # Test payment status endpoint
            success, response = self.run_test(
                "Get Payment Status",
                "GET",
                f"payments/status/{self.test_data['session_id']}",
                200,
                session=self.customer_session
            )
            self.log_test("Payment Status Check", success)
            return success
        else:
            self.log_test("Stripe Checkout Creation", False)
        
        return False

    def test_analytics_dashboard(self):
        """Test owner analytics dashboard"""
        print("\n🔍 Testing Analytics Dashboard...")
        
        success, response = self.run_test(
            "Get Owner Analytics",
            "GET",
            "owner/analytics",
            200,
            session=self.owner_session
        )
        
        if success:
            required_fields = ['daily_income', 'weekly_income', 'monthly_income', 
                             'yearly_income', 'total_income', 'total_bookings']
            
            missing_fields = [field for field in required_fields if field not in response]
            
            if not missing_fields:
                self.log_test("Analytics Data Structure", True)
            else:
                self.log_test("Analytics Data Structure", False, 
                            f"Missing fields: {missing_fields}")
            
            self.log_test("Owner Analytics", True)
            return True
        else:
            self.log_test("Owner Analytics", False)
        
        return False

    def test_salon_discovery(self):
        """Test salon discovery features"""
        print("\n🔍 Testing Salon Discovery...")
        
        # Get nearby salons
        success, response = self.run_test(
            "Get Nearby Salons",
            "GET",
            "salons/nearby?lat=28.6139&lng=77.2090&radius=10.0",
            200
        )
        
        if success:
            self.log_test("Nearby Salons Search", True)
            
            # Get specific salon details
            if self.test_data.get('salon_id'):
                success, response = self.run_test(
                    "Get Salon Details",
                    "GET",
                    f"salons/{self.test_data['salon_id']}",
                    200
                )
                self.log_test("Salon Details", success)
            
            return True
        else:
            self.log_test("Nearby Salons Search", False)
        
        return False

    def run_comprehensive_tests(self):
        """Run comprehensive test suite"""
        print("🚀 Starting Orvix Comprehensive API Test Suite...")
        print("=" * 60)
        
        # Authentication tests
        customer_auth_success = self.test_customer_auth_flow()
        owner_auth_success = self.test_owner_auth_flow()
        otp_auth_success = self.test_otp_authentication()
        
        # Business logic tests (only if auth successful)
        salon_mgmt_success = False
        booking_success = False
        payment_success = False
        analytics_success = False
        
        if owner_auth_success:
            salon_mgmt_success = self.test_salon_management()
            analytics_success = self.test_analytics_dashboard()
        
        if customer_auth_success and salon_mgmt_success:
            booking_success = self.test_booking_system()
            
        if booking_success:
            payment_success = self.test_payment_integration()
        
        # Discovery tests (no auth required)
        discovery_success = self.test_salon_discovery()
        
        # Print summary
        print("\n" + "=" * 60)
        print("📊 COMPREHENSIVE TEST RESULTS")
        print("=" * 60)
        print(f"✅ Tests passed: {self.tests_passed}/{self.tests_run}")
        print(f"📈 Success rate: {(self.tests_passed/self.tests_run)*100:.1f}%")
        
        print("\n📋 Feature Test Results:")
        print(f"   🔐 Customer Auth: {'✅' if customer_auth_success else '❌'}")
        print(f"   🏪 Owner Auth: {'✅' if owner_auth_success else '❌'}")
        print(f"   📱 OTP Auth: {'✅' if otp_auth_success else '❌'}")
        print(f"   🏢 Salon Management: {'✅' if salon_mgmt_success else '❌'}")
        print(f"   📅 Booking System: {'✅' if booking_success else '❌'}")
        print(f"   💳 Payment Integration: {'✅' if payment_success else '❌'}")
        print(f"   📊 Analytics: {'✅' if analytics_success else '❌'}")
        print(f"   🔍 Salon Discovery: {'✅' if discovery_success else '❌'}")
        
        return self.tests_passed >= (self.tests_run * 0.8)  # 80% success threshold

def main():
    tester = OrvixComprehensiveAPITester()
    success = tester.run_comprehensive_tests()
    return 0 if success else 1

if __name__ == "__main__":
    sys.exit(main())