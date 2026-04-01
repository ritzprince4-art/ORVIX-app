from fastapi import FastAPI, APIRouter, HTTPException, Request, Response, Depends
from fastapi.responses import JSONResponse
from dotenv import load_dotenv
from starlette.middleware.cors import CORSMiddleware
import os
import logging
import secrets
import random
import bcrypt
import jwt
import uuid
import httpx
from pathlib import Path
from pydantic import BaseModel, Field, EmailStr, ConfigDict
from typing import List, Optional, Dict, Any
from datetime import datetime, timezone, timedelta
from emergentintegrations.payments.stripe.checkout import StripeCheckout, CheckoutSessionResponse, CheckoutStatusResponse, CheckoutSessionRequest

ROOT_DIR = Path(__file__).parent
load_dotenv(ROOT_DIR / '.env')

USE_FIREBASE = os.environ.get('USE_FIREBASE', 'true').lower() == 'true'

# Import database service with fallback
if USE_FIREBASE:
    try:
        from firestore_service import FirestoreService
        logging.info("Using Firebase/Firestore as database")
    except Exception as e:
        logging.warning(f"Firebase import failed: {e}. Falling back to local storage")
        from local_storage_service import LocalStorageService as FirestoreService
        USE_FIREBASE = False
else:
    from local_storage_service import LocalStorageService as FirestoreService
    logging.info("Using Local Storage as database")

app = FastAPI()
api_router = APIRouter(prefix="/api")

JWT_ALGORITHM = "HS256"

def get_jwt_secret() -> str:
    return os.environ["JWT_SECRET"]

def hash_password(password: str) -> str:
    salt = bcrypt.gensalt()
    hashed = bcrypt.hashpw(password.encode("utf-8"), salt)
    return hashed.decode("utf-8")

def verify_password(plain_password: str, hashed_password: str) -> bool:
    return bcrypt.checkpw(plain_password.encode("utf-8"), hashed_password.encode("utf-8"))

def create_access_token(user_id: str, email: str) -> str:
    payload = {"sub": user_id, "email": email, "exp": datetime.now(timezone.utc) + timedelta(minutes=15), "type": "access"}
    return jwt.encode(payload, get_jwt_secret(), algorithm=JWT_ALGORITHM)

def create_refresh_token(user_id: str) -> str:
    payload = {"sub": user_id, "exp": datetime.now(timezone.utc) + timedelta(days=7), "type": "refresh"}
    return jwt.encode(payload, get_jwt_secret(), algorithm=JWT_ALGORITHM)

async def get_current_user(request: Request) -> dict:
    session_token = request.cookies.get("session_token")
    access_token = request.cookies.get("access_token")
    
    if session_token:
        session_doc = await FirestoreService.get_user_session(session_token)
        if session_doc:
            expires_at = session_doc["expires_at"]
            if isinstance(expires_at, str):
                expires_at = datetime.fromisoformat(expires_at)
            if expires_at.tzinfo is None:
                expires_at = expires_at.replace(tzinfo=timezone.utc)
            
            if expires_at < datetime.now(timezone.utc):
                raise HTTPException(status_code=401, detail="Session expired")
            
            user = await FirestoreService.get_user_by_id(session_doc["user_id"])
            if user:
                return user
    
    if access_token:
        try:
            payload = jwt.decode(access_token, get_jwt_secret(), algorithms=[JWT_ALGORITHM])
            if payload.get("type") != "access":
                raise HTTPException(status_code=401, detail="Invalid token type")
            user = await FirestoreService.get_user_by_id(payload["sub"])
            if user:
                return user
        except jwt.ExpiredSignatureError:
            raise HTTPException(status_code=401, detail="Token expired")
        except jwt.InvalidTokenError:
            raise HTTPException(status_code=401, detail="Invalid token")
    
    auth_header = request.headers.get("Authorization", "")
    if auth_header.startswith("Bearer "):
        token = auth_header[7:]
        try:
            payload = jwt.decode(token, get_jwt_secret(), algorithms=[JWT_ALGORITHM])
            if payload.get("type") == "access":
                user = await FirestoreService.get_user_by_id(payload["sub"])
                if user:
                    return user
        except:
            pass
    
    raise HTTPException(status_code=401, detail="Not authenticated")

