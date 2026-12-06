import os
import time
import httpx
import hashlib
import hmac
import logging
from datetime import datetime, timedelta
from typing import Optional, List
from fastapi import APIRouter, Depends, HTTPException, status, Response, Request, Header
from pydantic import BaseModel, EmailStr, Field
from sqlalchemy.orm import Session

try:
    from slowapi import Limiter
    from slowapi.util import get_remote_address
    _HAS_SLOWAPI = True
except ImportError:
    _HAS_SLOWAPI = False

import secrets
from sqlalchemy import func
from user_agents import parse as parse_ua
from sms_provider import get_sms_provider

from db.session import get_db
from db.models import User, UserOTP, UserSession, UserSecurityState, OtpRegistrationGrant, SystemJob, FarmerProfile
from services.auth_service import (
    hash_password,
    verify_password,
    create_access_token,
    decode_access_token,
)
from core.config import settings, is_configured_admin
from services.audit import record_activity

log = logging.getLogger("krishiai.auth")


def is_secure_request(request: Request) -> bool:
    """Determine whether cookies must have the Secure attribute.

    Browsers strictly reject Secure cookies received over unencrypted HTTP (e.g. localhost,
    local development, or internal container bridges). We only set Secure when the
    request is definitively using HTTPS (direct or through x-forwarded-proto).
    """
    if settings.DEBUG:
        return False
    forwarded_proto = request.headers.get("x-forwarded-proto", "").lower()
    if forwarded_proto == "https":
        return True
    if request.url.scheme == "https":
        return True
    return False

if _HAS_SLOWAPI:
    limiter = Limiter(key_func=get_remote_address, default_limits=[])
else:
    limiter = None

def _rate_limit(spec: str):
    """Decorator that no-ops if slowapi isn't installed."""
    def wrap(fn):
        if limiter is None:
            return fn
        return limiter.limit(spec)(fn)
    return wrap


def get_trusted_hosts() -> set:
    """Derive trusted domain names from allowed origins and configuration."""
    from urllib.parse import urlparse
    trusted = {host.strip().lower() for host in settings.TRUSTED_API_HOSTS if host.strip()}
    for o in settings.ALLOWED_ORIGINS:
        if o.startswith("http"):
            parsed = urlparse(o)
            if parsed.netloc:
                trusted.add(parsed.netloc.split(":")[0].lower())
                trusted.add(parsed.netloc.lower())
    return trusted


def validate_request_origin(request: Request) -> None:
    """Validate request origin for CSRF defense on cookie-authenticated mutations.

    Rejects cross-site requests, untrusted origins, and missing-origin attacks on
    cookie-authenticated state-changing operations, while preserving legitimate
    non-browser/mobile clients using Authorization headers.
    """
    has_auth_cookies = bool(
        request.cookies.get(COOKIE_NAME) or request.cookies.get(REFRESH_COOKIE_NAME)
    )
    method = request.scope.get("method", "GET").upper() if hasattr(request, "scope") and isinstance(request.scope, dict) else "GET"
    is_mutation = method in ("POST", "PUT", "PATCH", "DELETE")

    # 1. Sec-Fetch-Site check:
    # Modern browsers send Sec-Fetch-Site on all requests. If explicitly 'cross-site'
    # on any cookie-authenticated mutation, reject immediately.
    sec_fetch_site = (request.headers.get("sec-fetch-site") or "").lower()
    if sec_fetch_site == "cross-site" and has_auth_cookies and is_mutation:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Cross-site request blocked by origin policy.",
        )

    # 2. Extract effective origin (prefer Origin header; fall back to Referer):
    origin = request.headers.get("origin")
    if not origin and request.headers.get("referer"):
        from urllib.parse import urlparse
        ref_parsed = urlparse(request.headers.get("referer"))
        if ref_parsed.scheme and ref_parsed.netloc:
            origin = f"{ref_parsed.scheme.lower()}://{ref_parsed.netloc.lower()}"

    # 3. Missing origin handling:
    if not origin:
        # Non-browser clients (e.g. mobile apps, curl) authenticating via Bearer token
        # or unauthenticated requests do not send Origin. Because they do not rely on
        # ambient browser cookies, they are not susceptible to ambient-cookie CSRF.
        if not has_auth_cookies:
            return

        # Cookie-authenticated mutations MUST NOT bypass CSRF simply by omitting Origin.
        # In production outside loopback development, an ambient-cookie mutation
        # without Origin or Referer is strictly rejected.
        if is_mutation:
            if not settings.DEBUG:
                raise HTTPException(
                    status_code=status.HTTP_403_FORBIDDEN,
                    detail="Origin or Referer header required for cookie-authenticated operations.",
                )
            return
        return

    # 4. In production (DEBUG=False), localhost / loopback origins are NEVER trusted
    is_localhost = origin.startswith("http://localhost") or origin.startswith("http://127.0.0.1")
    if is_localhost:
        if settings.DEBUG:
            return
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Untrusted request origin.")

    from urllib.parse import urlparse
    parsed = urlparse(origin)
    origin_scheme = (parsed.scheme or "").lower()
    origin_netloc = (parsed.netloc or "").lower()
    origin_host = origin_netloc.split(":")[0]

    # 5. Scheme enforcement:
    # In production outside loopback development, plain HTTP origins must NEVER be accepted
    # when only HTTPS counterparts are configured.
    if origin_scheme != "https":
        if not (settings.DEBUG and origin_host in ("localhost", "127.0.0.1")):
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Insecure HTTP origin not permitted for secure production operations.",
            )

    # 6. Host header validation:
    # If a Host header is present, it must NOT be an untrusted third-party host
    host = request.headers.get("host")
    if host:
        clean_host = host.split(":")[0].lower()
        trusted_hosts = get_trusted_hosts()
        if clean_host not in trusted_hosts:
            if not (settings.DEBUG and clean_host in ("localhost", "127.0.0.1")):
                raise HTTPException(
                    status_code=status.HTTP_403_FORBIDDEN,
                    detail="Untrusted request host header.",
                )

    # 7. Exact origin matching against allowed origins list
    if origin in settings.ALLOWED_ORIGINS:
        return

    # 8. Optional regex matching if explicitly configured
    if settings.ALLOWED_ORIGIN_REGEX:
        import re
        if re.fullmatch(settings.ALLOWED_ORIGIN_REGEX, origin):
            return

    # 9. Reverse proxy same-origin fallback:
    # Requires:
    # a. Origin scheme must be HTTPS (or loopback in dev)
    # b. Origin host must match Host header
    # c. Both must be recognized trusted project hosts
    # d. The exact HTTPS origin (f"https://{origin_netloc}") must be in settings.ALLOWED_ORIGINS
    if host and origin:
        clean_host = host.split(":")[0].lower()
        if origin_host == clean_host:
            trusted_hosts = get_trusted_hosts()
            if clean_host in trusted_hosts:
                expected_origin = f"https://{origin_netloc}"
                if expected_origin in settings.ALLOWED_ORIGINS or f"https://{clean_host}" in settings.ALLOWED_ORIGINS:
                    return

    raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Untrusted request origin.")

