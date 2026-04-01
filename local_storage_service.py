from typing import Dict, List, Optional, Any
from datetime import datetime, timezone
import uuid
import json
import os

class LocalStorageService:
    """Local storage service for testing without Firebase"""
    
    def __init__(self):
        self.storage_dir = "/tmp/orvix_storage"
        os.makedirs(self.storage_dir, exist_ok=True)
        self.collections = {}
    
    def _get_collection_file(self, collection_name: str) -> str:
        return os.path.join(self.storage_dir, f"{collection_name}.json")
    
    def _load_collection(self, collection_name: str) -> Dict:
        file_path = self._get_collection_file(collection_name)
        if os.path.exists(file_path):
            try:
                with open(file_path, 'r') as f:
                    return json.load(f)
            except:
                return {}
        return {}
    
    def _save_collection(self, collection_name: str, data: Dict):
        file_path = self._get_collection_file(collection_name)
        with open(file_path, 'w') as f:
            json.dump(data, f, default=str)
    
    @staticmethod
    def generate_id():
        """Generate a unique ID"""
        return str(uuid.uuid4())
    
    # Users Collection
    @staticmethod
    async def create_user(user_data: Dict) -> Dict:
        """Create a new user"""
        storage = LocalStorageService()
        users = storage._load_collection('users')
        
        user_id = user_data.get('user_id') or f"user_{uuid.uuid4().hex[:12]}"
        user_data['user_id'] = user_id
        user_data['created_at'] = datetime.now(timezone.utc).isoformat()
        
        users[user_id] = user_data
        storage._save_collection('users', users)
        return user_data
    
    @staticmethod
    async def get_user_by_email(email: str) -> Optional[Dict]:
        """Get user by email"""
        storage = LocalStorageService()
        users = storage._load_collection('users')
        
        for user_id, user_data in users.items():
            if user_data.get('email') == email:
                return user_data
        return None
    
    @staticmethod
    async def get_user_by_phone(phone: str) -> Optional[Dict]:
        """Get user by phone number"""
        storage = LocalStorageService()
        users = storage._load_collection('users')
        
        for user_id, user_data in users.items():
            if user_data.get('phone') == phone:
                return user_data
        return None

    
    @staticmethod
    async def get_user_by_id(user_id: str) -> Optional[Dict]:
        """Get user by ID"""
        storage = LocalStorageService()
        users = storage._load_collection('users')
        return users.get(user_id)
    
    @staticmethod
    async def update_user(user_id: str, data: Dict) -> bool:
        """Update user data"""
        storage = LocalStorageService()
        users = storage._load_collection('users')
        
        if user_id in users:
            users[user_id].update(data)
            storage._save_collection('users', users)
            return True
        return False
    
    # Salons Collection
    @staticmethod
    async def create_salon(salon_data: Dict) -> Dict:
        """Create a new salon"""
        storage = LocalStorageService()
        salons = storage._load_collection('salons')
        
        salon_id = f"salon_{uuid.uuid4().hex[:12]}"
        salon_data['salon_id'] = salon_id
        salon_data['created_at'] = datetime.now(timezone.utc).isoformat()
        salon_data['rating'] = 0.0
        salon_data['total_reviews'] = 0
        salon_data['services'] = []
        
        salons[salon_id] = salon_data
        storage._save_collection('salons', salons)
        return salon_data
    
    @staticmethod
    async def get_salon(salon_id: str) -> Optional[Dict]:
        """Get salon by ID"""
        storage = LocalStorageService()
        salons = storage._load_collection('salons')
        return salons.get(salon_id)
    
    @staticmethod
    async def get_salons_by_owner(owner_id: str) -> List[Dict]:
        """Get all salons by owner ID"""
        storage = LocalStorageService()
        salons = storage._load_collection('salons')
        
        return [salon for salon in salons.values() if salon.get('owner_id') == owner_id]
    
    @staticmethod
    async def get_nearby_salons(lat: float, lng: float, radius_km: float = 5.0) -> List[Dict]:
        """Get salons near a location"""
        storage = LocalStorageService()
        salons = storage._load_collection('salons')
        
        # Simple implementation - return all salons for testing
        return list(salons.values())
    
    @staticmethod
    async def add_service_to_salon(salon_id: str, service_data: Dict) -> Dict:
        """Add a service to a salon"""
        storage = LocalStorageService()
        salons = storage._load_collection('salons')
        
        if salon_id in salons:
            service_id = f"service_{uuid.uuid4().hex[:12]}"
            service_data['id'] = service_id
            
            if 'services' not in salons[salon_id]:
                salons[salon_id]['services'] = []
            
            salons[salon_id]['services'].append(service_data)
            storage._save_collection('salons', salons)
            
            return service_data
        return {}
    
    @staticmethod
    async def get_salon_services(salon_id: str) -> List[Dict]:
        """Get all services for a salon"""
        salon = await LocalStorageService.get_salon(salon_id)
        if salon:
            return salon.get('services', [])
        return []
    
    # Bookings Collection
    @staticmethod
    async def create_booking(booking_data: Dict) -> Dict:
        """Create a new booking"""
        storage = LocalStorageService()
        bookings = storage._load_collection('bookings')
        
        booking_id = f"booking_{uuid.uuid4().hex[:12]}"
        booking_data['booking_id'] = booking_id
        booking_data['created_at'] = datetime.now(timezone.utc).isoformat()
        
        bookings[booking_id] = booking_data
        storage._save_collection('bookings', bookings)
        return booking_data
    
    @staticmethod
    async def get_booking(booking_id: str) -> Optional[Dict]:
        """Get booking by ID"""
        storage = LocalStorageService()
        bookings = storage._load_collection('bookings')
        return bookings.get(booking_id)
    
    @staticmethod
    async def get_bookings_by_customer(customer_id: str) -> List[Dict]:
        """Get all bookings for a customer"""
        storage = LocalStorageService()
        bookings = storage._load_collection('bookings')
        
        return [booking for booking in bookings.values() if booking.get('customer_id') == customer_id]
    
    @staticmethod
    async def get_bookings_by_salons(salon_ids: List[str]) -> List[Dict]:
        """Get all bookings for a list of salons"""
        storage = LocalStorageService()
        bookings = storage._load_collection('bookings')
        
        return [booking for booking in bookings.values() if booking.get('salon_id') in salon_ids]
    
    @staticmethod
    async def update_booking(booking_id: str, data: Dict) -> bool:
        """Update booking data"""
        storage = LocalStorageService()
        bookings = storage._load_collection('bookings')
        
        if booking_id in bookings:
            bookings[booking_id].update(data)
            storage._save_collection('bookings', bookings)
            return True
        return False
    
    # Payment Transactions
    @staticmethod
    async def create_payment_transaction(payment_data: Dict) -> Dict:
        """Create a new payment transaction"""
        storage = LocalStorageService()
        payments = storage._load_collection('payment_transactions')
        
        session_id = payment_data['session_id']
        payment_data['created_at'] = datetime.now(timezone.utc).isoformat()
        
        payments[session_id] = payment_data
        storage._save_collection('payment_transactions', payments)
        return payment_data
    
    @staticmethod
    async def get_payment_transaction(session_id: str) -> Optional[Dict]:
        """Get payment transaction by session ID"""
        storage = LocalStorageService()
        payments = storage._load_collection('payment_transactions')
        return payments.get(session_id)
    
    @staticmethod
    async def update_payment_transaction(session_id: str, data: Dict) -> bool:
        """Update payment transaction"""
        storage = LocalStorageService()
        payments = storage._load_collection('payment_transactions')
        
        if session_id in payments:
            payments[session_id].update(data)
            storage._save_collection('payment_transactions', payments)
            return True
        return False
    
    # Reviews
    @staticmethod
    async def create_review(review_data: Dict) -> Dict:
        """Create a new review"""
        storage = LocalStorageService()
        reviews = storage._load_collection('reviews')
        
        review_id = f"review_{uuid.uuid4().hex[:12]}"
        review_data['review_id'] = review_id
        review_data['created_at'] = datetime.now(timezone.utc).isoformat()
        
        reviews[review_id] = review_data
        storage._save_collection('reviews', reviews)
        return review_data
    
    @staticmethod
    async def get_reviews_by_salon(salon_id: str) -> List[Dict]:
        """Get all reviews for a salon"""
        storage = LocalStorageService()
        reviews = storage._load_collection('reviews')
        
        return [review for review in reviews.values() if review.get('salon_id') == salon_id]
    
    @staticmethod
    async def update_salon_rating(salon_id: str, avg_rating: float, total_reviews: int) -> bool:
        """Update salon rating"""
        storage = LocalStorageService()
        salons = storage._load_collection('salons')
        
        if salon_id in salons:
            salons[salon_id]['rating'] = avg_rating
            salons[salon_id]['total_reviews'] = total_reviews
            storage._save_collection('salons', salons)
            return True
        return False
    
    # User Sessions (for Google Auth)
    @staticmethod
    async def create_user_session(session_data: Dict) -> Dict:
        """Create a new user session"""
        storage = LocalStorageService()
        sessions = storage._load_collection('user_sessions')
        
        session_token = session_data['session_token']
        session_data['created_at'] = datetime.now(timezone.utc).isoformat()
        
        sessions[session_token] = session_data
        storage._save_collection('user_sessions', sessions)
        return session_data
    
    @staticmethod
    async def get_user_session(session_token: str) -> Optional[Dict]:
        """Get user session by token"""
        storage = LocalStorageService()
        sessions = storage._load_collection('user_sessions')
        return sessions.get(session_token)
    
    @staticmethod
    async def delete_user_session(session_token: str) -> bool:
        """Delete user session"""
        storage = LocalStorageService()
        sessions = storage._load_collection('user_sessions')
        
        if session_token in sessions:
            del sessions[session_token]
            storage._save_collection('user_sessions', sessions)
            return True
        return False
    
    # OTP Verifications
    @staticmethod
    async def create_otp_verification(otp_data: Dict) -> Dict:
        """Create OTP verification record"""
        storage = LocalStorageService()
        otps = storage._load_collection('otp_verifications')
        
        otp_id = f"otp_{uuid.uuid4().hex[:12]}"
        otp_data['otp_id'] = otp_id
        
        otps[otp_id] = otp_data
        storage._save_collection('otp_verifications', otps)
        return otp_data
    
    @staticmethod
    async def get_otp_verification(email: str, otp: str) -> Optional[Dict]:
        """Get OTP verification"""
        storage = LocalStorageService()
        otps = storage._load_collection('otp_verifications')
        
        for otp_data in otps.values():
            if otp_data.get('email') == email and otp_data.get('otp') == otp:
                return otp_data
        return None
    
    @staticmethod
    async def delete_otp_verifications(email: str) -> bool:
        """Delete all OTP verifications for an email"""
        storage = LocalStorageService()
        otps = storage._load_collection('otp_verifications')
        
        to_delete = [otp_id for otp_id, otp_data in otps.items() if otp_data.get('email') == email]
        
        for otp_id in to_delete:
            del otps[otp_id]
        
        storage._save_collection('otp_verifications', otps)
        return True