class RegisterRequest(BaseModel):
    email: EmailStr
    password: str
    name: str
    phone: str
    role: str

class LoginRequest(BaseModel):
    email: EmailStr
    password: str

class SendOTPRequest(BaseModel):
    email: EmailStr
    role: str

class VerifyOTPRequest(BaseModel):
    email: EmailStr
    otp: str
    name: Optional[str] = None
    phone: Optional[str] = None

class GoogleAuthRequest(BaseModel):
    session_id: str
    role: str

class FirebaseGoogleAuthRequest(BaseModel):
    uid: str
    email: str
    name: str
    picture: Optional[str] = None
    role: str

class UserResponse(BaseModel):
    model_config = ConfigDict(extra="ignore")
    user_id: str
    email: str
    name: str
    phone: Optional[str] = None
    role: str
    picture: Optional[str] = None

class SalonCreate(BaseModel):
    name: str
    address: str
    latitude: float
    longitude: float
    description: Optional[str] = None

class SalonResponse(BaseModel):
    model_config = ConfigDict(extra="ignore")
    salon_id: str
    owner_id: str
    name: str
    address: str
    location: Dict[str, Any]
    rating: float
    total_reviews: int
    description: Optional[str] = None
    services: List[Dict[str, Any]] = []

class ServiceCreate(BaseModel):
    name: str
    price: float

class BookingCreate(BaseModel):
    salon_id: str
    service_ids: List[str]
    slot_time: str
    date: str

class BookingResponse(BaseModel):
    model_config = ConfigDict(extra="ignore")
    booking_id: str
    customer_id: str
    salon_id: str
    service_ids: List[str]
    slot_time: str
    date: str
    amount: float
    platform_fee: float
    gst: float
    total_amount: float
    booking_charge: float
    status: str
    payment_status: str

class ReviewCreate(BaseModel):
    salon_id: str
    booking_id: str
    rating: int
    comment: Optional[str] = None

class CheckoutRequest(BaseModel):
    booking_id: str
    origin_url: str

@api_router.post("/auth/firebase-google", response_model=UserResponse)
async def firebase_google_auth(request: FirebaseGoogleAuthRequest, response: Response):
    """Handle Firebase Google authentication"""
    user = await FirestoreService.get_user_by_email(request.email)
    
    if user:
        user_id = user["user_id"]
        await FirestoreService.update_user(user_id, {
            "name": request.name,
            "picture": request.picture
        })
    else:
        user = await FirestoreService.create_user({
            "firebase_uid": request.uid,
            "email": request.email,
            "name": request.name,
            "phone": "",
            "role": request.role,
            "picture": request.picture
        })
        user_id = user["user_id"]
    
    access_token = create_access_token(user_id, user["email"])
    refresh_token = create_refresh_token(user_id)
    
    response.set_cookie(key="access_token", value=access_token, httponly=True, secure=False, samesite="lax", max_age=900, path="/")
    response.set_cookie(key="refresh_token", value=refresh_token, httponly=True, secure=False, samesite="lax", max_age=604800, path="/")
    
    user_data = await FirestoreService.get_user_by_id(user_id)
    return UserResponse(**user_data)
async def google_auth(request: GoogleAuthRequest, response: Response):
    async with httpx.AsyncClient() as client:
        headers = {"X-Session-ID": request.session_id}
        resp = await client.get(
            "https://demobackend.emergentagent.com/auth/v1/env/oauth/session-data",
            headers=headers
        )
        if resp.status_code != 200:
            raise HTTPException(status_code=400, detail="Invalid session")
        
        data = resp.json()
    
    user = await FirestoreService.get_user_by_email(data["email"])
    
    if user:
        user_id = user["user_id"]
        await FirestoreService.update_user(user_id, {
            "name": data["name"],
            "picture": data.get("picture")
        })
    else:
        user = await FirestoreService.create_user({
            "email": data["email"],
            "name": data["name"],
            "phone": "",
            "role": request.role,
            "picture": data.get("picture")
        })
        user_id = user["user_id"]
    
    session_token = data["session_token"]
    await FirestoreService.create_user_session({
        "user_id": user_id,
        "session_token": session_token,
        "expires_at": datetime.now(timezone.utc) + timedelta(days=7)
    })
    
    response.set_cookie(
        key="session_token",
        value=session_token,
        httponly=True,
        secure=True,
        samesite="none",
        max_age=604800,
        path="/"
    )
    
    user_data = await FirestoreService.get_user_by_id(user_id)
    return UserResponse(**user_data)