router = APIRouter()

COOKIE_NAME = "krishiai_session"
REFRESH_COOKIE_NAME = "krishiai_refresh_session"

# ===========================================================================
# Schemas
# ===========================================================================
class SendOtpRequest(BaseModel):
    phone_number: str = Field(..., description="10-digit phone number")

class VerifyOtpRequest(BaseModel):
    phone_number: Optional[str] = None
    otp: Optional[str] = None
    registration_token: Optional[str] = None
    name: Optional[str] = None

class UserRegister(BaseModel):
    name: Optional[str] = Field(None, max_length=100)
    email: EmailStr
    password: str = Field(..., min_length=8, max_length=128)
    phone_number: Optional[str] = Field(None, max_length=50)

class UserLogin(BaseModel):
    email: EmailStr
    password: str

class GoogleLoginRequest(BaseModel):
    credential: str

class ForgotPasswordRequest(BaseModel):
    email: EmailStr

class ResetPasswordRequest(BaseModel):
    token: str
    new_password: str = Field(..., min_length=8, max_length=128)

class UpdateMeRequest(BaseModel):
    name: Optional[str] = Field(None, min_length=1, max_length=100)
    language: Optional[str] = Field(None, pattern="^(en|hi|kn|ta|te|ml|mr|bn|pa|gu|hi_en)$")
    lat: Optional[float] = Field(None, ge=-90.0, le=90.0)
    lon: Optional[float] = Field(None, ge=-180.0, le=180.0)

class UserResponse(BaseModel):
    id: int
    name: Optional[str] = None
    email: Optional[str] = None
    phone_number: str
    role: str
    provider: str
    language: Optional[str] = "en"
    profile_image: Optional[str] = None
    created_at: datetime

    class Config:
        from_attributes = True

class LoginResponse(BaseModel):
    ok: bool = True
    user: UserResponse

class VerifyOtpResponse(BaseModel):
    registered: bool
    registration_token: Optional[str] = None
    user: Optional[UserResponse] = None

class ClaimAdminRequest(BaseModel):
    passcode: str

def parse_device_metadata(user_agent_str: Optional[str]):
    if not user_agent_str:
        return "Unknown", "Unknown", "Unknown"
    try:
        ua = parse_ua(user_agent_str)
        if ua.is_mobile:
            device_type = "Mobile"
        elif ua.is_tablet:
            device_type = "Tablet"
        elif ua.is_pc:
            device_type = "PC"
        elif ua.is_bot:
            device_type = "Bot"
        else:
            device_type = "Web"
            
        browser = ua.browser.family
        if ua.browser.version_string:
            browser = f"{browser} {ua.browser.version_string}"
            
        os_name = ua.os.family
        if ua.os.version_string:
            os_name = f"{os_name} {ua.os.version_string}"
            
        return device_type, browser, os_name
    except Exception as e:
        log.warning("Failed to parse user agent: %s", e)
        return "Unknown", "Unknown", "Unknown"


def normalize_indian_phone(phone_str: Optional[str]) -> str:
    """Normalize any Indian mobile input to canonical 10 digits starting with [6-9].
    
    Correctly handles:
    - 10 digits: "9876543210" -> "9876543210"
    - International country code: "+919876543210" or "919876543210" -> "9876543210"
    - Trunk/STD prefix: "09876543210" -> "9876543210"
    - Whitespace & dashes: "+91 98765-43210" -> "9876543210"
    """
    if not phone_str:
        return ""
    digits = "".join(filter(str.isdigit, str(phone_str).strip()))
    if len(digits) == 12 and digits.startswith("91"):
        digits = digits[2:]
    elif len(digits) == 11 and digits.startswith("0"):
        digits = digits[1:]
    return digits


