import requests
import sys
import json
from datetime import datetime

class OrvixAPITester:
    def __init__(self, base_url="https://appointment-hub-498.preview.emergentagent.com"):
        self.base_url = base_url
        self.session = requests.Session()
        self.tests_run = 0
        self.tests_passed = 0
        self.user_tokens = {}
        self.test_data = {}

    def run_test(self, name, method, endpoint, expected_status, data=None, cookies=None):
        """Run a single API test"""
        url = f"{self.base_url}/api/{endpoint}"
        headers = {'Content-Type': 'application/json'}
        
        self.tests_run += 1
        print(f"\n🔍 Testing {name}...")
        print(f"   URL: {url}")
        
        try:
            if method == 'GET':
                response = self.session.get(url, headers=headers, cookies=cookies)
            elif method == 'POST':
                response = self.session.post(url, json=data, headers=headers, cookies=cookies)
            elif method == 'PUT':
                response = self.session.put(url, json=data, headers=headers, cookies=cookies)
            elif method == 'DELETE':
                response = self.session.delete(url, headers=headers, cookies=cookies)

            success = response.status_code == expected_status
            if success:
                self.tests_passed += 1
                print(f"✅ Passed - Status: {response.status_code}")
                try:
                    return True, response.json()
                except:
                    return True, {}
            else:
                print(f"❌ Failed - Expected {expected_status}, got {response.status_code}")
                try:
                    print(f"   Response: {response.json()}")
                except:
                    print(f"   Response: {response.text}")
                return False, {}

        except Exception as e:
            print(f"❌ Failed - Error: {str(e)}")
            return False, {}

    def test_customer_registration(self):
        """Test customer registration with email+password"""
        test_email = f"test_customer_{datetime.now().strftime('%H%M%S')}@test.com"
        success, response = self.run_test(
            "Customer Registration",
            "POST",
            "auth/register",
            200,
            data={
                "email": test_email,
                "password": "customer123",
                "name": "Test Customer",
                "phone": "9876543210",
                "role": "customer"
            }
        )
        if success:
            self.test_data['customer_email'] = test_email
            self.test_data['customer_id'] = response.get('id')
        return success

    def test_customer_login(self):
        """Test customer login"""
        success, response = self.run_test(
            "Customer Login",
            "POST",
            "auth/login",
            200,
            data={
                "email": self.test_data.get('customer_email', 'customer@test.com'),
                "password": "customer123"
            }
        )
        return success

    def test_salon_owner_registration(self):
        """Test salon owner registration"""
        test_email = f"test_owner_{datetime.now().strftime('%H%M%S')}@test.com"
        success, response = self.run_test(
            "Salon Owner Registration",
            "POST",
            "auth/register",
            200,
            data={
                "email": test_email,
                "password": "owner123",
                "name": "Test Owner",
                "phone": "9876543211",
                "role": "salon_owner"
            }
        )
        if success:
            self.test_data['owner_email'] = test_email
            self.test_data['owner_id'] = response.get('id')
        return success

    def test_salon_owner_login(self):
        """Test salon owner login"""
        success, response = self.run_test(
            "Salon Owner Login",
            "POST",
            "auth/login",
            200,
            data={
                "email": self.test_data.get('owner_email', 'owner@test.com'),
                "password": "owner123"
            }
        )
        return success

    def test_otp_flow(self):
        """Test OTP authentication flow"""
        test_email = f"otp_test_{datetime.now().strftime('%H%M%S')}@test.com"
        
        # Send OTP
        success, response = self.run_test(
            "Send OTP",
            "POST",
            "auth/send-otp",
            200,
            data={
                "email": test_email,
                "role": "customer"
            }
        )
        
        if not success:
            return False
            
        otp = response.get('otp')
        if not otp:
            print("❌ OTP not returned in response")
            return False
            
        # Verify OTP
        success, response = self.run_test(
            "Verify OTP",
            "POST",
            "auth/verify-otp",
            200,
            data={
                "email": test_email,
                "otp": otp,
                "name": "OTP Test User",
                "phone": "9876543212"
            }
        )
        return success

    def test_create_salon(self):
        """Test salon creation"""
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
            }
        )
        if success:
            self.test_data['salon_id'] = response.get('id')
        return success

    def test_add_service(self):
        """Test adding service to salon"""
        salon_id = self.test_data.get('salon_id')
        if not salon_id:
            print("❌ No salon ID available for service test")
            return False
            
        success, response = self.run_test(
            "Add Service",
            "POST",
            f"salons/{salon_id}/services",
            200,
            data={
                "name": "Premium Haircut",
                "price": 500.0
            }
        )
        if success:
            self.test_data['service_id'] = response.get('id')
        return success

    def test_nearby_salons(self):
        """Test nearby salons search"""
        success, response = self.run_test(
            "Get Nearby Salons",
            "GET",
            "salons/nearby?lat=28.6139&lng=77.2090&radius=10",
            200
        )
        return success

    def test_salon_details(self):
        """Test getting salon details"""
        salon_id = self.test_data.get('salon_id')
        if not salon_id:
            print("❌ No salon ID available for details test")
            return False
            
        success, response = self.run_test(
            "Get Salon Details",
            "GET",
            f"salons/{salon_id}",
            200
        )
        return success

    def test_salon_services(self):
        """Test getting salon services"""
        salon_id = self.test_data.get('salon_id')
        if not salon_id:
            print("❌ No salon ID available for services test")
            return False
            
        success, response = self.run_test(
            "Get Salon Services",
            "GET",
            f"salons/{salon_id}/services",
            200
        )
        return success

    def test_create_booking(self):
        """Test booking creation"""
        salon_id = self.test_data.get('salon_id')
        service_id = self.test_data.get('service_id')
        
        if not salon_id or not service_id:
            print("❌ Missing salon_id or service_id for booking test")
            return False
            
        success, response = self.run_test(
            "Create Booking",
            "POST",
            "bookings",
            200,
            data={
                "salon_id": salon_id,
                "service_ids": [service_id],
                "slot_time": "14:00",
                "date": "2024-12-25"
            }
        )
        if success:
            self.test_data['booking_id'] = response.get('id')
        return success

    def test_get_bookings(self):
        """Test getting user bookings"""
        success, response = self.run_test(
            "Get Bookings",
            "GET",
            "bookings",
            200
        )
        return success

    def test_payment_checkout(self):
        """Test payment checkout creation"""
        booking_id = self.test_data.get('booking_id')
        if not booking_id:
            print("❌ No booking ID available for payment test")
            return False
            
        success, response = self.run_test(
            "Create Payment Checkout",
            "POST",
            "payments/checkout",
            200,
            data={
                "booking_id": booking_id,
                "origin_url": "https://appointment-hub-498.preview.emergentagent.com"
            }
        )
        if success:
            self.test_data['session_id'] = response.get('session_id')
        return success

    def test_payment_status(self):
        """Test payment status check"""
        session_id = self.test_data.get('session_id')
        if not session_id:
            print("❌ No session ID available for payment status test")
            return False
            
        success, response = self.run_test(
            "Get Payment Status",
            "GET",
            f"payments/status/{session_id}",
            200
        )
        return success

    def test_owner_analytics(self):
        """Test owner analytics"""
        success, response = self.run_test(
            "Get Owner Analytics",
            "GET",
            "owner/analytics",
            200
        )
        return success

    def test_auth_me(self):
        """Test getting current user info"""
        success, response = self.run_test(
            "Get Current User",
            "GET",
            "auth/me",
            200
        )
        return success

