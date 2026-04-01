from firebase_admin import firestore
from firebase_config import get_firestore_db
from datetime import datetime, timezone
from typing import Dict, List, Optional, Any
import uuid

db = get_firestore_db()

class FirestoreService:
    """Service class for Firestore operations"""
    
    @staticmethod
    def generate_id():
        """Generate a unique ID"""
        return str(uuid.uuid4())
    
    # Users Collection
    @staticmethod
    async def create_user(user_data: Dict) -> Dict:
        """Create a new user"""
        user_id = user_data.get('user_id') or f"user_{uuid.uuid4().hex[:12]}"
        user_data['user_id'] = user_id
        user_data['created_at'] = datetime.now(timezone.utc)
        
        db.collection('users').document(user_id).set(user_data)
        return user_data
    
    @staticmethod
    async def get_user_by_email(email: str) -> Optional[Dict]:
        """Get user by email"""
        users_ref = db.collection('users')
        query = users_ref.where('email', '==', email).limit(1)
        docs = query.stream()
        
        for doc in docs:
            return doc.to_dict()
        return None
    
    @staticmethod
    async def get_user_by_phone(phone: str) -> Optional[Dict]:
        """Get user by phone number"""
        users_ref = db.collection('users')
        query = users_ref.where('phone', '==', phone).limit(1)
        docs = query.stream()
        
        for doc in docs:
            return doc.to_dict()
        return None
    
    @staticmethod
    async def get_user_by_id(user_id: str) -> Optional[Dict]:
        """Get user by ID"""
        doc = db.collection('users').document(user_id).get()
        if doc.exists:
            return doc.to_dict()
        return None
    
    @staticmethod
    async def update_user(user_id: str, data: Dict) -> bool:
        """Update user data"""
        db.collection('users').document(user_id).update(data)
        return True
    
    # Salons Collection
    @staticmethod
    async def create_salon(salon_data: Dict) -> Dict:
        """Create a new salon"""
        salon_id = f"salon_{uuid.uuid4().hex[:12]}"
        salon_data['salon_id'] = salon_id
        salon_data['created_at'] = datetime.now(timezone.utc)
        salon_data['rating'] = 0.0
        salon_data['total_reviews'] = 0
        salon_data['services'] = []
        
        db.collection('salons').document(salon_id).set(salon_data)
        return salon_data
    
    @staticmethod
    async def get_salon(salon_id: str) -> Optional[Dict]:
        """Get salon by ID"""
        doc = db.collection('salons').document(salon_id).get()
        if doc.exists:
            return doc.to_dict()
        return None
    
    @staticmethod
    async def get_salons_by_owner(owner_id: str) -> List[Dict]:
        """Get all salons by owner ID"""
        salons_ref = db.collection('salons')
        query = salons_ref.where('owner_id', '==', owner_id)
        docs = query.stream()
        
        return [doc.to_dict() for doc in docs]
    
    @staticmethod
    async def get_nearby_salons(lat: float, lng: float, radius_km: float = 5.0) -> List[Dict]:
        """Get salons near a location (simplified - returns all salons for now)"""
        # Note: Firestore doesn't support geoqueries natively
        # For production, use GeoFirestore or filter on client side
        salons_ref = db.collection('salons')
        docs = salons_ref.stream()
        
        salons = []
        for doc in docs:
            salon = doc.to_dict()
            # Simple distance check (can be improved with proper geospatial library)
            if 'location' in salon and 'latitude' in salon['location'] and 'longitude' in salon['location']:
                # Calculate rough distance (this is simplified)
                salon_lat = salon['location']['latitude']
                salon_lng = salon['location']['longitude']
                
                # Rough distance calculation (1 degree ≈ 111km)
                lat_diff = abs(lat - salon_lat)
                lng_diff = abs(lng - salon_lng)
                distance = ((lat_diff ** 2 + lng_diff ** 2) ** 0.5) * 111
                
                if distance <= radius_km:
                    salons.append(salon)
            else:
                # Include salons without location for now
                salons.append(salon)
        
        return salons
    
    @staticmethod
    async def add_service_to_salon(salon_id: str, service_data: Dict) -> Dict:
        """Add a service to a salon"""
        service_id = f"service_{uuid.uuid4().hex[:12]}"
        service_data['id'] = service_id
        
        salon_ref = db.collection('salons').document(salon_id)
        salon_ref.update({
            'services': firestore.ArrayUnion([service_data])
        })
        
        return service_data
    
    @staticmethod
    async def get_salon_services(salon_id: str) -> List[Dict]:
        """Get all services for a salon"""
        salon = await FirestoreService.get_salon(salon_id)
        if salon:
            return salon.get('services', [])
        return []
    
    # Bookings Collection
    @staticmethod
    async def create_booking(booking_data: Dict) -> Dict:
        """Create a new booking"""
        booking_id = f"booking_{uuid.uuid4().hex[:12]}"
        booking_data['booking_id'] = booking_id
        booking_data['created_at'] = datetime.now(timezone.utc)
        
        db.collection('bookings').document(booking_id).set(booking_data)
        return booking_data
    
    @staticmethod
    async def get_booking(booking_id: str) -> Optional[Dict]:
        """Get booking by ID"""
        doc = db.collection('bookings').document(booking_id).get()
        if doc.exists:
            return doc.to_dict()
        return None
    
    @staticmethod
    async def get_bookings_by_customer(customer_id: str) -> List[Dict]:
        """Get all bookings for a customer"""
        bookings_ref = db.collection('bookings')
        query = bookings_ref.where('customer_id', '==', customer_id)
        docs = query.stream()
        
        return [doc.to_dict() for doc in docs]
    
    @staticmethod
    async def get_bookings_by_salons(salon_ids: List[str]) -> List[Dict]:
        """Get all bookings for a list of salons"""
        if not salon_ids:
            return []
        
        bookings_ref = db.collection('bookings')
        query = bookings_ref.where('salon_id', 'in', salon_ids)
        docs = query.stream()
        
        return [doc.to_dict() for doc in docs]
    
    @staticmethod
    async def update_booking(booking_id: str, data: Dict) -> bool:
        """Update booking data"""
        db.collection('bookings').document(booking_id).update(data)
        return True
    
    # Payment Transactions
    @staticmethod
    async def create_payment_transaction(payment_data: Dict) -> Dict:
        """Create a new payment transaction"""
        session_id = payment_data['session_id']
        payment_data['created_at'] = datetime.now(timezone.utc)
        
        db.collection('payment_transactions').document(session_id).set(payment_data)
        return payment_data
    
    @staticmethod
    async def get_payment_transaction(session_id: str) -> Optional[Dict]:
        """Get payment transaction by session ID"""
        doc = db.collection('payment_transactions').document(session_id).get()
        if doc.exists:
            return doc.to_dict()
        return None
    
    @staticmethod
    async def update_payment_transaction(session_id: str, data: Dict) -> bool:
        """Update payment transaction"""
        db.collection('payment_transactions').document(session_id).update(data)
        return True
    
    # Reviews
    @staticmethod
    async def create_review(review_data: Dict) -> Dict:
        """Create a new review"""
        review_id = f"review_{uuid.uuid4().hex[:12]}"
        review_data['review_id'] = review_id
        review_data['created_at'] = datetime.now(timezone.utc)
        
        db.collection('reviews').document(review_id).set(review_data)
        return review_data
    
    @staticmethod
    async def get_reviews_by_salon(salon_id: str) -> List[Dict]:
        """Get all reviews for a salon"""
        reviews_ref = db.collection('reviews')
        query = reviews_ref.where('salon_id', '==', salon_id)
        docs = query.stream()
        
        return [doc.to_dict() for doc in docs]
    
    @staticmethod
    async def update_salon_rating(salon_id: str, avg_rating: float, total_reviews: int) -> bool:
        """Update salon rating"""
        db.collection('salons').document(salon_id).update({
            'rating': avg_rating,
            'total_reviews': total_reviews
        })
        return True
    
    # User Sessions (for Google Auth)
    @staticmethod
    async def create_user_session(session_data: Dict) -> Dict:
        """Create a new user session"""
        session_token = session_data['session_token']
        session_data['created_at'] = datetime.now(timezone.utc)
        
        db.collection('user_sessions').document(session_token).set(session_data)
        return session_data
    
    @staticmethod
    async def get_user_session(session_token: str) -> Optional[Dict]:
        """Get user session by token"""
        doc = db.collection('user_sessions').document(session_token).get()
        if doc.exists:
            return doc.to_dict()
        return None
    
    @staticmethod
    async def delete_user_session(session_token: str) -> bool:
        """Delete user session"""
        db.collection('user_sessions').document(session_token).delete()
        return True
    
    # OTP Verifications
    @staticmethod
    async def create_otp_verification(otp_data: Dict) -> Dict:
        """Create OTP verification record"""
        otp_id = f"otp_{uuid.uuid4().hex[:12]}"
        otp_data['otp_id'] = otp_id
        
        db.collection('otp_verifications').document(otp_id).set(otp_data)
        return otp_data
    
    @staticmethod
    async def get_otp_verification(email: str, otp: str) -> Optional[Dict]:
        """Get OTP verification"""
        otps_ref = db.collection('otp_verifications')
        query = otps_ref.where('email', '==', email).where('otp', '==', otp).limit(1)
        docs = query.stream()
        
        for doc in docs:
            return doc.to_dict()
        return None
    
    @staticmethod
    async def delete_otp_verifications(email: str) -> bool:
        """Delete all OTP verifications for an email"""
        otps_ref = db.collection('otp_verifications')
        query = otps_ref.where('email', '==', email)
        docs = query.stream()
        
        for doc in docs:
            doc.reference.delete()
        return True