def run_expired_sessions_cleanup(db: Session):
    """Cleanup sessions older than SESSION_DAYS using db-backed system_jobs scheduler."""
    now = datetime.utcnow()
    job_name = "expired_session_cleanup"
    try:
        job = db.query(SystemJob).filter(SystemJob.job_name == job_name).first()
        if not job or job.last_run_at < now - timedelta(hours=24):
            log.info("Running expired session cleanup job...")
            db.query(UserSession).filter(
                (UserSession.expires_at < now) | (UserSession.is_revoked == True)
            ).delete()
            
            if not job:
                job = SystemJob(job_name=job_name, last_run_at=now)
                db.add(job)
            else:
                job.last_run_at = now
            db.commit()
            log.info("Expired session cleanup job complete.")
    except Exception as e:
        db.rollback()
        log.error("Failed running expired session cleanup: %s", e)


def login_user_with_session(response: Response, request: Request, db: Session, user: User) -> str:
    """Creates a database session and sets short-lived access/refresh cookies."""
    user.last_login_at = datetime.utcnow()
    db.commit()

    # Create session token
    plain_session_token = secrets.token_urlsafe(32)
    hashed_session_token = hashlib.sha256(plain_session_token.encode()).hexdigest()
    expires_at = datetime.utcnow() + timedelta(days=settings.SESSION_DAYS)

    ip_address = request.client.host if request.client else None
    user_agent_str = request.headers.get("user-agent")
    
    device_type, browser, os_name = parse_device_metadata(user_agent_str)

    if settings.ENABLE_MULTI_DEVICE:
        active_sessions = db.query(UserSession).filter(
            UserSession.user_id == user.id,
            UserSession.is_revoked == False,
            UserSession.expires_at > datetime.utcnow()
        ).order_by(UserSession.created_at.asc()).all()

        if len(active_sessions) >= 3:
            # Revoke oldest sessions
            num_to_revoke = len(active_sessions) - 3 + 1
            for i in range(num_to_revoke):
                active_sessions[i].is_revoked = True
            db.commit()

    session = UserSession(
        user_id=user.id,
        session_token=hashed_session_token,
        expires_at=expires_at,
        ip_address=ip_address,
        user_agent=user_agent_str[:255] if user_agent_str else None,
        is_revoked=False,
        phone_number=user.phone_number,
        device_type=device_type,
        browser=browser,
        os=os_name
    )
    db.add(session)
    db.commit()

    run_expired_sessions_cleanup(db)

    # Access token valid for 15 minutes, containing the hashed session token and phone number
    access_token = create_access_token(
        data={"sub": str(user.id), "role": user.role, "sid": hashed_session_token, "phone": user.phone_number},
        expires_delta=timedelta(minutes=15)
    )

    # Set HTTP-only cookies with dynamic secure option (only on https) and SameSite=Lax for compatibility and protection
    secure_cookie = is_secure_request(request)
    samesite_val = "lax"

    response.set_cookie(
        key=COOKIE_NAME,
        value=access_token,
        httponly=True,
        secure=secure_cookie,
        samesite=samesite_val,
        max_age=15 * 60,  # 15 minutes
        path="/",
    )
    response.set_cookie(
        key=REFRESH_COOKIE_NAME,
        value=plain_session_token,
        httponly=True,
        secure=secure_cookie,
        samesite=samesite_val,
        max_age=settings.SESSION_DAYS * 24 * 60 * 60,  # 30 days
        path="/",
    )

    return access_token


# ===========================================================================
# Dependency: Get Current User (Session verification)
# ===========================================================================
async def get_current_user(
    request: Request,
    db: Session = Depends(get_db),
) -> User:
    """Dependency that authenticates the user using JWT in cookies or Authorization header."""
    cookie_token = request.cookies.get(COOKIE_NAME)
    token = cookie_token
    token_from_cookie = bool(cookie_token)
    if not token:
        auth_hdr = request.headers.get("authorization", "")
        if auth_hdr.lower().startswith("bearer "):
            token = auth_hdr[7:].strip()
            token_from_cookie = False

    if not token:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Session expired or not logged in. Please sign in.",
        )

    # CSRF defense: enforce origin validation for state-changing operations authenticated via ambient cookie
    if token_from_cookie and request.method in ("POST", "PUT", "PATCH", "DELETE"):
        validate_request_origin(request)

    payload = decode_access_token(token)
    if not payload or "sub" not in payload:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid session token. Please sign in again.",
        )

    try:
        user_id = int(payload["sub"])
    except ValueError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid session token payload.",
        )

    user = db.query(User).filter(User.id == user_id).first()
    if not user or not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="User account is inactive or deleted.",
        )

    # Session revocation enforcement:
    # 1. Cookie-based browser sessions strictly require an active, unrevoked session ID ('sid')
    # 2. When 'sid' is present (cookie or header), the session record must exist, be active, and not expired
    sid = payload.get("sid")
    if token_from_cookie and not sid:
        if not settings.DEBUG:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Session identifier missing from session token. Please sign in again.",
            )

    if sid:
        session_record = db.query(UserSession).filter(
            UserSession.session_token == sid,
            UserSession.is_revoked == False,
            UserSession.expires_at > datetime.utcnow()
        ).first()
        if not session_record:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Session has been revoked or has expired. Please sign in again.",
            )

        # Check if phone number has changed
        phone_mismatch = False
        if session_record.phone_number and session_record.phone_number != user.phone_number:
            phone_mismatch = True
        if "phone" in payload and payload["phone"] != user.phone_number:
            phone_mismatch = True

        if phone_mismatch:
            session_record.is_revoked = True
            db.commit()
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Phone number has changed. Please sign in again.",
            )

        # Update last active time for the session (throttled to at most once per 5 minutes)
        now_session = datetime.utcnow()
        if not session_record.last_active_at or (now_session - session_record.last_active_at) > timedelta(minutes=5):
            try:
                session_record.last_active_at = now_session
                db.commit()
            except Exception:
                db.rollback()

    # Update last_seen_at periodically (at most once every 5 minutes to avoid DB load)
    now = datetime.utcnow()
    if not user.last_seen_at or (now - user.last_seen_at) > timedelta(minutes=5):
        try:
            user.last_seen_at = now
            db.commit()
        except Exception:
            db.rollback()

    return user