@api_router.post("/auth/register", response_model=UserResponse)
async def register(request: RegisterRequest, response: Response):
    email = request.email.lower()
    existing = await FirestoreService.get_user_by_email(email)
    if existing:
        raise HTTPException(status_code=400, detail="Email already registered")
    
    hashed = hash_password(request.password)
    user = await FirestoreService.create_user({
        "email": email,
        "password_hash": hashed,
        "name": request.name,
        "phone": request.phone,
        "role": request.role
    })
    
    user_id = user["user_id"]
    access_token = create_access_token(user_id, email)
    refresh_token = create_refresh_token(user_id)
    
    response.set_cookie(key="access_token", value=access_token, httponly=True, secure=False, samesite="lax", max_age=900, path="/")
    response.set_cookie(key="refresh_token", value=refresh_token, httponly=True, secure=False, samesite="lax", max_age=604800, path="/")
    
    user.pop("password_hash", None)
    return UserResponse(**user)

@api_router.post("/auth/login", response_model=UserResponse)
async def login(request: LoginRequest, response: Response):
    email = request.email.lower()
    user = await FirestoreService.get_user_by_email(email)
    if not user or "password_hash" not in user:
        raise HTTPException(status_code=401, detail="Invalid credentials")
    
    if not verify_password(request.password, user["password_hash"]):
        raise HTTPException(status_code=401, detail="Invalid credentials")
    
    user_id = user["user_id"]
    access_token = create_access_token(user_id, email)
    refresh_token = create_refresh_token(user_id)
    
    response.set_cookie(key="access_token", value=access_token, httponly=True, secure=False, samesite="lax", max_age=900, path="/")
    response.set_cookie(key="refresh_token", value=refresh_token, httponly=True, secure=False, samesite="lax", max_age=604800, path="/")
    
    user.pop("password_hash", None)
    return UserResponse(**user)

@api_router.post("/auth/send-otp")
async def send_otp(request: SendOTPRequest):
    email = request.email.lower()
    otp = str(random.randint(100000, 999999))
    
    await FirestoreService.delete_otp_verifications(email)
    await FirestoreService.create_otp_verification({
        "email": email,
        "otp": otp,
        "role": request.role,
        "expires_at": datetime.now(timezone.utc) + timedelta(minutes=10),
        "verified": False
    })
    
    logging.info(f"OTP for {email}: {otp}")
    return {"message": "OTP sent successfully", "otp": otp}

@api_router.post("/auth/verify-otp", response_model=UserResponse)
async def verify_otp(request: VerifyOTPRequest, response: Response):
    email = request.email.lower()
    otp_doc = await FirestoreService.get_otp_verification(email, request.otp)
    
    if not otp_doc:
        raise HTTPException(status_code=400, detail="Invalid OTP")
    
    expires_at = otp_doc["expires_at"]
    if isinstance(expires_at, str):
        expires_at = datetime.fromisoformat(expires_at)
    if expires_at.tzinfo is None:
        expires_at = expires_at.replace(tzinfo=timezone.utc)
    
    if expires_at < datetime.now(timezone.utc):
        raise HTTPException(status_code=400, detail="OTP expired")
    
    user = await FirestoreService.get_user_by_email(email)
    if user:
        user_id = user["user_id"]
    else:
        if not request.name or not request.phone:
            raise HTTPException(status_code=400, detail="Name and phone required for new user")
        user = await FirestoreService.create_user({
            "email": email,
            "name": request.name,
            "phone": request.phone,
            "role": otp_doc["role"]
        })
        user_id = user["user_id"]
    
    access_token = create_access_token(user_id, email)
    refresh_token = create_refresh_token(user_id)
    
    response.set_cookie(key="access_token", value=access_token, httponly=True, secure=False, samesite="lax", max_age=900, path="/")
    response.set_cookie(key="refresh_token", value=refresh_token, httponly=True, secure=False, samesite="lax", max_age=604800, path="/")
    
    return UserResponse(**user)