def main():
    print("🚀 Starting Orvix API Testing...")
    tester = OrvixAPITester()
    
    # Test authentication flows
    print("\n" + "="*50)
    print("TESTING AUTHENTICATION")
    print("="*50)
    
    if not tester.test_customer_registration():
        print("❌ Customer registration failed, stopping tests")
        return 1
        
    if not tester.test_customer_login():
        print("❌ Customer login failed, stopping tests")
        return 1
        
    if not tester.test_salon_owner_registration():
        print("❌ Salon owner registration failed, stopping tests")
        return 1
        
    if not tester.test_salon_owner_login():
        print("❌ Salon owner login failed, stopping tests")
        return 1
        
    if not tester.test_otp_flow():
        print("❌ OTP flow failed")
        
    # Test salon management (as salon owner)
    print("\n" + "="*50)
    print("TESTING SALON MANAGEMENT")
    print("="*50)
    
    if not tester.test_create_salon():
        print("❌ Salon creation failed")
        
    if not tester.test_add_service():
        print("❌ Service addition failed")
        
    if not tester.test_salon_details():
        print("❌ Salon details failed")
        
    if not tester.test_salon_services():
        print("❌ Salon services failed")
        
    if not tester.test_owner_analytics():
        print("❌ Owner analytics failed")
    
    # Test customer features
    print("\n" + "="*50)
    print("TESTING CUSTOMER FEATURES")
    print("="*50)
    
    if not tester.test_nearby_salons():
        print("❌ Nearby salons search failed")
        
    # Switch to customer session for booking tests
    tester.test_customer_login()
    
    if not tester.test_create_booking():
        print("❌ Booking creation failed")
        
    if not tester.test_get_bookings():
        print("❌ Get bookings failed")
        
    if not tester.test_payment_checkout():
        print("❌ Payment checkout failed")
        
    if not tester.test_payment_status():
        print("❌ Payment status failed")
        
    if not tester.test_auth_me():
        print("❌ Auth me failed")
    
    # Print final results
    print("\n" + "="*50)
    print("TEST RESULTS")
    print("="*50)
    print(f"📊 Tests passed: {tester.tests_passed}/{tester.tests_run}")
    success_rate = (tester.tests_passed / tester.tests_run) * 100 if tester.tests_run > 0 else 0
    print(f"📈 Success rate: {success_rate:.1f}%")
    
    if success_rate >= 80:
        print("🎉 Backend API testing completed successfully!")
        return 0
    else:
        print("⚠️  Backend API has significant issues")
        return 1

if __name__ == "__main__":
    sys.exit(main())