def require_admin(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
) -> User:
    """Server-side authorization dependency for every owner-only endpoint."""
    if (current_user.role or "").casefold() != "admin":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Administrator access is required.",
        )
    return current_user


async def get_current_user_optional(
    request: Request,
    db: Session = Depends(get_db),
) -> Optional[User]:
    """Optional authentication dependency: returns User if authenticated, None if guest."""
    try:
        return await get_current_user(request, db)
    except HTTPException:
        return None


def require_expert_or_admin(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
) -> User:
    """Server-side authorization dependency for agricultural expert & agronomist reviews."""
    allowed_roles = {"admin", "expert", "agronomist", "kvk_scientist", "extension_officer"}
    user_role = (current_user.role or "").casefold()
    if user_role not in allowed_roles:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Expert or agronomist authorization is required to perform clinical reviews.",
        )
    return current_user


# ===========================================================================
# Routes
# ===========================================================================
@router.post("/register", response_model=UserResponse)
@_rate_limit("10/minute")
def register(request: Request, data: UserRegister, db: Session = Depends(get_db)):
    """Registers a new farmer using email + password."""
    clean_email = data.email.strip().lower()

    # Prevent public registration from reserving or claiming administrator email identities
    if is_configured_admin(clean_email):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Administrator accounts cannot be created via public registration. Please contact the platform administrator.",
        )
    
    # Check for duplicate email
    existing_user = db.query(User).filter(User.email == clean_email).first()
    if existing_user:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="An account with this email already exists. Please log in instead.",
        )

    # Generate unique phone number or use provided one
    if data.phone_number and data.phone_number.strip():
        phone_to_use = data.phone_number.strip()
        existing_phone = db.query(User).filter(User.phone_number == phone_to_use).first()
        if existing_phone:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="An account with this phone number already exists.",
            )
    else:
        # Generate a unique placeholder phone number to satisfy SQLite schema constraints
        email_hash = hashlib.md5(clean_email.encode()).hexdigest()[:15]
        placeholder_phone = f"email_{email_hash}"

        # Verify placeholder_phone is unique (extremely rare collision)
        while db.query(User).filter(User.phone_number == placeholder_phone).first():
            email_hash = hashlib.md5(f"{clean_email}{time.time()}".encode()).hexdigest()[:15]
            placeholder_phone = f"email_{email_hash}"
        phone_to_use = placeholder_phone

    try:
        user = User(
            name=data.name.strip() if (data.name and data.name.strip()) else None,
            email=clean_email,
            password_hash=hash_password(data.password),
            phone_number=phone_to_use,
            provider="email",
            role="Farmer",
            is_active=True
        )
        db.add(user)
        db.commit()
        db.refresh(user)
        log.info("User registered successfully: %d (%s)", user.id, clean_email)
        return user
    except Exception as e:
        db.rollback()
        log.error("Failed to register user: %s", e)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to create user account. Please try again.",
        )