@api_router.get("/auth/me", response_model=UserResponse)
async def get_me(request: Request):
    user = await get_current_user(request)
    return UserResponse(**user)

@api_router.post("/auth/logout")
async def logout(request: Request, response: Response):
    session_token = request.cookies.get("session_token")
    if session_token:
        await FirestoreService.delete_user_session(session_token)
    response.delete_cookie("session_token", path="/")
    response.delete_cookie("access_token", path="/")
    response.delete_cookie("refresh_token", path="/")
    return {"message": "Logged out successfully"}

@api_router.post("/salons", response_model=SalonResponse)
async def create_salon(salon: SalonCreate, request: Request):
    user = await get_current_user(request)
    if user["role"] != "salon_owner":
        raise HTTPException(status_code=403, detail="Only salon owners can create salons")
    
    salon_data = await FirestoreService.create_salon({
        "owner_id": user["user_id"],
        "name": salon.name,
        "address": salon.address,
        "location": {
            "latitude": salon.latitude,
            "longitude": salon.longitude
        },
        "description": salon.description
    })
    
    return SalonResponse(**salon_data)

@api_router.get("/salons/nearby")
async def get_nearby_salons(lat: float, lng: float, radius: float = 10.0):
    salons = await FirestoreService.get_nearby_salons(lat, lng, radius)
    return salons

@api_router.get("/salons/{salon_id}")
async def get_salon(salon_id: str):
    salon = await FirestoreService.get_salon(salon_id)
    if not salon:
        raise HTTPException(status_code=404, detail="Salon not found")
    return salon

@api_router.post("/salons/{salon_id}/services")
async def add_service(salon_id: str, service: ServiceCreate, request: Request):
    user = await get_current_user(request)
    salon = await FirestoreService.get_salon(salon_id)
    if not salon:
        raise HTTPException(status_code=404, detail="Salon not found")
    if salon["owner_id"] != user["user_id"]:
        raise HTTPException(status_code=403, detail="Not authorized")
    
    service_doc = await FirestoreService.add_service_to_salon(salon_id, {
        "name": service.name,
        "price": service.price
    })
    return service_doc

@api_router.get("/salons/{salon_id}/services")
async def get_services(salon_id: str):
    services = await FirestoreService.get_salon_services(salon_id)
    return services

@api_router.post("/bookings", response_model=BookingResponse)
async def create_booking(booking: BookingCreate, request: Request):
    user = await get_current_user(request)
    if user["role"] != "customer":
        raise HTTPException(status_code=403, detail="Only customers can create bookings")
    
    salon = await FirestoreService.get_salon(booking.salon_id)
    if not salon:
        raise HTTPException(status_code=404, detail="Salon not found")
    
    services = [s for s in salon.get("services", []) if s["id"] in booking.service_ids]
    if len(services) != len(booking.service_ids):
        raise HTTPException(status_code=400, detail="Invalid service IDs")
    
    amount = sum(s["price"] for s in services)
    platform_fee = amount * 0.10
    gst = platform_fee * 0.18
    total_amount = amount + platform_fee + gst
    
    booking_data = await FirestoreService.create_booking({
        "customer_id": user["user_id"],
        "salon_id": booking.salon_id,
        "service_ids": booking.service_ids,
        "slot_time": booking.slot_time,
        "date": booking.date,
        "amount": amount,
        "platform_fee": platform_fee,
        "gst": gst,
        "total_amount": total_amount,
        "booking_charge": 100.0,
        "status": "pending",
        "payment_status": "pending"
    })
    
    return BookingResponse(**booking_data)