@router.post("/send-otp")
@_rate_limit("5/minute")
def send_otp(request: Request, data: SendOtpRequest, db: Session = Depends(get_db)):
    """Generates a 6-digit OTP, hashes it, and stores it. Sends via SMS provider."""
    if not settings.ENABLE_OTP_AUTH:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="OTP authentication is currently disabled."
        )

    clean_phone = normalize_indian_phone(data.phone_number)
    import re
    fake_numbers = {
        "0000000000", "1111111111", "2222222222", "3333333333",
        "4444444444", "5555555555", "1234567890"
    }
    if not re.match(r"^[6-9]\d{9}$", clean_phone) or clean_phone in fake_numbers:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Please enter a valid Indian mobile number.",
        )

    now = datetime.utcnow()

    # Enforce UserSecurityState lockouts and limits
    sec_state = db.query(UserSecurityState).filter(UserSecurityState.phone_number == clean_phone).first()
    if not sec_state:
        sec_state = UserSecurityState(phone_number=clean_phone)
        db.add(sec_state)
        db.flush()

    if settings.ENABLE_SECURITY_LOCKS and sec_state.locked_until and now < sec_state.locked_until:
        lock_left = int((sec_state.locked_until - now).total_seconds())
        raise HTTPException(
            status_code=status.HTTP_429_TOO_MANY_REQUESTS,
            detail=f"Too many requests. Try again in {lock_left} seconds.",
            headers={"Retry-After": str(max(lock_left, 1))},
        )

    # Rate window check (3 requests per 10 minutes)
    window_start = now - timedelta(minutes=settings.OTP_RATE_WINDOW_MINUTES)
    if sec_state.last_request_at and sec_state.last_request_at < window_start:
        sec_state.request_count = 0

    if settings.ENABLE_SECURITY_LOCKS and sec_state.request_count >= settings.OTP_RATE_LIMIT:
        sec_state.locked_until = now + timedelta(minutes=15)
        sec_state.request_count = 0
        db.commit()
        raise HTTPException(
            status_code=status.HTTP_429_TOO_MANY_REQUESTS,
            detail="Too many verification-code requests. Please try again later.",
            headers={"Retry-After": str(15 * 60)},
        )

    # Enforce resend cooldown before replacing an existing code.
    existing_otp = db.query(UserOTP).filter(
        UserOTP.phone_number == clean_phone,
        UserOTP.expires_at > now,
        UserOTP.is_verified == False
    ).first()

    if existing_otp and sec_state.last_request_at:
        elapsed = (now - sec_state.last_request_at).total_seconds()
        if elapsed < settings.OTP_RESEND_SECONDS:
            resend_left = int(settings.OTP_RESEND_SECONDS - elapsed)
            raise HTTPException(
                status_code=status.HTTP_429_TOO_MANY_REQUESTS,
                detail=f"An OTP was already sent. Resend available in {resend_left} seconds.",
                headers={"Retry-After": str(max(resend_left, 1))},
            )

    # Generate the authoritative six-digit code on the server.  It is never
    # included in an API response and only its digest is persisted.
    otp_code = "".join(secrets.choice("0123456789") for _ in range(6))
    hashed_otp = hashlib.sha256(otp_code.encode()).hexdigest()
    expires_at = now + timedelta(minutes=settings.OTP_EXPIRY_MINUTES)

    db.query(UserOTP).filter(UserOTP.phone_number == clean_phone).delete()
    db.query(OtpRegistrationGrant).filter(OtpRegistrationGrant.phone_number == clean_phone).delete()

    new_otp = UserOTP(
        phone_number=clean_phone,
        hashed_otp=hashed_otp,
        expires_at=expires_at,
        attempts=0,
        is_verified=False
    )
    db.add(new_otp)

    # Update the request state in the same transaction as the pending OTP.
    sec_state.request_count += 1
    sec_state.last_request_at = now

    # Send OTP using SMS provider abstraction
    try:
        provider = get_sms_provider()
        sent_success = provider.send_otp(clean_phone, otp_code)
        if not sent_success:
            raise Exception("Provider returned False during SMS dispatch")
        record_activity(db, "auth.otp_requested", details={}, request=request)
        db.commit()
    except HTTPException:
        db.rollback()
        raise
    except Exception as e:
        # Do not leave a usable OTP or a cooldown behind when delivery failed.
        db.rollback()
        log.error("SMS dispatch failure: %s", str(e), exc_info=True)
        err_msg = str(e).lower()
        if any(kw in err_msg for kw in ["invalid", "unreachable", "exist", "reject", "number", "phone"]):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Unable to send OTP to this mobile number. Please verify the number and try again."
            )
        else:
            raise HTTPException(
                status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
                detail="OTP service is temporarily unavailable. Please try again after a few minutes."
            )

    return {
        "ok": True,
        "message": "Verification code sent successfully.",
        "resend_after": settings.OTP_RESEND_SECONDS,
    }


@router.post("/verify-otp", response_model=VerifyOtpResponse)
@_rate_limit("10/minute")
def verify_otp(
    request: Request,
    data: VerifyOtpRequest,
    response: Response,
    db: Session = Depends(get_db)
):
    """Verifies OTP or completes registration using a registration token."""
    if not settings.ENABLE_OTP_AUTH:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="OTP authentication is currently disabled."
        )

    if data.registration_token and data.name:
        payload = decode_access_token(data.registration_token)
        if not payload or payload.get("action") != "register" or "sub" not in payload:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Invalid or expired registration token. Please verify OTP again.",
            )

        phone_number = payload["sub"]
        clean_name = data.name.strip()
        if not clean_name:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Name cannot be empty.",
            )

        # A signed token alone is insufficient: it must also match the one-time
        # server record created immediately after a successful OTP verification.
        grant = db.query(OtpRegistrationGrant).filter(
            OtpRegistrationGrant.phone_number == phone_number,
            OtpRegistrationGrant.used_at.is_(None),
            OtpRegistrationGrant.expires_at > datetime.utcnow(),
        ).with_for_update().first()
        token_hash = hashlib.sha256(data.registration_token.encode()).hexdigest()
        if not grant or not hmac.compare_digest(grant.token_hash, token_hash):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="This registration step has expired. Please verify your number again.",
            )

        user = db.query(User).filter(User.phone_number == phone_number).first()
        if not user:
            user = User(
                name=clean_name,
                phone_number=phone_number,
                provider="phone_otp",
                provider_id=phone_number,
                role="Farmer",
                is_active=True
            )
            db.add(user)
            db.flush()
        else:
            user.name = clean_name
            db.flush()

        existing_prof = db.query(FarmerProfile).filter(FarmerProfile.user_id == user.id).first()
        if not existing_prof:
            try:
                db.add(FarmerProfile(
                    user_id=user.id,
                    preferred_language=user.language or "hi",
                    experience_years=0,
                    land_holding_acres=0.0,
                    land_ownership="owned",
                    has_irrigation=False,
                    has_tractor=False,
                ))
            except Exception:
                pass

        grant.used_at = datetime.utcnow()
        db.commit()
        db.refresh(user)
        log.info("New user registered via OTP: %d", user.id)

        login_user_with_session(response, request, db, user)
        return VerifyOtpResponse(registered=True, user=user)

    if not data.phone_number or not data.otp:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Phone number and OTP are required.",
        )

    clean_phone = normalize_indian_phone(data.phone_number)
    import re
    fake_numbers = {
        "0000000000", "1111111111", "2222222222", "3333333333",
        "4444444444", "5555555555", "1234567890"
    }
    if not re.match(r"^[6-9]\d{9}$", clean_phone) or clean_phone in fake_numbers:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Please enter a valid Indian mobile number.",
        )

    # Check security lockout state
    sec_state = db.query(UserSecurityState).filter(UserSecurityState.phone_number == clean_phone).first()
    if not sec_state:
        sec_state = UserSecurityState(phone_number=clean_phone)
        db.add(sec_state)
        db.flush()

    now = datetime.utcnow()
    if settings.ENABLE_SECURITY_LOCKS and sec_state.locked_until and now < sec_state.locked_until:
        lock_left = int((sec_state.locked_until - now).total_seconds())
        raise HTTPException(
            status_code=status.HTTP_429_TOO_MANY_REQUESTS,
            detail=f"Too many attempts. Try again in {lock_left} seconds.",
            headers={"Retry-After": str(max(lock_left, 1))},
        )

    otp_record = db.query(UserOTP).filter(UserOTP.phone_number == clean_phone).first()
    if not otp_record:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="No OTP requested for this phone number.",
        )

    if otp_record:
        if otp_record.is_verified:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="This OTP has already been verified.",
            )

        if now > otp_record.expires_at:
            db.delete(otp_record)
            db.commit()
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="OTP has expired. Please request a new one.",
            )

        clean_otp = data.otp.strip()
        if len(clean_otp) != 6 or not clean_otp.isdigit():
            raise HTTPException(status_code=400, detail="Enter the six-digit verification code.")

        input_hashed = hashlib.sha256(clean_otp.encode()).hexdigest()
        if not hmac.compare_digest(input_hashed, otp_record.hashed_otp):
            # Track failures against this OTP and invalidate it at the limit.
            otp_record.attempts += 1
            sec_state.failed_attempts += 1
            if otp_record.attempts >= settings.MAX_OTP_ATTEMPTS:
                db.delete(otp_record)
                db.query(OtpRegistrationGrant).filter(OtpRegistrationGrant.phone_number == clean_phone).delete()
                if settings.ENABLE_SECURITY_LOCKS:
                    sec_state.locked_until = now + timedelta(minutes=15)
                sec_state.failed_attempts = 0
                record_activity(db, "auth.otp_failed", details={"reason": "attempt_limit"}, request=request)
                db.commit()
                raise HTTPException(
                    status_code=status.HTTP_429_TOO_MANY_REQUESTS,
                    detail="Too many incorrect attempts. Please request a new code.",
                    headers={"Retry-After": str(15 * 60)},
                )
            if settings.ENABLE_SECURITY_LOCKS and sec_state.failed_attempts >= settings.MAX_OTP_ATTEMPTS:
                sec_state.locked_until = now + timedelta(minutes=15)
                sec_state.failed_attempts = 0
                record_activity(db, "auth.otp_failed", details={"reason": "attempt_limit"}, request=request)
                db.commit()
                raise HTTPException(
                    status_code=status.HTTP_429_TOO_MANY_REQUESTS,
                    detail="Too many incorrect attempts. Please request a new code.",
                    headers={"Retry-After": str(15 * 60)},
                )
            record_activity(db, "auth.otp_failed", details={"reason": "incorrect"}, request=request)
            db.commit()
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Incorrect OTP. Please try again.",
            )

        # Deletion makes the code unrecoverable and prevents replay.
        db.delete(otp_record)

    # Success! Reset failed attempts
    sec_state.failed_attempts = 0
    sec_state.locked_until = None
    record_activity(db, "auth.otp_verified", details={}, request=request)
    db.commit()

    user = db.query(User).filter(User.phone_number == clean_phone).first()
    if user:
        if not user.is_active:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Account is inactive.",
            )
        existing_prof = db.query(FarmerProfile).filter(FarmerProfile.user_id == user.id).first()
        if not existing_prof:
            try:
                db.add(FarmerProfile(
                    user_id=user.id,
                    preferred_language=user.language or "hi",
                    experience_years=0,
                    land_holding_acres=0.0,
                    land_ownership="owned",
                    has_irrigation=False,
                    has_tractor=False,
                ))
                db.commit()
            except Exception:
                db.rollback()

        login_user_with_session(response, request, db, user)
        return VerifyOtpResponse(registered=True, user=user)
    else:
        registration_token = create_access_token(
            data={"sub": clean_phone, "action": "register", "jti": secrets.token_urlsafe(24)},
            expires_delta=timedelta(minutes=5)
        )
        db.query(OtpRegistrationGrant).filter(OtpRegistrationGrant.phone_number == clean_phone).delete()
        db.add(OtpRegistrationGrant(
            phone_number=clean_phone,
            token_hash=hashlib.sha256(registration_token.encode()).hexdigest(),
            expires_at=now + timedelta(minutes=5),
        ))
        db.commit()
        return VerifyOtpResponse(registered=False, registration_token=registration_token)



@router.post("/login", response_model=LoginResponse)
@_rate_limit("10/minute")
def login(request: Request, data: UserLogin, response: Response, db: Session = Depends(get_db)):
    """Authenticates a user with email + password and sets secure session cookies."""
    clean_email = data.email.strip().lower()
    user = db.query(User).filter(User.email == clean_email).first()

    if not user or not user.password_hash or not verify_password(data.password, user.password_hash):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password.",
        )

    if not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="This account has been deactivated.",
        )

    login_user_with_session(response, request, db, user)
    return LoginResponse(user=user)