@api_router.get("/bookings")
async def get_bookings(request: Request):
    user = await get_current_user(request)
    if user["role"] == "customer":
        bookings = await FirestoreService.get_bookings_by_customer(user["user_id"])
    else:
        owner_salons = await FirestoreService.get_salons_by_owner(user["user_id"])
        salon_ids = [s["salon_id"] for s in owner_salons]
        bookings = await FirestoreService.get_bookings_by_salons(salon_ids)
    return bookings

@api_router.post("/payments/checkout")
async def create_checkout(checkout_req: CheckoutRequest, request: Request):
    user = await get_current_user(request)
    booking = await FirestoreService.get_booking(checkout_req.booking_id)
    if not booking:
        raise HTTPException(status_code=404, detail="Booking not found")
    if booking["customer_id"] != user["user_id"]:
        raise HTTPException(status_code=403, detail="Not authorized")
    
    amount = float(booking["total_amount"])
    
    host_url = checkout_req.origin_url
    success_url = f"{host_url}/payment-success?session_id={{CHECKOUT_SESSION_ID}}"
    cancel_url = f"{host_url}/payment-cancel"
    
    stripe_checkout = StripeCheckout(
        api_key=os.environ["STRIPE_API_KEY"],
        webhook_url=f"{host_url}/api/webhook/stripe"
    )
    
    session_request = CheckoutSessionRequest(
        amount=amount,
        currency="inr",
        success_url=success_url,
        cancel_url=cancel_url,
        metadata={"booking_id": checkout_req.booking_id, "user_id": user["user_id"]}
    )
    
    session = await stripe_checkout.create_checkout_session(session_request)
    
    await FirestoreService.create_payment_transaction({
        "session_id": session.session_id,
        "booking_id": checkout_req.booking_id,
        "user_id": user["user_id"],
        "amount": amount,
        "currency": "inr",
        "status": "pending",
        "payment_status": "pending"
    })
    
    return {"url": session.url, "session_id": session.session_id}

@api_router.get("/payments/status/{session_id}")
async def get_payment_status(session_id: str, request: Request):
    payment = await FirestoreService.get_payment_transaction(session_id)
    if not payment:
        raise HTTPException(status_code=404, detail="Payment not found")
    
    stripe_checkout = StripeCheckout(
        api_key=os.environ["STRIPE_API_KEY"],
        webhook_url=""
    )
    
    status = await stripe_checkout.get_checkout_status(session_id)
    
    if status.payment_status == "paid" and payment["payment_status"] != "paid":
        await FirestoreService.update_payment_transaction(session_id, {
            "payment_status": "paid",
            "status": "completed"
        })
        await FirestoreService.update_booking(payment["booking_id"], {
            "payment_status": "paid",
            "status": "confirmed"
        })
    
    return {
        "status": status.status,
        "payment_status": status.payment_status,
        "amount": status.amount_total,
        "currency": status.currency
    }

@api_router.post("/webhook/stripe")
async def stripe_webhook(request: Request):
    body = await request.body()
    stripe_signature = request.headers.get("Stripe-Signature")
    
    stripe_checkout = StripeCheckout(
        api_key=os.environ["STRIPE_API_KEY"],
        webhook_url=""
    )
    
    webhook_response = await stripe_checkout.handle_webhook(body, stripe_signature)
    
    if webhook_response.payment_status == "paid":
        payment = await FirestoreService.get_payment_transaction(webhook_response.session_id)
        if payment and payment["payment_status"] != "paid":
            await FirestoreService.update_payment_transaction(webhook_response.session_id, {
                "payment_status": "paid",
                "status": "completed"
            })
            await FirestoreService.update_booking(payment["booking_id"], {
                "payment_status": "paid",
                "status": "confirmed"
            })
    
    return {"status": "success"}

@api_router.post("/reviews")
async def create_review(review: ReviewCreate, request: Request):
    user = await get_current_user(request)
    if user["role"] != "customer":
        raise HTTPException(status_code=403, detail="Only customers can create reviews")
    
    booking = await FirestoreService.get_booking(review.booking_id)
    if not booking or booking["customer_id"] != user["user_id"]:
        raise HTTPException(status_code=403, detail="Not authorized")
    
    await FirestoreService.create_review({
        "customer_id": user["user_id"],
        "salon_id": review.salon_id,
        "booking_id": review.booking_id,
        "rating": review.rating,
        "comment": review.comment
    })
    
    reviews = await FirestoreService.get_reviews_by_salon(review.salon_id)
    avg_rating = sum(r["rating"] for r in reviews) / len(reviews)
    await FirestoreService.update_salon_rating(review.salon_id, avg_rating, len(reviews))
    
    return {"message": "Review created successfully"}