@router.post("/google", response_model=LoginResponse)
@_rate_limit("10/minute")
async def google_login(request: Request, data: GoogleLoginRequest, response: Response, db: Session = Depends(get_db)):
    """Verifies Google Sign-In credentials, creates or logs in user, and sets secure session cookies."""
    if not settings.GOOGLE_CLIENT_ID:
        log.error("Google login attempted without GOOGLE_CLIENT_ID configured")
        raise HTTPException(status_code=503, detail="Google sign-in is not configured.")
    tokeninfo_url = f"https://oauth2.googleapis.com/tokeninfo?id_token={data.credential}"
    async with httpx.AsyncClient(timeout=settings.API_TIMEOUT) as client:
        res = await client.get(tokeninfo_url)
        if not res.is_success:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid Google OAuth credential token.",
            )
        info = res.json()

    valid_issuers = {"https://accounts.google.com", "accounts.google.com"}
    email_verified = str(info.get("email_verified", "")).lower() == "true"
    if (
        "sub" not in info
        or "email" not in info
        or info.get("aud") != settings.GOOGLE_CLIENT_ID
        or info.get("iss") not in valid_issuers
        or not email_verified
    ):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Google token validation failed.",
        )

    google_id = info["sub"]
    email = info["email"].strip().lower()
    name = info.get("name", "").strip()
    picture = info.get("picture")

    user = db.query(User).filter(User.provider == "google", User.provider_id == google_id).first()

    if not user:
        existing_user = db.query(User).filter(User.email == email).first()
        if existing_user:
            # Pre-account-takeover defense:
            # 1. Any account with a password hash that has NOT been verified (whether provider is "email", None, or other)
            #    must be rejected to prevent an attacker's unverified password from remaining active.
            has_password = bool(existing_user.password_hash)
            is_verified = bool(getattr(existing_user, "email_verified", False))

            if has_password and not is_verified:
                log.warning("Rejected Google OAuth linking to unverified password account: %s (provider=%s)", email, existing_user.provider)
                raise HTTPException(
                    status_code=status.HTTP_409_CONFLICT,
                    detail="An unverified password-based account already exists for this email address. Please sign in with your password to verify your account.",
                )

            if (existing_user.provider == "email" or existing_user.provider is None) and not is_verified:
                log.warning("Rejected Google OAuth linking to unverified email/none account: %s", email)
                raise HTTPException(
                    status_code=status.HTTP_409_CONFLICT,
                    detail="An unverified password-based account already exists for this email address. Please sign in with your password to verify your account.",
                )

            # Conflicting external provider with differing credentials
            if existing_user.provider not in ("email", "google", None) and not is_verified:
                log.warning("Rejected Google OAuth linking to unverified account with provider %s: %s", existing_user.provider, email)
                raise HTTPException(
                    status_code=status.HTTP_409_CONFLICT,
                    detail="An unverified account with another login method already exists for this email address.",
                )

            # If already a Google account but provider_id differs (conflicting Google identity)
            if existing_user.provider == "google" and existing_user.provider_id and existing_user.provider_id != google_id:
                log.warning("Rejected Google OAuth linking: conflicting Google identity for %s", email)
                raise HTTPException(
                    status_code=status.HTTP_409_CONFLICT,
                    detail="This email address is already associated with a different Google account.",
                )

            # Safe linking: account was already verified
            existing_user.provider = "google"
            existing_user.provider_id = google_id
            existing_user.email_verified = True
            if picture:
                existing_user.profile_image = picture
            db.commit()
            user = existing_user
            log.info("Linked Google account to verified user: %d (%s)", user.id, email)
        else:
            google_hash = google_id[:15]
            placeholder_phone = f"google_{google_hash}"
            while db.query(User).filter(User.phone_number == placeholder_phone).first():
                google_hash = hashlib.md5(f"{google_id}{time.time()}".encode()).hexdigest()[:15]
                placeholder_phone = f"google_{google_hash}"

            user = User(
                name=name,
                email=email,
                phone_number=placeholder_phone,
                provider="google",
                provider_id=google_id,
                profile_image=picture,
                role="Farmer",
                email_verified=True,
                is_active=True
            )
            db.add(user)
            db.commit()
            db.refresh(user)
            log.info("Registered new user via Google: %d (%s)", user.id, email)

    if not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="This account has been deactivated.",
        )

    login_user_with_session(response, request, db, user)
    return LoginResponse(user=user)


@router.post("/refresh-session")
def refresh_session(request: Request, response: Response, db: Session = Depends(get_db)):
    """Validates refresh cookie and returns a new access token, updating cookies."""
    validate_request_origin(request)
    refresh_token = request.cookies.get(REFRESH_COOKIE_NAME)
    if not refresh_token:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="No refresh token cookie found. Please sign in.",
        )

    secure_cookie = is_secure_request(request)
    samesite_val = "lax"

    hashed_token = hashlib.sha256(refresh_token.encode()).hexdigest()
    session_record = db.query(UserSession).filter(
        UserSession.session_token == hashed_token,
        UserSession.is_revoked == False,
        UserSession.expires_at > datetime.utcnow()
    ).first()

    if not session_record:
        response.delete_cookie(COOKIE_NAME, secure=secure_cookie, samesite=samesite_val)
        response.delete_cookie(REFRESH_COOKIE_NAME, secure=secure_cookie, samesite=samesite_val)
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Session is invalid, expired, or revoked. Please sign in again.",
        )

    user = db.query(User).filter(User.id == session_record.user_id).first()
    if not user or not user.is_active:
        response.delete_cookie(COOKIE_NAME, secure=secure_cookie, samesite=samesite_val)
        response.delete_cookie(REFRESH_COOKIE_NAME, secure=secure_cookie, samesite=samesite_val)
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="User account is inactive or not found.",
        )

    # Invalidate session if phone number changed
    if session_record.phone_number and session_record.phone_number != user.phone_number:
        session_record.is_revoked = True
        db.commit()
        response.delete_cookie(COOKIE_NAME, secure=secure_cookie, samesite=samesite_val)
        response.delete_cookie(REFRESH_COOKIE_NAME, secure=secure_cookie, samesite=samesite_val)
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Phone number has changed. Please sign in again.",
        )

    # Parse User-Agent using user-agents and save to session
    ip_address = request.client.host if request.client else None
    user_agent_str = request.headers.get("user-agent")
    device_type, browser, os_name = parse_device_metadata(user_agent_str)

    session_record.ip_address = ip_address
    session_record.user_agent = user_agent_str[:255] if user_agent_str else None
    session_record.device_type = device_type
    session_record.browser = browser
    session_record.os = os_name
    session_record.last_active_at = datetime.utcnow()
    db.commit()

    if settings.ENABLE_MULTI_DEVICE:
        active_sessions = db.query(UserSession).filter(
            UserSession.user_id == user.id,
            UserSession.is_revoked == False,
            UserSession.expires_at > datetime.utcnow()
        ).order_by(UserSession.created_at.asc()).all()

        if len(active_sessions) > 3:
            num_to_revoke = len(active_sessions) - 3
            for i in range(num_to_revoke):
                active_sessions[i].is_revoked = True
            db.commit()

    run_expired_sessions_cleanup(db)

    new_access_token = create_access_token(
        data={"sub": str(user.id), "role": user.role, "sid": hashed_token, "phone": user.phone_number},
        expires_delta=timedelta(minutes=15)
    )

    response.set_cookie(
        key=COOKIE_NAME,
        value=new_access_token,
        httponly=True,
        secure=secure_cookie,
        samesite=samesite_val,
        max_age=15 * 60,
        path="/",
    )

    return {"ok": True}


@router.post("/logout")
def logout(request: Request, response: Response, db: Session = Depends(get_db)):
    """Clears session cookies and revokes session in the database."""
    validate_request_origin(request)
    refresh_token = request.cookies.get(REFRESH_COOKIE_NAME)
    if refresh_token:
        hashed_token = hashlib.sha256(refresh_token.encode()).hexdigest()
        session_record = db.query(UserSession).filter(UserSession.session_token == hashed_token).first()
        if session_record:
            session_record.is_revoked = True
            db.commit()

    secure_cookie = is_secure_request(request)
    samesite_val = "lax"

    response.delete_cookie(
        key=COOKIE_NAME,
        secure=secure_cookie,
        samesite=samesite_val,
        path="/",
    )
    response.delete_cookie(
        key=REFRESH_COOKIE_NAME,
        secure=secure_cookie,
        samesite=samesite_val,
        path="/",
    )
    return {"ok": True, "message": "Logged out successfully"}


@router.get("/me", response_model=UserResponse)
def get_me(user: User = Depends(get_current_user)):
    """Returns the currently logged-in user profile information."""
    return user

@router.patch("/me", response_model=UserResponse)
def update_me(
    payload: UpdateMeRequest,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Persist farmer language preference and core profile updates."""
    if payload.name is not None:
        user.name = payload.name.strip()
    if payload.language is not None:
        user.language = payload.language
        profile = db.query(FarmerProfile).filter(FarmerProfile.user_id == user.id).first()
        if profile:
            profile.preferred_language = payload.language
    if payload.lat is not None:
        user.lat = payload.lat
    if payload.lon is not None:
        user.lon = payload.lon
    
    db.commit()
    db.refresh(user)
    return user

@router.post("/forgot-password")
@_rate_limit("5/minute")
def forgot_password(request: Request, data: ForgotPasswordRequest, db: Session = Depends(get_db)):
    """Avoid user enumeration without leaking reset tokens to application logs."""
    clean_email = data.email.strip().lower()
    user = db.query(User).filter(User.email == clean_email).first()
    
    if not user or user.provider != "email":
        # Security best-practice: return generic success message to prevent user enumeration
        return {"ok": True, "delivery_available": False}

    # An email delivery provider is not configured in this project. Issuing a
    # token that cannot be delivered would create a fake success path, and
    # logging it would expose an account-recovery credential.
    log.warning("Password-reset delivery is not configured")
    return {"ok": True, "delivery_available": False}

@router.post("/reset-password")
@_rate_limit("5/minute")
def reset_password(request: Request, data: ResetPasswordRequest, db: Session = Depends(get_db)):
    """Validates the reset token and updates the user's password."""
    payload = decode_access_token(data.token)
    if not payload or payload.get("action") != "reset_password" or "sub" not in payload:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="The password reset link is invalid or has expired. Please request a new one.",
        )

    try:
        user_id = int(payload["sub"])
    except ValueError:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="The password reset link has an invalid payload.",
        )
    user = db.query(User).filter(User.id == user_id).first()
    if not user or not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Account is no longer active.",
        )

    if user.provider != "email":
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Accounts registered via OAuth cannot change passwords.",
        )

    try:
        user.password_hash = hash_password(data.new_password)
        db.commit()
        log.info("Password updated successfully for user ID: %d", user.id)
        return {"ok": True, "message": "Password reset successfully. You can now log in."}
    except Exception as e:
        db.rollback()
        log.error("Failed to reset password: %s", e)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to update password. Please try again.",
        )


@router.post("/claim-admin")
def claim_admin(
    data: ClaimAdminRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Informational endpoint replacing the deprecated self-service claim-admin backdoor.

    Self-service administrator privilege elevation is permanently disabled.
    Administrator roles must be provisioned directly by the platform administrator.
    """
    record_activity(
        db,
        "auth.claim_admin_rejected",
        details={"user_id": current_user.id, "reason": "self_service_claim_disabled"},
    )
    raise HTTPException(
        status_code=status.HTTP_403_FORBIDDEN,
        detail="Self-service administrator privilege elevation is disabled. Administrator roles must be provisioned directly by the platform administrator.",
    )