@api_router.get("/reviews/{salon_id}")
async def get_reviews(salon_id: str):
    reviews = await FirestoreService.get_reviews_by_salon(salon_id)
    return reviews

@api_router.get("/owner/analytics")
async def get_analytics(request: Request):
    user = await get_current_user(request)
    if user["role"] != "salon_owner":
        raise HTTPException(status_code=403, detail="Only salon owners can view analytics")
    
    owner_salons = await FirestoreService.get_salons_by_owner(user["user_id"])
    salon_ids = [s["salon_id"] for s in owner_salons]
    
    bookings = await FirestoreService.get_bookings_by_salons(salon_ids)
    paid_bookings = [b for b in bookings if b.get("payment_status") == "paid"]
    
    now = datetime.now(timezone.utc)
    daily_income = sum(b["amount"] for b in paid_bookings if isinstance(b.get("created_at"), datetime) and (now - b["created_at"]).days == 0)
    weekly_income = sum(b["amount"] for b in paid_bookings if isinstance(b.get("created_at"), datetime) and (now - b["created_at"]).days <= 7)
    monthly_income = sum(b["amount"] for b in paid_bookings if isinstance(b.get("created_at"), datetime) and (now - b["created_at"]).days <= 30)
    yearly_income = sum(b["amount"] for b in paid_bookings if isinstance(b.get("created_at"), datetime) and (now - b["created_at"]).days <= 365)
    total_income = sum(b["amount"] for b in paid_bookings)
    
    return {
        "daily_income": daily_income,
        "weekly_income": weekly_income,
        "monthly_income": monthly_income,
        "yearly_income": yearly_income,
        "total_income": total_income,
        "total_bookings": len(paid_bookings)
    }

@app.on_event("startup")
async def startup_event():
    # Initialize Firebase (already done in firebase_config.py)
    logging.info(f"Using Firebase: {USE_FIREBASE}")
    
    # Create admin user if not exists (with error handling)
    admin_email = os.environ.get("ADMIN_EMAIL", "admin@orvix.com")
    admin_password = os.environ.get("ADMIN_PASSWORD", "admin123")
    
    try:
        existing = await FirestoreService.get_user_by_email(admin_email)
        if existing is None:
            hashed = hash_password(admin_password)
            await FirestoreService.create_user({
                "email": admin_email,
                "password_hash": hashed,
                "name": "Admin",
                "phone": "1234567890",
                "role": "admin"
            })
        logging.info("Admin user setup completed")
    except Exception as e:
        logging.warning(f"Firebase connection issue during startup: {e}")
        logging.info("Continuing without admin user creation - Firebase may not be properly configured")
    
    Path("/app/memory").mkdir(exist_ok=True)
    with open("/app/memory/test_credentials.md", "w") as f:
        f.write(f"# Test Credentials\n\n")
        f.write(f"## Admin Account\n")
        f.write(f"- Email: {admin_email}\n")
        f.write(f"- Password: {admin_password}\n")
        f.write(f"- Role: admin\n\n")
        f.write(f"## Test Customer\n")
        f.write(f"- Email: customer@test.com\n")
        f.write(f"- Password: customer123\n")
        f.write(f"- Role: customer\n\n")
        f.write(f"## Test Salon Owner\n")
        f.write(f"- Email: owner@test.com\n")
        f.write(f"- Password: owner123\n")
        f.write(f"- Role: salon_owner\n")

app.include_router(api_router)

app.add_middleware(
    CORSMiddleware,
    allow_credentials=True,
    allow_origins=os.environ.get('CORS_ORIGINS', '*').split(','),
    allow_methods=["*"],
    allow_headers=["*"],
)

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)
