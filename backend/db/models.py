"""SQLAlchemy ORM models.

Mirrors the schema defined in Blueprint Phase 12:
    users, crops, farmer_fields, disease_detections, chat_interactions
"""
from datetime import datetime

try:
    from sqlalchemy import (
        Column, Integer, String, Float, Text, DateTime, Date, ForeignKey, Boolean, LargeBinary, UniqueConstraint,
    )
    from sqlalchemy.orm import relationship
except ImportError:
    # SQLAlchemy optional; module importable so schema tools can still run.
    Column = Integer = String = Float = Text = DateTime = Date = ForeignKey = Boolean = LargeBinary = UniqueConstraint = None  # type: ignore
    relationship = lambda *a, **k: None  # type: ignore

from db.session import Base
# Register private Mandi tables in the same metadata for startup and migrations.
if Column is not None:
    from db.mandi_preferences import MandiWatch, MandiInboxNotification, MandiNotificationPreference


if Column is not None:

    class User(Base):  # type: ignore[misc]
        __tablename__ = "users"
        id = Column(Integer, primary_key=True, index=True)
        phone_number = Column(String(50), unique=True, nullable=False, index=True)
        name = Column(String(100))
        email = Column(String(255), unique=True, index=True, nullable=True)
        email_verified = Column(Boolean, default=False)
        password_hash = Column(String(255), nullable=True)
        provider = Column(String(50), default="email")
        provider_id = Column(String(255), unique=True, index=True, nullable=True)
        profile_image = Column(Text, nullable=True)
        role = Column(String(50), default="Farmer")
        is_active = Column(Boolean, default=True)
        language = Column(String(10), default="en")
        lat = Column(Float)
        lon = Column(Float)
        created_at = Column(DateTime, default=datetime.utcnow)
        updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
        last_login_at = Column(DateTime, nullable=True)
        last_seen_at = Column(DateTime, nullable=True)

        fields = relationship("FarmerField", back_populates="user")
        farms = relationship("Farm", back_populates="user")


    class Crop(Base):  # type: ignore[misc]
        __tablename__ = "crops"
        id = Column(Integer, primary_key=True, index=True)
        name = Column(String(100), unique=True, nullable=False)
        scientific_name = Column(String(255))
        description = Column(Text)


    class FarmerField(Base):  # type: ignore[misc]
        __tablename__ = "farmer_fields"
        id = Column(Integer, primary_key=True, index=True)
        user_id = Column(Integer, ForeignKey("users.id"))
        field_name = Column(String(255))
        polygon_geojson = Column(Text)  # store GeoJSON string for MVP
        crop_id = Column(Integer, ForeignKey("crops.id"))
        sowing_date = Column(Date)
        soil_type = Column(String(50))
        acreage = Column(Float, nullable=True)
        current_crop = Column(String(100), nullable=True)
        irrigation_type = Column(String(100), nullable=True)
        farm_id = Column(Integer, ForeignKey("farms.id"), nullable=True, index=True)
        area_unit = Column(String(20), default="acre")
        location_text = Column(String(255), nullable=True)
        water_source = Column(String(100), nullable=True)
        crop_variety = Column(String(100), nullable=True)
        season = Column(String(50), nullable=True)
        previous_crop = Column(String(100), nullable=True)
        expected_harvest = Column(Date, nullable=True)
        notes = Column(Text, nullable=True)

        user = relationship("User", back_populates="fields")
        crop = relationship("Crop")
        farm = relationship("Farm", back_populates="fields")
        crop_cycles = relationship("FieldCrop", back_populates="field", cascade="all, delete-orphan")
        activities = relationship("FarmActivity", back_populates="field", cascade="all, delete-orphan")


    class Farm(Base):  # type: ignore[misc]
        """A farmer-owned farm. Fields are the operational unit below it."""
        __tablename__ = "farms"
        id = Column(Integer, primary_key=True, index=True)
        user_id = Column(Integer, ForeignKey("users.id"), nullable=False, index=True)
        name = Column(String(150), nullable=False)
        location_text = Column(String(255), nullable=True)
        village_name = Column(String(100), nullable=True)
        district_name = Column(String(100), nullable=True)
        state_name = Column(String(100), nullable=True)
        notes = Column(Text, nullable=True)
        created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
        updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)

        user = relationship("User", back_populates="farms")
        fields = relationship("FarmerField", back_populates="farm")


    class FieldCrop(Base):  # type: ignore[misc]
        """A crop cycle belonging to one field; preserves rotation history."""
        __tablename__ = "field_crops"
        id = Column(Integer, primary_key=True, index=True)
        user_id = Column(Integer, ForeignKey("users.id"), nullable=False, index=True)
        field_id = Column(Integer, ForeignKey("farmer_fields.id"), nullable=False, index=True)
        crop_name = Column(String(100), nullable=False)
        variety = Column(String(100), nullable=True)
        season = Column(String(50), nullable=True)
        sowing_date = Column(Date, nullable=True)
        expected_harvest = Column(Date, nullable=True)
        stage_override = Column(String(80), nullable=True)
        is_current = Column(Boolean, default=True, nullable=False, index=True)
        notes = Column(Text, nullable=True)
        created_at = Column(DateTime, default=datetime.utcnow, nullable=False)

        field = relationship("FarmerField", back_populates="crop_cycles")


    class FarmActivity(Base):  # type: ignore[misc]
        """Persistent ledger entry. Amount is a cost or income only when supplied."""
        __tablename__ = "farm_activities"
        id = Column(Integer, primary_key=True, index=True)
        user_id = Column(Integer, ForeignKey("users.id"), nullable=False, index=True)
        field_id = Column(Integer, ForeignKey("farmer_fields.id"), nullable=True, index=True)
        crop_cycle_id = Column(Integer, ForeignKey("field_crops.id"), nullable=True, index=True)
        activity_date = Column(Date, nullable=False, index=True)
        activity_type = Column(String(50), nullable=False, index=True)
        title = Column(String(255), nullable=False)
        category = Column(String(30), nullable=False, default="activity")
        amount = Column(Float, nullable=True)
        quantity = Column(Float, nullable=True)
        unit = Column(String(30), nullable=True)
        labour_count = Column(Integer, nullable=True)
        notes = Column(Text, nullable=True)
        created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
        updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)

        field = relationship("FarmerField", back_populates="activities")


    class DiseaseDetection(Base):  # type: ignore[misc]
        __tablename__ = "disease_detections"
        id = Column(Integer, primary_key=True, index=True)
        user_id = Column(Integer, ForeignKey("users.id"))
        field_id = Column(Integer, ForeignKey("farmer_fields.id"))
        image_url = Column(Text, nullable=False)
        detected_disease = Column(String(255))
        crop_name = Column(String(100), nullable=True)
        confidence = Column(Float)
        remedy_suggested = Column(Text)
        detected_at = Column(DateTime, default=datetime.utcnow)


    class ChatInteraction(Base):  # type: ignore[misc]
        __tablename__ = "chat_interactions"
        id = Column(Integer, primary_key=True, index=True)
        user_id = Column(Integer, ForeignKey("users.id"))
        query_text = Column(Text)
        query_audio_url = Column(Text)
        response_text = Column(Text)
        response_audio_url = Column(Text)
        language = Column(String(10))
        interacted_at = Column(DateTime, default=datetime.utcnow)

    class WorkerJob(Base):  # type: ignore[misc]
        __tablename__ = "worker_jobs"
        id = Column(Integer, primary_key=True, index=True)
        work_type = Column(String(100), nullable=False)
        location = Column(String(255), nullable=False)
        workers_needed = Column(Integer, nullable=False)
        wage = Column(String(100))
        contact_number = Column(String(20), nullable=False)
        created_at = Column(DateTime, default=datetime.utcnow)

    class Review(Base):  # type: ignore[misc]
        __tablename__ = "reviews"
        id = Column(String(50), primary_key=True, index=True)
        name = Column(String(100), nullable=False)
        location = Column(String(255), nullable=False)
        crop = Column(String(100), nullable=False)
        text = Column(Text, nullable=False)
        stars = Column(Integer, default=5)
        status = Column(String(50), default="pending")
        created_at = Column(String(50))
        updated_at = Column(String(50))

    class FarmerProfile(Base):
        __tablename__ = "farmer_profiles"
        id = Column(Integer, primary_key=True, index=True)
        user_id = Column(Integer, ForeignKey("users.id"), unique=True, index=True)
        village_name = Column(String(100), index=True)
        block_name = Column(String(100))
        district_name = Column(String(100), index=True)
        state_name = Column(String(100), index=True)
        experience_years = Column(Integer, default=0)
        primary_crop = Column(String(100))
        land_holding_acres = Column(Float, default=0.0)
        has_irrigation = Column(Boolean, default=False)
        has_tractor = Column(Boolean, default=False)
        pin_code = Column(String(10), nullable=True)
        gps_lat = Column(Float, nullable=True)
        gps_lon = Column(Float, nullable=True)
        land_ownership = Column(String(50), nullable=True)  # owned, leased, both
        equipment_list = Column(Text, nullable=True)  # comma-separated list
        preferred_language = Column(String(10), nullable=True)
        created_at = Column(DateTime, default=datetime.utcnow)
        updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

        user = relationship("User")

    class ActivityLog(Base):
        __tablename__ = "activity_logs"
        id = Column(Integer, primary_key=True, index=True)
        user_id = Column(Integer, ForeignKey("users.id"), index=True)
        activity_type = Column(String(100), index=True)
        details = Column(Text)
        ip_address = Column(String(50))
        device_info = Column(String(255))
        logged_at = Column(DateTime, default=datetime.utcnow, index=True)

    class SiteContent(Base):
        """A published, locale-specific override for public site copy."""
        __tablename__ = "site_content"
        id = Column(Integer, primary_key=True, index=True)
        locale = Column(String(10), nullable=False, index=True)
        content_key = Column(String(255), nullable=False, unique=True, index=True)
        value = Column(Text, nullable=False)
        is_published = Column(Boolean, default=True, nullable=False, index=True)
        updated_by = Column(Integer, ForeignKey("users.id"), nullable=False)
        created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
        updated_at = Column(DateTime, default=datetime.utcnow, nullable=False, onupdate=datetime.utcnow)

    class MediaAsset(Base):
        """Owner-uploaded media stored durably with the application database."""
        __tablename__ = "media_assets"
        id = Column(Integer, primary_key=True, index=True)
        filename = Column(String(255), nullable=False)
        content_type = Column(String(100), nullable=False)
        data = Column(LargeBinary, nullable=False)
        size_bytes = Column(Integer, nullable=False)
        is_published = Column(Boolean, default=True, nullable=False, index=True)
        uploaded_by = Column(Integer, ForeignKey("users.id"), nullable=False)
        created_at = Column(DateTime, default=datetime.utcnow, nullable=False, index=True)

    class Notification(Base):
        __tablename__ = "notifications"
        id = Column(Integer, primary_key=True, index=True)
        user_id = Column(Integer, ForeignKey("users.id"), index=True)
        title = Column(String(255))
        message = Column(Text)
        is_read = Column(Boolean, default=False, index=True)
        category = Column(String(50), index=True)
        created_at = Column(DateTime, default=datetime.utcnow, index=True)

    class SavedArticle(Base):
        __tablename__ = "saved_articles"
        id = Column(Integer, primary_key=True, index=True)
        user_id = Column(Integer, ForeignKey("users.id"), index=True)
        article_slug = Column(String(255), index=True)
        article_title = Column(String(255))
        saved_at = Column(DateTime, default=datetime.utcnow, index=True)

    class Feedback(Base):
        __tablename__ = "feedback"
        id = Column(Integer, primary_key=True, index=True)
        user_id = Column(Integer, ForeignKey("users.id"), index=True, nullable=True)
        name = Column(String(100))
        email = Column(String(255))
        rating = Column(Integer)
        category = Column(String(50), index=True)
        comment = Column(Text, nullable=False)
        created_at = Column(DateTime, default=datetime.utcnow, index=True)

    class FarmerFeedback(Base):  # type: ignore[misc]
        """Farmer-first reviews, suggestions, ideas, and issue reports.

        Supports voice-first submissions, guided selections, quick reviews,
        private audio storage, moderation status, and public showcase.
        """
        __tablename__ = "farmer_feedback"

        id = Column(String(36), primary_key=True, index=True)
        feedback_ref = Column(String(20), unique=True, nullable=False, index=True)
        feedback_type = Column(String(50), nullable=False, index=True)  # positive, improvement, issue, idea, help, quick_review
        category = Column(String(50), nullable=False, index=True)       # mandi, weather, disease, marketplace, workers, schemes, general
        quick_rating = Column(String(20), nullable=True, index=True)    # helpful, neutral, unhelpful
        guided_option = Column(String(120), nullable=True)              # specific pre-selected suggestion tag
        content_text = Column(Text, nullable=True)                      # farmer text note or audio transcript

        # Audio storage
        has_audio = Column(Boolean, default=False, nullable=False)
        audio_data = Column(LargeBinary, nullable=True)                 # private audio recording bytes
        audio_mimetype = Column(String(50), nullable=True)              # e.g. audio/webm, audio/mp4, audio/wav
        audio_duration_seconds = Column(Integer, nullable=True)

        # Image attachment (optional photo)
        has_image = Column(Boolean, default=False, nullable=False)
        image_data = Column(LargeBinary, nullable=True)
        image_mimetype = Column(String(50), nullable=True)

        # Context & Language
        language = Column(String(10), default="en", nullable=False, index=True)
        source_page = Column(String(255), nullable=True)

        # User & Identity
        user_id = Column(Integer, ForeignKey("users.id"), nullable=True, index=True)
        is_anonymous = Column(Boolean, default=True, nullable=False)
        contact_consent = Column(Boolean, default=False, nullable=False)
        contact_info = Column(String(100), nullable=True)

        # Review & Administration
        status = Column(String(30), default="received", nullable=False, index=True)  # received, under_review, planned, completed, declined
        priority = Column(String(20), default="normal", nullable=False, index=True)  # low, normal, high, urgent
        internal_notes = Column(Text, nullable=True)
        assigned_to = Column(String(100), nullable=True)
        is_spam = Column(Boolean, default=False, nullable=False, index=True)

        # Trust & Public Showcase ("You Suggested, We Improved")
        is_public_showcase = Column(Boolean, default=False, nullable=False, index=True)
        public_improvement_summary = Column(Text, nullable=True)

        created_at = Column(DateTime, default=datetime.utcnow, nullable=False, index=True)
        updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)


    class UserOTP(Base):  # type: ignore[misc]
        __tablename__ = "user_otps"
        id = Column(Integer, primary_key=True, index=True)
        phone_number = Column(String(50), nullable=False, index=True)
        hashed_otp = Column(String(255), nullable=False)
        created_at = Column(DateTime, default=datetime.utcnow)
        expires_at = Column(DateTime, nullable=False)
        attempts = Column(Integer, default=0)
        is_verified = Column(Boolean, default=False)


    class OtpRegistrationGrant(Base):  # type: ignore[misc]
        """Single-use handoff between OTP verification and profile completion."""
        __tablename__ = "otp_registration_grants"
        id = Column(Integer, primary_key=True, index=True)
        phone_number = Column(String(50), unique=True, nullable=False, index=True)
        token_hash = Column(String(64), nullable=False)
        expires_at = Column(DateTime, nullable=False)
        used_at = Column(DateTime, nullable=True)
        created_at = Column(DateTime, default=datetime.utcnow)


    class UserSession(Base):  # type: ignore[misc]
        __tablename__ = "user_sessions"
        id = Column(Integer, primary_key=True, index=True)
        user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
        session_token = Column(String(255), unique=True, nullable=False, index=True)
        created_at = Column(DateTime, default=datetime.utcnow)
        expires_at = Column(DateTime, nullable=False)
        last_active_at = Column(DateTime, default=datetime.utcnow)
        ip_address = Column(String(100), nullable=True)
        user_agent = Column(String(255), nullable=True)
        is_revoked = Column(Boolean, default=False)
        phone_number = Column(String(50), nullable=True)
        device_type = Column(String(50), nullable=True)
        browser = Column(String(50), nullable=True)
        os = Column(String(50), nullable=True)

        user = relationship("User")


    class UserSecurityState(Base):  # type: ignore[misc]
        __tablename__ = "user_security_state"
        id = Column(Integer, primary_key=True, index=True)
        phone_number = Column(String(50), unique=True, nullable=False, index=True)
        failed_attempts = Column(Integer, default=0)
        locked_until = Column(DateTime, nullable=True)
        request_count = Column(Integer, default=0)
        last_request_at = Column(DateTime, nullable=True)
        updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)


    class SystemJob(Base):  # type: ignore[misc]
        __tablename__ = "system_jobs"
        job_name = Column(String(100), primary_key=True, index=True)
        last_run_at = Column(DateTime, nullable=False)


    class SoilTest(Base):  # type: ignore[misc]
        """Soil test record for a specific field."""
        __tablename__ = "soil_tests"
        id = Column(Integer, primary_key=True, index=True)
        user_id = Column(Integer, ForeignKey("users.id"), nullable=False, index=True)
        field_id = Column(Integer, ForeignKey("farmer_fields.id"), nullable=True, index=True)
        test_date = Column(Date, nullable=False, index=True)
        lab_name = Column(String(150), nullable=True)
        soil_type = Column(String(100), nullable=True)
        soil_ph = Column(Float, nullable=True)  # 0.0-14.0
        nitrogen_kg_ha = Column(Float, nullable=True)  # kg/ha
        phosphorus_kg_ha = Column(Float, nullable=True)  # kg/ha
        potassium_kg_ha = Column(Float, nullable=True)  # kg/ha
        organic_carbon_pct = Column(Float, nullable=True)  # %
        ec_ds_m = Column(Float, nullable=True)  # electrical conductivity dS/m
        is_verified = Column(Boolean, default=False)  # lab-verified vs farmer-estimated
        notes = Column(Text, nullable=True)
        created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
        updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)


    class Recommendation(Base):  # type: ignore[misc]
        """AI-generated farming recommendation for a specific farmer."""
        __tablename__ = "recommendations"
        id = Column(Integer, primary_key=True, index=True)
        user_id = Column(Integer, ForeignKey("users.id"), nullable=False, index=True)
        field_id = Column(Integer, ForeignKey("farmer_fields.id"), nullable=True, index=True)
        title = Column(String(255), nullable=False)
        explanation = Column(Text, nullable=False)
        crop_name = Column(String(100), nullable=True)
        reason = Column(Text, nullable=True)
        data_used = Column(Text, nullable=True)  # JSON string of data points used
        recommended_action = Column(Text, nullable=False)
        date_window = Column(String(100), nullable=True)  # e.g. "15-20 Nov 2026"
        confidence = Column(String(50), nullable=True)  # e.g. "High", "Moderate"
        source = Column(String(255), nullable=True)  # e.g. "ICAR guidelines"
        category = Column(String(50), nullable=False, index=True)  # irrigation, fertilizer, pest, disease, harvest, next_season
        status = Column(String(30), default="pending", nullable=False, index=True)  # pending, completed, not_applicable, postponed
        status_updated_at = Column(DateTime, nullable=True)
        created_at = Column(DateTime, default=datetime.utcnow, nullable=False, index=True)


    class FarmTask(Base):  # type: ignore[misc]
        """Farm task and work planner item."""
        __tablename__ = "farm_tasks"
        id = Column(Integer, primary_key=True, index=True)
        user_id = Column(Integer, ForeignKey("users.id"), nullable=False, index=True)
        field_id = Column(Integer, ForeignKey("farmer_fields.id"), nullable=True, index=True)
        title = Column(String(255), nullable=False)
        description = Column(Text, nullable=True)
        category = Column(String(50), default="general", nullable=False, index=True)  # irrigation, fertilizer, pesticide, soil_test, harvest, scouting, buyer_followup, general
        priority = Column(String(20), default="medium", nullable=False)  # low, medium, high, urgent
        status = Column(String(30), default="pending", nullable=False, index=True)  # pending, completed, skipped
        due_date = Column(Date, nullable=False, index=True)
        completed_at = Column(DateTime, nullable=True)
        is_ai_recommended = Column(Boolean, default=False)
        created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
        updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)


    class MarketplaceListing(Base):  # type: ignore[misc]
        """Agricultural marketplace listing for finding harvest buyers or input sellers."""
        __tablename__ = "marketplace_listings"
        id = Column(Integer, primary_key=True, index=True)
        user_id = Column(Integer, ForeignKey("users.id"), nullable=True, index=True)
        listing_type = Column(String(20), nullable=False, index=True)  # "buy" (buyer requirement), "sell" (input seller or farmer selling produce)
        category = Column(String(50), nullable=False, index=True)  # produce, seeds, fertilizer, equipment, wholesale, institutional
        crop_or_item = Column(String(120), nullable=False, index=True)  # e.g. "Wheat", "Mushroom", "Tomato", "Paddy", "Organic Compost"
        variety = Column(String(100), nullable=True)
        quantity = Column(Float, nullable=True)
        quantity_unit = Column(String(50), default="Quintal", nullable=True)  # Quintal, Ton, Kg, Bags, Units
        price = Column(Float, nullable=True)
        price_unit = Column(String(50), default="per Quintal", nullable=True)  # per Quintal, per Kg, per Bag
        organization_name = Column(String(200), nullable=False)  # e.g. "Bhopal Agro Processors", "Malwa Kisan FPO"
        contact_person = Column(String(120), nullable=True)
        contact_phone = Column(String(30), nullable=True)
        district = Column(String(100), nullable=False, index=True)
        state = Column(String(100), nullable=False, index=True)
        pincode = Column(String(10), nullable=True)
        verification_status = Column(String(50), default="verified", nullable=False)  # verified, fpo_certified, registered
        delivery_terms = Column(String(150), nullable=True)  # "Farm Gate Pickup", "Mandi Delivery", "Direct Dispatch"
        notes = Column(Text, nullable=True)
        is_active = Column(Boolean, default=True, nullable=False, index=True)
        is_archived = Column(Boolean, default=False, nullable=False, index=True)
        archive_reason = Column(Text, nullable=True)
        verification_category = Column(String(50), default="unverified", nullable=False, index=True)
        created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
        updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)


    class EquipmentCatalog(Base):  # type: ignore[misc]
        """Reference technical specifications for farm machinery & implements from official FMTTI / manufacturer test data."""
        __tablename__ = "equipment_catalog"
        id = Column(Integer, primary_key=True, index=True)
        manufacturer = Column(String(150), nullable=False)
        brand = Column(String(100), nullable=False, index=True)
        model_name = Column(String(150), nullable=False, index=True)
        category = Column(String(50), nullable=False, index=True)  # tractors, harvesters, rotavators, seed_drills, cultivators, ploughs, sprayers, threshers, agricultural_trailers, irrigation_equipment, other_implements
        subcategory = Column(String(100), nullable=True)
        hp_rating = Column(Float, nullable=True, index=True)
        working_width_mm = Column(Float, nullable=True)
        capacity = Column(String(100), nullable=True)
        fuel_type = Column(String(50), nullable=True)
        pto_hp = Column(Float, nullable=True)
        pto_rpm = Column(Integer, nullable=True)
        lifting_capacity_kg = Column(Float, nullable=True)
        weight_kg = Column(Float, nullable=True)
        compatible_tractor_hp = Column(String(50), nullable=True)
        specifications_json = Column(Text, nullable=True)  # JSON dictionary of detailed technical specs
        description = Column(Text, nullable=True)
        official_source_url = Column(String(500), nullable=True)
        source_verification_date = Column(Date, nullable=True)
        image_url = Column(String(500), nullable=True)
        indicative_price = Column(Float, nullable=True)  # Verified product price from supplier, if available
        supplier_name = Column(String(100), nullable=True)  # e.g., "MachinePoint", "OEM Direct"
        provenance_source = Column(String(255), nullable=False)  # e.g., "CFMTTI Budni Test Report No. T-1244/2021"
        provenance_license = Column(String(255), nullable=False)  # e.g., "National Data Sharing & Accessibility Policy (NDSAP) - Public Domain"
        is_verified = Column(Boolean, default=True, nullable=False)
        is_reference_only = Column(Boolean, default=True, nullable=False)  # Explicitly flag reference-only specs
        is_active = Column(Boolean, default=True, nullable=False, index=True)
        created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
        updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)


    class EquipmentListing(Base):  # type: ignore[misc]
        """Actual farm equipment actively offered for rent or sale by a farmer, owner, or authorized custom hiring center."""
        __tablename__ = "equipment_listings"
        id = Column(Integer, primary_key=True, index=True)
        user_id = Column(Integer, ForeignKey("users.id"), nullable=True, index=True)
        catalog_id = Column(Integer, ForeignKey("equipment_catalog.id"), nullable=True, index=True)
        listing_type = Column(String(20), nullable=False, index=True)  # "rent" or "sale"
        title = Column(String(255), nullable=False)
        brand = Column(String(100), nullable=False, index=True)
        model_name = Column(String(150), nullable=False)
        category = Column(String(50), nullable=False, index=True)
        hp_rating = Column(Float, nullable=True)
        condition = Column(String(50), default="good", nullable=False)  # new, excellent, good, fair
        year_of_manufacture = Column(Integer, nullable=True)
        operating_hours = Column(Float, nullable=True)
        price = Column(Float, nullable=False)
        price_unit = Column(String(50), nullable=False)  # "per hour", "per day", "per acre", "total price"
        security_deposit = Column(Float, nullable=True)
        includes_operator = Column(Boolean, default=False, nullable=False)
        owner_name = Column(String(150), nullable=False)
        owner_phone = Column(String(30), nullable=True)
        owner_consent_shared = Column(Boolean, default=True, nullable=False)
        state = Column(String(100), nullable=False, index=True)
        district = Column(String(100), nullable=False, index=True)
        tehsil_or_block = Column(String(100), nullable=True)
        village = Column(String(150), nullable=True)
        pincode = Column(String(10), nullable=True)
        availability_status = Column(String(50), default="contact_provider", nullable=False, index=True)  # available, booked, under_maintenance, sold, inactive, contact_provider
        availability_confirmed = Column(Boolean, default=False, nullable=False)
        availability_label = Column(String(120), default="Contact Provider for Availability", nullable=True)
        provider_type = Column(String(60), nullable=True)  # chc, fpo, cooperative, authorized_dealer, individual_owner, govt_directory
        source_name = Column(String(255), nullable=True)
        source_url = Column(String(500), nullable=True)
        verification_category = Column(String(50), default="unverified", nullable=False, index=True)
        is_archived = Column(Boolean, default=False, nullable=False, index=True)
        archive_reason = Column(Text, nullable=True)
        image_url = Column(String(500), nullable=True)
        images_json = Column(Text, nullable=True)
        notes = Column(Text, nullable=True)
        created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
        updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)


    class ProduceListing(Base):  # type: ignore[misc]
        """Actual agricultural harvest produce actively offered for sale by verified farmers or FPOs."""
        __tablename__ = "produce_listings"
        id = Column(Integer, primary_key=True, index=True)
        user_id = Column(Integer, ForeignKey("users.id"), nullable=True, index=True)
        crop_name = Column(String(120), nullable=False, index=True)
        variety = Column(String(100), nullable=True, index=True)
        category = Column(String(50), default="cereal", nullable=False, index=True)  # cereal, pulse, oilseed, vegetable, fruit, cash_crop
        quantity = Column(Float, nullable=False)
        quantity_unit = Column(String(50), default="Quintal", nullable=False)
        asking_price = Column(Float, nullable=False)
        price_unit = Column(String(50), default="per Quintal", nullable=False)
        is_negotiable = Column(Boolean, default=True, nullable=False)
        harvest_date = Column(Date, nullable=True)
        expected_dispatch_date = Column(Date, nullable=True)
        grade_or_quality = Column(String(100), default="Grade A FAQ", nullable=False)
        moisture_pct = Column(Float, nullable=True)
        farmer_name = Column(String(150), nullable=False)
        farmer_phone = Column(String(30), nullable=True)
        contact_consent_verified = Column(Boolean, default=True, nullable=False)
        state = Column(String(100), nullable=False, index=True)
        district = Column(String(100), nullable=False, index=True)
        mandi_nearby = Column(String(120), nullable=True)
        delivery_option = Column(String(100), default="Farm Gate Pickup", nullable=False)  # Farm Gate Pickup, Mandi Delivery, Direct Dispatch
        village_or_tehsil = Column(String(150), nullable=True)
        photo_urls = Column(Text, nullable=True)  # JSON-encoded array or comma-separated image URLs
        last_confirmation_date = Column(Date, nullable=True)  # Seller confirmation of stock and price
        source_origin = Column(String(100), default="kisaanbuddy_farmer", nullable=False)  # kisaanbuddy_farmer, fpo_partner, external_partner
        availability_status = Column(String(50), default="available", nullable=False, index=True)  # available, under_negotiation, sold_out, inactive, flagged
        verification_status = Column(String(50), default="verified", nullable=False)  # verified, fpo_member, self_declared
        verification_category = Column(String(50), default="unverified", nullable=False, index=True)
        is_archived = Column(Boolean, default=False, nullable=False, index=True)
        archive_reason = Column(Text, nullable=True)
        notes = Column(Text, nullable=True)
        created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
        updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)


    class MarketPriceRecord(Base):  # type: ignore[misc]
        """Benchmark market price observation from AGMARKNET / data.gov.in. Used strictly as market context."""
        __tablename__ = "market_price_records"
        id = Column(Integer, primary_key=True, index=True)
        commodity = Column(String(100), nullable=False, index=True)
        variety = Column(String(100), nullable=True)
        state = Column(String(100), nullable=False, index=True)
        district = Column(String(100), nullable=False, index=True)
        market_center = Column(String(150), nullable=False, index=True)
        arrival_date = Column(Date, nullable=False, index=True)
        arrival_quantity = Column(Float, nullable=True)
        arrival_unit = Column(String(50), default="Tonnes", nullable=True)
        min_price = Column(Float, nullable=False)
        max_price = Column(Float, nullable=False)
        modal_price = Column(Float, nullable=False)
        source_name = Column(String(255), default="AGMARKNET / Directorate of Marketing & Inspection", nullable=False)
        source_url = Column(String(500), nullable=True)
        data_retrieval_timestamp = Column(DateTime, default=datetime.utcnow, nullable=False)
        created_at = Column(DateTime, default=datetime.utcnow, nullable=False)


    class BuyerRequirement(Base):  # type: ignore[misc]
        """Dedicated buyer requirement for agricultural produce from processors, millers, wholesalers, and exporters."""
        __tablename__ = "buyer_requirements"
        id = Column(Integer, primary_key=True, index=True)
        user_id = Column(Integer, ForeignKey("users.id"), nullable=True, index=True)
        commodity = Column(String(120), nullable=False, index=True)
        variety = Column(String(100), nullable=True)
        required_quantity = Column(Float, nullable=False)
        quantity_unit = Column(String(50), default="Quintal", nullable=False)
        buyer_name = Column(String(150), nullable=False)
        buyer_type = Column(String(50), default="Wholesale Trader", nullable=False)  # Food Processor, Mill Owner, Exporter, FPO Aggregator, Wholesale Trader
        buyer_location = Column(String(150), nullable=False)
        state = Column(String(100), nullable=False, index=True)
        district = Column(String(100), nullable=False, index=True)
        delivery_destination = Column(String(200), nullable=True)
        expected_price_min = Column(Float, nullable=True)
        expected_price_max = Column(Float, nullable=True)
        expected_price = Column(Float, nullable=True)
        price_unit = Column(String(50), default="per Quintal", nullable=False)
        quality_requirements = Column(Text, nullable=True)  # e.g., "Moisture < 12%, Foreign matter < 1%, FAQ Grade"
        offer_expiry_date = Column(Date, nullable=False, index=True)
        verification_status = Column(String(50), default="verified", nullable=False)  # verified, enterprise_partner, fpo_certified, self_declared
        source = Column(String(150), default="KisaanBuddy verified buyer requirement", nullable=False)
        original_offer_url = Column(String(500), nullable=True)
        contact_person = Column(String(120), nullable=True)
        contact_phone = Column(String(30), nullable=True)
        contact_consent_verified = Column(Boolean, default=True, nullable=False)
        status = Column(String(30), default="active", nullable=False, index=True)  # active, expired, fulfilled, cancelled
        verification_category = Column(String(50), default="unverified", nullable=False, index=True)
        is_archived = Column(Boolean, default=False, nullable=False, index=True)
        archive_reason = Column(Text, nullable=True)
        created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
        updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)


    class GovernmentProcurement(Base):  # type: ignore[misc]
        """Official government procurement centre information, seasons, and MSP benchmarks."""
        __tablename__ = "government_procurements"
        id = Column(Integer, primary_key=True, index=True)
        crop_name = Column(String(120), nullable=False, index=True)
        variety = Column(String(100), nullable=True)
        procurement_season = Column(String(100), nullable=False, index=True)  # e.g., "Rabi Marketing Season (RMS) 2026-27"
        msp_rate = Column(Float, nullable=False)  # Minimum Support Price per quintal
        price_unit = Column(String(50), default="per Quintal", nullable=False)
        state = Column(String(100), nullable=False, index=True)
        district = Column(String(100), nullable=False, index=True)
        procurement_center = Column(String(200), nullable=False, index=True)
        nodal_agency = Column(String(150), nullable=False)  # FCI, NAFED, State Civil Supplies Corporation, HAFED
        faq_specifications = Column(Text, nullable=True)  # Fair Average Quality parameters
        registration_requirements = Column(Text, nullable=True)  # Khasra land verification, Aadhaar-linked DBT account
        start_date = Column(Date, nullable=True)
        end_date = Column(Date, nullable=True)
        status = Column(String(30), default="active", nullable=False, index=True)  # active, upcoming, closed
        official_portal_url = Column(String(500), nullable=False)
        source_name = Column(String(255), default="Food Corporation of India / State Civil Supplies", nullable=False)
        source_url = Column(String(500), nullable=True)
        last_updated_at = Column(DateTime, default=datetime.utcnow, nullable=False)
        disclaimer = Column(Text, nullable=True)


    class TradeInquiry(Base):  # type: ignore[misc]
        """User quotation or expression of interest on a produce listing or buyer requirement."""
        __tablename__ = "trade_inquiries"
        id = Column(Integer, primary_key=True, index=True)
        listing_type = Column(String(30), nullable=False, index=True)  # "produce_listing" or "buyer_requirement"
        listing_id = Column(Integer, nullable=False, index=True)
        sender_user_id = Column(Integer, ForeignKey("users.id"), nullable=True, index=True)
        sender_name = Column(String(120), nullable=False)
        sender_phone = Column(String(30), nullable=False)
        sender_type = Column(String(50), default="farmer", nullable=False)  # farmer, buyer, fpo, trader
        proposed_quantity = Column(Float, nullable=True)
        quantity_unit = Column(String(50), default="Quintal", nullable=True)
        proposed_price = Column(Float, nullable=True)
        price_unit = Column(String(50), default="per Quintal", nullable=True)
        message = Column(Text, nullable=True)
        inquiry_type = Column(String(50), default="quotation", nullable=True)  # quotation, callback, general_inquiry
        preferred_callback_time = Column(String(100), nullable=True)
        status = Column(String(30), default="submitted", nullable=False, index=True)  # submitted, in_discussion, accepted, rejected, closed
        created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
        updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)


    class ListingReport(Base):  # type: ignore[misc]
        """Audit report for misleading, fraudulent, or inaccurate listings."""
        __tablename__ = "listing_reports"
        id = Column(Integer, primary_key=True, index=True)
        target_type = Column(String(50), nullable=False, index=True)  # "produce_listing", "buyer_requirement", "market_price"
        target_id = Column(Integer, nullable=False, index=True)
        reporter_user_id = Column(Integer, ForeignKey("users.id"), nullable=True)
        reporter_name = Column(String(120), nullable=True)
        reporter_phone = Column(String(30), nullable=True)
        reason = Column(String(100), nullable=False)  # misleading_price, fake_stock, unreachable_contact, fraudulent, duplicate, other
        details = Column(Text, nullable=True)
        status = Column(String(30), default="pending_review", nullable=False, index=True)  # pending_review, investigated, dismissed, action_taken
        admin_notes = Column(Text, nullable=True)
        created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
        resolved_at = Column(DateTime, nullable=True)


    class ImportSource(Base):  # type: ignore[misc]
        """Registered external agricultural data sources with licensing, permissions, and update status."""
        __tablename__ = "import_sources"
        id = Column(Integer, primary_key=True, index=True)
        source_name = Column(String(200), nullable=False)
        source_slug = Column(String(100), unique=True, nullable=False, index=True)
        source_type = Column(String(50), nullable=False)  # government_portal, open_data_api, manufacturer_spec, csv_dataset, ondc_feed
        base_url = Column(String(500), nullable=True)
        auth_type = Column(String(50), default="none", nullable=False)
        commercial_reuse_terms = Column(Text, nullable=True)
        update_frequency = Column(String(50), default="monthly", nullable=False)
        last_imported_at = Column(DateTime, nullable=True)
        records_count = Column(Integer, default=0, nullable=False)
        is_active = Column(Boolean, default=True, nullable=False)


    class ImportJob(Base):  # type: ignore[misc]
        """Execution audit for data import runs from external sources."""
        __tablename__ = "import_jobs"
        id = Column(Integer, primary_key=True, index=True)
        source_slug = Column(String(100), nullable=False, index=True)
        target_type = Column(String(50), nullable=False)  # equipment_catalog, market_prices, produce_reference
        status = Column(String(30), default="pending", nullable=False, index=True)  # pending, running, completed, failed
        records_read = Column(Integer, default=0)
        records_inserted = Column(Integer, default=0)
        records_updated = Column(Integer, default=0)
        records_skipped = Column(Integer, default=0)
        error_summary = Column(Text, nullable=True)
        started_at = Column(DateTime, default=datetime.utcnow, nullable=False)
        completed_at = Column(DateTime, nullable=True)


    class ImportLog(Base):  # type: ignore[misc]
        """Detailed audit log entry for failed, skipped, or warning records during an import job."""
        __tablename__ = "import_logs"
        id = Column(Integer, primary_key=True, index=True)
        job_id = Column(Integer, ForeignKey("import_jobs.id"), nullable=False, index=True)
        log_level = Column(String(20), default="INFO", nullable=False)  # INFO, WARNING, ERROR
        record_identifier = Column(String(255), nullable=True)
        message = Column(Text, nullable=False)
        timestamp = Column(DateTime, default=datetime.utcnow, nullable=False)


    # ==================================================================    # KISAANBUDDY WORKERS CONNECT — AGRICULTURAL LABOUR MARKETPLACE MODELS
    # ==================================================================
    class WorkerCategory(Base):  # type: ignore[misc]
        """Searchable and admin-extensible agricultural worker categories."""
        __tablename__ = "worker_categories"
        id = Column(Integer, primary_key=True, index=True)
        slug = Column(String(100), unique=True, nullable=False, index=True)
        name = Column(String(150), nullable=False)
        description = Column(Text, nullable=True)
        icon = Column(String(100), nullable=True)
        is_active = Column(Boolean, default=True, nullable=False)
        created_by_admin_id = Column(Integer, ForeignKey("users.id"), nullable=True)
        created_at = Column(DateTime, default=datetime.utcnow, nullable=False)


    class WorkerProfile(Base):  # type: ignore[misc]
        """Verified agricultural worker, labour group, or contractor profile."""
        __tablename__ = "worker_profiles"
        id = Column(Integer, primary_key=True, index=True)
        user_id = Column(Integer, ForeignKey("users.id"), nullable=True, index=True)
        name = Column(String(150), nullable=False)
        phone_number = Column(String(30), nullable=False, index=True)  # stored securely
        masked_phone = Column(String(30), nullable=False)  # e.g., +91 98XXX-XX123
        worker_type = Column(String(50), default="individual", nullable=False, index=True)  # individual, group, contractor
        group_size = Column(Integer, default=1, nullable=False)
        state = Column(String(100), nullable=False, index=True)
        district = Column(String(100), nullable=False, index=True)
        village = Column(String(150), nullable=True, index=True)
        lat = Column(Float, nullable=True)
        lon = Column(Float, nullable=True)
        max_travel_km = Column(Float, default=25.0, nullable=False)
        wage_expectation = Column(Float, nullable=False, index=True)
        wage_unit = Column(String(30), default="per_day", nullable=False)  # per_day, per_hour, per_acre, per_task
        preferred_work_types = Column(Text, nullable=False)  # JSON-encoded array of category slugs
        languages_spoken = Column(Text, nullable=True)  # JSON-encoded array
        bio_or_experience = Column(Text, nullable=True)
        photo_url = Column(Text, nullable=True)
        verification_status = Column(String(50), default="phone_verified", nullable=False, index=True)  # pending, phone_verified, fpo_endorsed, contractor_verified
        consent_share_phone = Column(Boolean, default=False, nullable=False)
        consent_terms = Column(Boolean, default=True, nullable=False)
        is_available = Column(Boolean, default=True, nullable=False, index=True)
        last_confirmed_at = Column(DateTime, default=datetime.utcnow, nullable=False, index=True)
        availability_expires_at = Column(DateTime, nullable=False, index=True)
        is_active = Column(Boolean, default=True, nullable=False, index=True)
        deleted_at = Column(DateTime, nullable=True)  # DPDP-compliant account deletion
        created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
        updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)


    class WorkerSkill(Base):  # type: ignore[misc]
        """Specific skills and years of experience associated with a worker profile."""
        __tablename__ = "worker_skills"
        id = Column(Integer, primary_key=True, index=True)
        worker_id = Column(Integer, ForeignKey("worker_profiles.id"), nullable=False, index=True)
        category_slug = Column(String(100), nullable=False, index=True)
        skill_name = Column(String(150), nullable=False)
        experience_years = Column(Float, default=1.0, nullable=False)
        skill_level = Column(String(50), default="intermediate", nullable=False)  # beginner, intermediate, skilled, master_operator
        certification_or_notes = Column(Text, nullable=True)
        created_at = Column(DateTime, default=datetime.utcnow, nullable=False)


    class WorkerAvailabilityRecord(Base):  # type: ignore[misc]
        """Availability confirmation history and TTL expiry audit."""
        __tablename__ = "worker_availability_records"
        id = Column(Integer, primary_key=True, index=True)
        worker_id = Column(Integer, ForeignKey("worker_profiles.id"), nullable=False, index=True)
        is_available = Column(Boolean, default=True, nullable=False)
        available_from = Column(Date, nullable=True)
        available_to = Column(Date, nullable=True)
        confirmation_channel = Column(String(50), default="web_app", nullable=False)  # web_app, sms_otp, phone_call, admin
        confirmed_at = Column(DateTime, default=datetime.utcnow, nullable=False)
        expires_at = Column(DateTime, nullable=False)
        notes = Column(Text, nullable=True)


    class LabourJobPost(Base):  # type: ignore[misc]
        """Detailed farm labour requirement posted by farmers or agricultural businesses."""
        __tablename__ = "labour_job_posts"
        id = Column(Integer, primary_key=True, index=True)
        job_code = Column(String(50), unique=True, nullable=False, index=True)
        farmer_user_id = Column(Integer, ForeignKey("users.id"), nullable=True, index=True)
        job_title = Column(String(200), nullable=False)
        category_slug = Column(String(100), nullable=False, index=True)
        work_type_detail = Column(Text, nullable=True)
        state = Column(String(100), nullable=False, index=True)
        district = Column(String(100), nullable=False, index=True)
        village = Column(String(150), nullable=True, index=True)
        address_text = Column(String(255), nullable=True)
        lat = Column(Float, nullable=True)
        lon = Column(Float, nullable=True)
        workers_needed = Column(Integer, default=1, nullable=False)
        required_skills = Column(Text, nullable=True)  # JSON-encoded array
        start_date = Column(Date, nullable=False, index=True)
        duration_days = Column(Integer, default=1, nullable=False)
        working_hours_desc = Column(String(100), nullable=True)  # e.g., "7:00 AM - 2:00 PM (7 hours)"
        wage_amount = Column(Float, nullable=False)
        wage_unit = Column(String(30), default="per_day", nullable=False)
        payment_terms = Column(String(100), default="Daily Cash on Site", nullable=False)
        transport_info = Column(String(150), default="Worker to arrange own transport", nullable=False)
        accommodation_info = Column(String(150), default="No accommodation provided", nullable=False)
        application_deadline = Column(Date, nullable=True)
        additional_instructions = Column(Text, nullable=True)
        contact_name = Column(String(150), nullable=False)
        contact_phone = Column(String(30), nullable=False)
        masked_contact_phone = Column(String(30), nullable=False)
        status = Column(String(30), default="open", nullable=False, index=True)  # open, filled, expired, cancelled
        created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
        updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)


    class LabourJobApplication(Base):  # type: ignore[misc]
        """Job application submitted by an agricultural worker or labour group."""
        __tablename__ = "labour_job_applications"
        id = Column(Integer, primary_key=True, index=True)
        job_id = Column(Integer, ForeignKey("labour_job_posts.id"), nullable=False, index=True)
        worker_id = Column(Integer, ForeignKey("worker_profiles.id"), nullable=False, index=True)
        applicant_name = Column(String(150), nullable=False)
        applicant_phone = Column(String(30), nullable=False)
        applicant_masked_phone = Column(String(30), nullable=False)
        proposed_wage = Column(Float, nullable=True)
        wage_unit = Column(String(30), default="per_day", nullable=False)
        group_members_count = Column(Integer, default=1, nullable=False)
        message = Column(Text, nullable=True)
        status = Column(String(30), default="applied", nullable=False, index=True)  # applied, shortlisted, accepted, rejected, withdrawn
        created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
        updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)


    class LabourContractor(Base):  # type: ignore[misc]
        """Labour contractor or agricultural machinery/crew provider."""
        __tablename__ = "labour_contractors"
        id = Column(Integer, primary_key=True, index=True)
        worker_profile_id = Column(Integer, ForeignKey("worker_profiles.id"), nullable=False, index=True)
        enterprise_name = Column(String(200), nullable=False)
        crew_capacity = Column(Integer, default=10, nullable=False)
        machinery_available = Column(Text, nullable=True)  # JSON-encoded array
        operational_districts = Column(Text, nullable=False)  # JSON-encoded array
        registration_license_no = Column(String(100), nullable=True)
        contact_person = Column(String(150), nullable=False)
        contact_phone = Column(String(30), nullable=False)
        masked_phone = Column(String(30), nullable=False)
        verification_status = Column(String(50), default="contractor_verified", nullable=False)
        created_at = Column(DateTime, default=datetime.utcnow, nullable=False)


    class WageBenchmark(Base):  # type: ignore[misc]
        """Official Labour Bureau & MGNREGA reported agricultural wage benchmarks."""
        __tablename__ = "wage_benchmarks"
        id = Column(Integer, primary_key=True, index=True)
        state = Column(String(100), nullable=False, index=True)
        activity_slug = Column(String(100), nullable=False, index=True)
        activity_label = Column(String(150), nullable=False)
        reported_wage_male = Column(Float, nullable=True)
        reported_wage_female = Column(Float, nullable=True)
        reported_wage_average = Column(Float, nullable=False)
        wage_unit = Column(String(30), default="per_day", nullable=False)
        survey_month = Column(String(30), nullable=False)
        survey_year = Column(Integer, nullable=False)
        source_name = Column(String(255), nullable=False)
        source_url = Column(String(500), nullable=True)
        legal_disclaimer = Column(Text, nullable=False)
        last_updated_date = Column(Date, nullable=False)
        created_at = Column(DateTime, default=datetime.utcnow, nullable=False)


    class WorkerVerificationRecord(Base):  # type: ignore[misc]
        """Audit log for phone OTP and institutional endorsements of workers."""
        __tablename__ = "worker_verification_records"
        id = Column(Integer, primary_key=True, index=True)
        worker_id = Column(Integer, ForeignKey("worker_profiles.id"), nullable=False, index=True)
        verification_type = Column(String(50), nullable=False)  # phone_otp, fpo_attestation, contractor_license
        verification_channel = Column(String(50), default="sms_otp", nullable=False)
        status = Column(String(30), default="verified", nullable=False)
        reference_token = Column(String(100), nullable=True)
        verified_at = Column(DateTime, default=datetime.utcnow, nullable=False)
        notes = Column(Text, nullable=True)


    class LabourContactRequest(Base):  # type: ignore[misc]
        """Consent-based contact request workflow shielding worker phone numbers."""
        __tablename__ = "labour_contact_requests"
        id = Column(Integer, primary_key=True, index=True)
        worker_id = Column(Integer, ForeignKey("worker_profiles.id"), nullable=False, index=True)
        job_id = Column(Integer, ForeignKey("labour_job_posts.id"), nullable=True, index=True)
        requester_user_id = Column(Integer, ForeignKey("users.id"), nullable=True, index=True)
        requester_name = Column(String(150), nullable=False)
        requester_phone = Column(String(30), nullable=False)
        purpose = Column(String(100), default="hiring_inquiry", nullable=False)
        farm_location = Column(String(200), nullable=True)
        work_dates = Column(String(100), nullable=True)
        message = Column(Text, nullable=True)
        status = Column(String(30), default="pending", nullable=False, index=True)  # pending, approved, rejected, expired
        approved_phone_revealed = Column(Boolean, default=False, nullable=False)
        expires_at = Column(DateTime, nullable=False)
        resolved_at = Column(DateTime, nullable=True)
        created_at = Column(DateTime, default=datetime.utcnow, nullable=False)


    class LabourReviewAndReport(Base):  # type: ignore[misc]
        """User feedback, moderation flags, and spam/fraud reports for agricultural labour."""
        __tablename__ = "labour_reviews_and_reports"
        id = Column(Integer, primary_key=True, index=True)
        target_type = Column(String(50), nullable=False, index=True)  # worker, job_post, contractor, farmer
        target_id = Column(Integer, nullable=False, index=True)
        entry_type = Column(String(30), default="report", nullable=False)  # review, report
        reporter_user_id = Column(Integer, ForeignKey("users.id"), nullable=True)
        reporter_name = Column(String(150), nullable=True)
        reporter_phone = Column(String(30), nullable=True)
        reason = Column(String(100), nullable=False)  # fake_profile, spam, non_payment, unreachable, abusive_conduct, wage_dispute, other
        rating = Column(Integer, nullable=True)  # 1 to 5 for reviews
        details = Column(Text, nullable=True)
        status = Column(String(30), default="pending_review", nullable=False, index=True)  # pending_review, investigated, dismissed, action_taken
        admin_notes = Column(Text, nullable=True)
        created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
        resolved_at = Column(DateTime, nullable=True)


    class LabourAuditTrail(Base):  # type: ignore[misc]
        """Immutable security and moderation audit trail for labour events."""
        __tablename__ = "labour_audit_trail"
        id = Column(Integer, primary_key=True, index=True)
        event_type = Column(String(80), nullable=False, index=True)
        target_type = Column(String(50), nullable=False)
        target_id = Column(Integer, nullable=True)
        actor_role = Column(String(50), default="user", nullable=False)
        actor_identifier = Column(String(100), nullable=True)
        description = Column(Text, nullable=False)
        metadata_json = Column(Text, nullable=True)
        ip_address = Column(String(60), nullable=True)
        created_at = Column(DateTime, default=datetime.utcnow, nullable=False)


    class Scheme(Base):  # type: ignore[misc]
        """Structured official government scheme record."""
        __tablename__ = "schemes"
        id = Column(Integer, primary_key=True, index=True)
        scheme_id = Column(String(100), unique=True, nullable=False, index=True)  # slug identifier, e.g. pm-kisan
        name = Column(String(255), nullable=False)
        short_name = Column(String(100), nullable=True)
        jurisdiction = Column(String(20), nullable=False, default="Central")  # Central or State
        state = Column(String(100), nullable=False, default="All", index=True)  # "All" or state name (e.g. "Bihar", "Karnataka")
        department = Column(String(255), nullable=True)
        category = Column(String(100), nullable=False, index=True)  # income_support, crop_insurance, credit, irrigation, machinery, inputs_subsidies, organic, post_harvest, livestock, women_empowerment, other
        overview = Column(Text, nullable=False)
        benefits_summary = Column(Text, nullable=False)
        benefits_details = Column(Text, nullable=True)  # JSON or detailed text
        eligibility_criteria_text = Column(Text, nullable=False)
        eligibility_rules_json = Column(Text, nullable=False, default="{}")  # Structured rule definition
        required_documents_json = Column(Text, nullable=False, default="[]")  # List of official documents required
        application_steps_json = Column(Text, nullable=False, default="[]")  # Step-by-step application instructions
        source_url = Column(String(500), nullable=False)
        application_url = Column(String(500), nullable=True)
        application_window_status = Column(String(50), nullable=False, default="Open All Year")  # "open", "upcoming", "closed", "open_all_year", "unconfirmed"
        application_window_start = Column(Date, nullable=True)
        application_deadline = Column(Date, nullable=True)
        deadline_text = Column(String(100), nullable=True)  # e.g., "31 July 2026 (Kharif)"
        helpline_details = Column(Text, nullable=True)  # JSON or text with verified helpline numbers/emails
        faqs_json = Column(Text, nullable=True, default="[]")  # FAQs list
        verification_status = Column(String(50), nullable=False, default="verified_official")  # verified_official, pending_review, archived
        data_source = Column(String(255), nullable=False, default="Official Portal / Gazette")
        is_active = Column(Boolean, default=True, nullable=False, index=True)
        last_verified_at = Column(DateTime, default=datetime.utcnow, nullable=False)
        created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
        updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)


    class FarmerSchemeChecklist(Base):  # type: ignore[misc]
        """Document preparation checklist for a farmer on a specific scheme."""
        __tablename__ = "farmer_scheme_checklists"
        id = Column(Integer, primary_key=True, index=True)
        user_id = Column(Integer, ForeignKey("users.id"), nullable=False, index=True)
        scheme_id = Column(String(100), nullable=False, index=True)
        document_name = Column(String(255), nullable=False)
        document_code = Column(String(100), nullable=True)
        status = Column(String(30), nullable=False, default="pending")  # available, pending, need_help
        notes = Column(Text, nullable=True)
        created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
        updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)


    class FarmerSchemeReminder(Base):  # type: ignore[misc]
        """Reminder and follow-up tracking for scheme applications."""
        __tablename__ = "farmer_scheme_reminders"
        id = Column(Integer, primary_key=True, index=True)
        user_id = Column(Integer, ForeignKey("users.id"), nullable=False, index=True)
        scheme_id = Column(String(100), nullable=False, index=True)
        reminder_date = Column(Date, nullable=False)
        reminder_type = Column(String(50), default="application_deadline")  # application_deadline, window_open, document_ready, followup
        notes = Column(Text, nullable=True)
        is_dismissed = Column(Boolean, default=False, nullable=False)
        created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
        updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)


    class AgriculturalExpert(Base):  # type: ignore[misc]
        """Authentic agricultural expert, KVK scientist, or extension officer."""
        __tablename__ = "agricultural_experts"
        id = Column(Integer, primary_key=True, index=True)
        user_id = Column(Integer, ForeignKey("users.id"), nullable=True, index=True)
        name = Column(String(200), nullable=False)
        designation = Column(String(200), nullable=False)
        institution_name = Column(String(255), nullable=False, index=True)
        institution_type = Column(String(50), nullable=False, default="kvk")  # kvk, icar, sau, dept_agri, consultant
        qualification = Column(String(200), nullable=True)
        specialization = Column(String(255), nullable=False, index=True)  # Plant Pathology, Agronomy, Entomology, Soil Science
        state = Column(String(100), nullable=False, index=True)
        district = Column(String(100), nullable=False, index=True)
        service_area = Column(String(255), nullable=True)
        crops_supported = Column(Text, nullable=True)  # Comma-separated or JSON list
        official_phone = Column(String(50), nullable=False)
        official_email = Column(String(200), nullable=True)
        official_website = Column(String(255), nullable=True)
        contact_type = Column(String(50), nullable=False, default="official_published")  # official_published, individually_verified, registered_expert, referral_partner
        is_active = Column(Boolean, default=True, nullable=False)
        can_receive_referrals = Column(Boolean, default=False, nullable=False)
        verification_date = Column(Date, nullable=True)
        source_attribution = Column(String(255), nullable=False, default="ICAR-KVK Official Directory")
        created_at = Column(DateTime, default=datetime.utcnow, nullable=False)


    class AdvisoryCase(Base):  # type: ignore[misc]
        """Real-time farmer advisory case request for human expert review."""
        __tablename__ = "advisory_cases"
        id = Column(Integer, primary_key=True, index=True)
        case_id = Column(String(64), unique=True, index=True, nullable=False)
        user_id = Column(Integer, ForeignKey("users.id"), nullable=True, index=True)
        assigned_expert_id = Column(Integer, ForeignKey("agricultural_experts.id"), nullable=True, index=True)
        farmer_name = Column(String(150), nullable=False)
        farmer_phone = Column(String(50), nullable=False)
        farmer_phone_masked = Column(String(50), nullable=True)
        preferred_contact_method = Column(String(30), nullable=False, default="phone")  # phone, whatsapp, sms
        consent_recorded = Column(Boolean, default=True, nullable=False)
        crop_name = Column(String(100), nullable=False, index=True)
        crop_variety = Column(String(100), nullable=True)
        state = Column(String(100), nullable=False, index=True)
        district = Column(String(100), nullable=False, index=True)
        village_or_tehsil = Column(String(150), nullable=True)
        growth_stage = Column(String(100), nullable=True)
        sowing_date = Column(Date, nullable=True)
        visible_symptoms = Column(Text, nullable=True)
        symptom_duration_days = Column(Integer, nullable=True)
        affected_area_acres = Column(Float, nullable=True)
        recent_weather_conditions = Column(String(255), nullable=True)
        fertilizer_pesticide_history = Column(Text, nullable=True)
        image_url = Column(Text, nullable=True)
        ai_predicted_disease = Column(String(255), nullable=True)
        ai_confidence = Column(Float, nullable=True)
        ai_status = Column(String(50), nullable=True, default="confident")  # confident, uncertain, unknown
        ai_differentials = Column(Text, nullable=True)  # JSON string
        status = Column(String(50), nullable=False, default="pending", index=True)  # pending, queued, sent, acknowledged, accepted, farmer_contacted, resolved, failed
        priority = Column(String(20), nullable=False, default="normal")  # low, normal, urgent
        expert_notes = Column(Text, nullable=True)
        expert_recommendation = Column(Text, nullable=True)
        follow_up_date = Column(Date, nullable=True)
        # Supervised Field Pilot Provenance & Expert Review
        model_version = Column(String(100), nullable=True)
        artifact_hash = Column(String(64), nullable=True)
        image_quality_json = Column(Text, nullable=True)
        review_outcome = Column(String(50), nullable=True, index=True)
        expert_crop = Column(String(100), nullable=True)
        expert_disease = Column(String(150), nullable=True)
        expert_is_healthy = Column(Boolean, default=False, nullable=True)
        reviewed_by_id = Column(Integer, ForeignKey("users.id"), nullable=True, index=True)
        reviewer_name = Column(String(150), nullable=True)
        reviewed_at = Column(DateTime, nullable=True)
        consent_for_research = Column(Boolean, default=True, nullable=False)
        session_id = Column(String(64), nullable=True, index=True)
        dhash = Column(String(32), nullable=True, index=True)
        image_storage_path = Column(String(255), nullable=True)
        created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
        updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)
        resolved_at = Column(DateTime, nullable=True)


    class AdvisoryNotificationLog(Base):  # type: ignore[misc]
        """Audit trail of multi-channel notification dispatches to experts and farmers."""
        __tablename__ = "advisory_notification_logs"
        id = Column(Integer, primary_key=True, index=True)
        case_id = Column(Integer, ForeignKey("advisory_cases.id"), nullable=False, index=True)
        channel = Column(String(50), nullable=False)  # dashboard, sms, whatsapp, email
        recipient = Column(String(255), nullable=False)
        status = Column(String(50), nullable=False, default="queued")  # queued, sent, delivered, failed
        message_snippet = Column(Text, nullable=True)
        error_message = Column(Text, nullable=True)
        sent_at = Column(DateTime, default=datetime.utcnow, nullable=False)


    class AgriculturalKnowledgeRecord(Base):  # type: ignore[misc]
        """Unified ICAR/CIBRC agricultural knowledge record with safe treatment hierarchy."""
        __tablename__ = "agricultural_knowledge_records"
        id = Column(Integer, primary_key=True, index=True)
        crop = Column(String(100), nullable=False, index=True)
        disease_or_pest = Column(String(200), nullable=False, index=True)
        category = Column(String(50), nullable=False)  # fungal, bacterial, viral, pest, deficiency
        symptoms = Column(Text, nullable=False)
        growth_stage_applicability = Column(String(150), nullable=True)
        cultural_preventive = Column(Text, nullable=False)
        biological_organic = Column(Text, nullable=False)
        chemical_control = Column(Text, nullable=False)
        cibrc_registered_compounds = Column(Text, nullable=True)
        dosage_guidelines = Column(Text, nullable=True)
        pre_harvest_interval_days = Column(Integer, nullable=True)
        safety_instructions = Column(Text, nullable=False)
        source_institution = Column(String(255), nullable=False)  # e.g. ICAR-IARI, DPPQS/CIBRC, TNAU
        source_url = Column(String(255), nullable=True)
        last_verified_date = Column(Date, nullable=False)
        created_at = Column(DateTime, default=datetime.utcnow, nullable=False)



    class SatelliteObservationRecord(Base):  # type: ignore[misc]
        """Authentic satellite observation record linking farm boundaries with Copernicus/Landsat telemetry."""
        __tablename__ = "satellite_observation_records"
        id = Column(Integer, primary_key=True, index=True)
        farm_id = Column(Integer, ForeignKey("farms.id"), nullable=True, index=True)
        field_id = Column(Integer, ForeignKey("farmer_fields.id"), nullable=True, index=True)
        user_id = Column(Integer, ForeignKey("users.id"), nullable=True, index=True)
        polygon_geojson = Column(Text, nullable=True)
        satellite_source = Column(String(50), nullable=False, default="Sentinel-2 L2A")
        scene_id = Column(String(150), nullable=False, index=True)
        observation_date = Column(DateTime, nullable=False, index=True)
        cloud_cover_pct = Column(Float, nullable=True)
        mean_ndvi = Column(Float, nullable=True)
        min_ndvi = Column(Float, nullable=True)
        max_ndvi = Column(Float, nullable=True)
        mean_ndwi = Column(Float, nullable=True)
        mean_evi = Column(Float, nullable=True)
        valid_pixel_pct = Column(Float, nullable=True)
        spatial_variation_pct = Column(Float, nullable=True)
        health_status = Column(String(100), nullable=True)
        stress_risk = Column(String(50), nullable=True)
        processing_version = Column(String(20), default="v2.0", nullable=False)
        processing_status = Column(String(30), default="completed", nullable=False)
        asset_reference = Column(Text, nullable=True)
        raw_metrics_json = Column(Text, nullable=True)
        created_at = Column(DateTime, default=datetime.utcnow, nullable=False)

    class MandiPriceAlert(Base):  # type: ignore[misc]
        """Farmer price monitoring alert for WhatsApp and SMS delivery."""
        __tablename__ = "mandi_price_alerts"
        id = Column(Integer, primary_key=True, index=True)
        user_id = Column(Integer, ForeignKey("users.id"), nullable=True, index=True)
        farmer_name = Column(String(150), nullable=True)
        phone_number = Column(String(20), nullable=False, index=True)
        commodity = Column(String(100), nullable=False, index=True)
        variety = Column(String(100), nullable=True)
        market_center = Column(String(150), nullable=True, index=True)
        state = Column(String(100), nullable=True, index=True)
        district = Column(String(100), nullable=True)
        target_price = Column(Float, nullable=False)
        condition = Column(String(30), default="above", nullable=False)  # above, below, range, percent_change
        channel = Column(String(30), default="whatsapp", nullable=False)  # whatsapp, sms, both
        whatsapp_consent = Column(Boolean, default=False, nullable=False)
        whatsapp_consent_at = Column(DateTime, nullable=True)
        sms_consent = Column(Boolean, default=False, nullable=False)
        sms_consent_at = Column(DateTime, nullable=True)
        consent_source = Column(String(100), default="kisaanbuddy_web", nullable=False)
        is_active = Column(Boolean, default=True, nullable=False, index=True)
        last_checked_at = Column(DateTime, nullable=True)
        last_triggered_at = Column(DateTime, nullable=True)
        last_triggered_price = Column(Float, nullable=True)
        trigger_count = Column(Integer, default=0, nullable=False)
        created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
        updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)


    class MandiNotificationLog(Base):  # type: ignore[misc]
        """Delivery and audit log for price notifications sent via WhatsApp or SMS."""
        __tablename__ = "mandi_notification_logs"
        id = Column(Integer, primary_key=True, index=True)
        alert_id = Column(Integer, ForeignKey("mandi_price_alerts.id"), nullable=True, index=True)
        user_id = Column(Integer, ForeignKey("users.id"), nullable=True, index=True)
        phone_number = Column(String(20), nullable=False, index=True)
        channel = Column(String(30), nullable=False)  # whatsapp, sms
        commodity = Column(String(100), nullable=False)
        market_center = Column(String(150), nullable=True)
        triggered_price = Column(Float, nullable=False)
        target_price = Column(Float, nullable=False)
        arrival_date = Column(Date, nullable=True)
        message_body = Column(Text, nullable=False)
        provider = Column(String(50), default="whatsapp_cloud_api", nullable=False)
        provider_message_id = Column(String(150), nullable=True, index=True)
        delivery_status = Column(String(30), default="pending", nullable=False, index=True)  # pending, sent, delivered, failed
        failure_reason = Column(Text, nullable=True)
        sent_at = Column(DateTime, nullable=True)
        delivered_at = Column(DateTime, nullable=True)
        created_at = Column(DateTime, default=datetime.utcnow, nullable=False)


    class MandiSaleRecord(Base):  # type: ignore[misc]
        """Farmer-entered record of actual mandi sale transactions and ledger payment status."""
        __tablename__ = "mandi_sale_records"
        id = Column(Integer, primary_key=True, index=True)
        user_id = Column(Integer, ForeignKey("users.id"), nullable=True, index=True)
        sale_date = Column(Date, nullable=False, index=True)
        farmer_name = Column(String(150), nullable=False)
        farmer_phone = Column(String(20), nullable=True)
        mandi_name = Column(String(150), nullable=False)
        buyer_name = Column(String(150), nullable=False)
        commodity = Column(String(120), nullable=False, index=True)
        variety = Column(String(100), nullable=True)
        quantity_quintals = Column(Float, nullable=False)
        rate_per_quintal = Column(Float, nullable=False)
        gross_amount = Column(Float, nullable=False)
        weighment_charges = Column(Float, default=0.0, nullable=False)
        mandi_cess = Column(Float, default=0.0, nullable=False)
        labor_charges = Column(Float, default=0.0, nullable=False)
        transport_charges = Column(Float, default=0.0, nullable=False)
        other_deductions = Column(Float, default=0.0, nullable=False)
        total_deductions = Column(Float, default=0.0, nullable=False)
        net_amount = Column(Float, nullable=False)
        amount_received = Column(Float, default=0.0, nullable=False)
        pending_amount = Column(Float, default=0.0, nullable=False)
        payment_mode = Column(String(50), default="Bank Transfer", nullable=False)  # Cash, Bank Transfer, e-NAM Account, Cheque
        payment_status = Column(String(30), default="pending", nullable=False, index=True)  # paid, partial, pending
        receipt_image_url = Column(String(500), nullable=True)
        notes = Column(Text, nullable=True)
        created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
        updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)

    class WhatsAppUser(Base):  # type: ignore[misc]
        """WhatsApp conversation subscriber and identity mapping."""
        __tablename__ = "whatsapp_users"
        id = Column(Integer, primary_key=True, index=True)
        phone_number = Column(String(50), unique=True, nullable=False, index=True)
        user_id = Column(Integer, ForeignKey("users.id"), nullable=True, index=True)
        name = Column(String(100), nullable=True)
        language = Column(String(10), default="en", nullable=False)
        current_state = Column(String(50), default="NEW_USER", nullable=False)
        last_active_at = Column(DateTime, default=datetime.utcnow, nullable=False)
        opted_in = Column(Boolean, default=True, nullable=False)
        opted_in_at = Column(DateTime, nullable=True)
        opted_out_at = Column(DateTime, nullable=True)
        consent_source = Column(String(50), nullable=True)
        context_data_json = Column(Text, nullable=True)
        created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
        updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)

    class WhatsAppMessage(Base):  # type: ignore[misc]
        """Audit record for incoming and outgoing WhatsApp messages, cost, and delivery."""
        __tablename__ = "whatsapp_messages"
        id = Column(Integer, primary_key=True, index=True)
        message_id = Column(String(100), unique=True, index=True, nullable=True)
        phone_number = Column(String(50), index=True, nullable=False)
        direction = Column(String(20), nullable=False)  # inbound, outbound
        message_type = Column(String(50), nullable=False)  # text, interactive, image, etc.
        body = Column(Text, nullable=True)
        media_id = Column(String(100), nullable=True)
        media_url = Column(Text, nullable=True)
        category = Column(String(50), default="service", nullable=False)  # service, utility, authentication, marketing
        status = Column(String(50), default="sent", nullable=False)  # received, sent, delivered, read, failed
        is_chargeable = Column(Boolean, default=False, nullable=False)
        estimated_cost_inr = Column(Float, default=0.0, nullable=False)
        error_message = Column(Text, nullable=True)
        created_at = Column(DateTime, default=datetime.utcnow, nullable=False, index=True)

    class WhatsAppInboxJob(Base):  # type: ignore[misc]
        """Durable webhook work; ambiguous delivery is held for operator review."""
        __tablename__ = "whatsapp_inbox_jobs"
        id = Column(Integer, primary_key=True)
        message_id = Column(String(100), unique=True, nullable=False)
        phone_number = Column(String(50), index=True, nullable=False)
        payload_json = Column(Text, nullable=False)
        status = Column(String(30), default="pending", index=True, nullable=False)
        lease_token = Column(String(64), nullable=True)
        lease_until = Column(DateTime, nullable=True)
        error_code = Column(String(100), nullable=True)
        created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
        updated_at = Column(DateTime, default=datetime.utcnow, nullable=False)

    class WhatsAppSupportTicket(Base):  # type: ignore[misc]
        """Farmer escalation ticket originating from WhatsApp conversation."""
        __tablename__ = "whatsapp_support_tickets"
        id = Column(Integer, primary_key=True, index=True)
        ticket_id = Column(String(50), unique=True, index=True, nullable=False)
        phone_number = Column(String(50), index=True, nullable=False)
        farmer_name = Column(String(100), nullable=True)
        user_id = Column(Integer, ForeignKey("users.id"), nullable=True, index=True)
        query_summary = Column(Text, nullable=False)
        status = Column(String(50), default="OPEN", nullable=False)  # OPEN, ASSIGNED, IN_PROGRESS, RESOLVED
        assigned_to = Column(String(100), nullable=True)
        resolution_notes = Column(Text, nullable=True)
        created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
        resolved_at = Column(DateTime, nullable=True)

    class WhatsAppLinkToken(Base):  # type: ignore[misc]
        """Secure expiring tokens for WhatsApp -> Web direct links."""
        __tablename__ = "whatsapp_link_tokens"
        id = Column(Integer, primary_key=True, index=True)
        token = Column(String(100), unique=True, index=True, nullable=False)
        phone_number = Column(String(50), index=True, nullable=False)
        user_id = Column(Integer, ForeignKey("users.id"), nullable=True, index=True)
        action = Column(String(50), nullable=False)  # view_diagnosis, account_link, dashboard
        target_id = Column(String(100), nullable=True)
        expires_at = Column(DateTime, nullable=False)
        used = Column(Boolean, default=False, nullable=False)
        created_at = Column(DateTime, default=datetime.utcnow, nullable=False)

    class WhatsAppUnansweredQuestion(Base):  # type: ignore[misc]
        """Logs unanswered or low-confidence WhatsApp queries for admin KB improvement."""
        __tablename__ = "whatsapp_unanswered_questions"
        id = Column(Integer, primary_key=True, index=True)
        phone_number = Column(String(50), index=True, nullable=False)
        language = Column(String(10), default="en", nullable=False)
        question_text = Column(Text, nullable=False)
        reason = Column(String(100), default="no_verified_source", nullable=False)
        resolved = Column(Boolean, default=False, nullable=False, index=True)
        resolution_note = Column(Text, nullable=True)
        created_at = Column(DateTime, default=datetime.utcnow, nullable=False, index=True)

    class WhatsAppFeedback(Base):  # type: ignore[misc]
        """Farmer feedback submitted through WhatsApp."""
        __tablename__ = "whatsapp_feedback"
        id = Column(Integer, primary_key=True, index=True)
        phone_number = Column(String(50), index=True, nullable=False)
        rating = Column(Integer, nullable=True)  # 1-5 or 1/0 helpfulness
        helpful = Column(Boolean, nullable=True)
        comment = Column(Text, nullable=True)
        context_state = Column(String(50), nullable=True)
        created_at = Column(DateTime, default=datetime.utcnow, nullable=False, index=True)

    class WhatsAppTurnMetric(Base):  # type: ignore[misc]
        """Durable per-turn telemetry for WhatsApp Admin Dashboard (zero-PII)."""
        __tablename__ = "whatsapp_turn_metrics"
        id = Column(Integer, primary_key=True, index=True)
        message_id = Column(String(100), index=True, nullable=True)
        phone_hash = Column(String(32), index=True, nullable=False)
        language = Column(String(10), default="en", nullable=False, index=True)
        message_type = Column(String(30), default="text", nullable=False)
        intent = Column(String(60), nullable=True, index=True)
        handler = Column(String(60), nullable=True)
        latency_ms = Column(Float, default=0.0, nullable=False)
        ai_tokens = Column(Integer, default=0, nullable=False)
        estimated_cost_inr = Column(Float, default=0.0, nullable=False)
        success = Column(Boolean, default=True, nullable=False, index=True)
        error_code = Column(String(100), nullable=True)
        created_at = Column(DateTime, default=datetime.utcnow, nullable=False, index=True)

    class TranslationCacheEntry(Base):  # type: ignore[misc]
        """Persistent cache for machine translations using content hashes."""
        __tablename__ = "translation_cache"
        id = Column(Integer, primary_key=True, index=True)
        content_hash = Column(String(64), index=True, nullable=False)
        source_language = Column(String(20), nullable=False)
        target_language = Column(String(20), index=True, nullable=False)
        source_text = Column(Text, nullable=False)
        translated_text = Column(Text, nullable=False)
        provider = Column(String(50), default="indictrans2", nullable=False)
        hit_count = Column(Integer, default=1, nullable=False)
        created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
        updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)


    class WhatsAppConversation(Base):  # type: ignore[misc]
        """Canonical WhatsApp V2 conversation keyed by (provider, phone_number_id, normalized_phone)."""
        __tablename__ = "whatsapp_conversations"
        __table_args__ = (
            UniqueConstraint("provider", "phone_number_id", "normalized_phone", name="uq_wa_conv_identity"),
        )
        id = Column(Integer, primary_key=True, index=True)
        provider = Column(String(32), default="meta_cloud_api", nullable=False)
        phone_number_id = Column(String(64), default="default", nullable=False, index=True)
        normalized_phone = Column(String(50), nullable=False, index=True)
        user_id = Column(Integer, ForeignKey("users.id"), nullable=True, index=True)
        language = Column(String(10), default="en", nullable=False)
        state = Column(String(50), default="NEW_USER", nullable=False)
        context_json = Column(Text, default="{}", nullable=False)
        version = Column(Integer, default=1, nullable=False)
        next_inbound_seq = Column(Integer, default=1, nullable=False)
        last_completed_seq = Column(Integer, default=0, nullable=False)
        erasure_generation = Column(Integer, default=0, nullable=False)
        opted_in = Column(Boolean, default=False, nullable=False)
        session_expires_at = Column(DateTime, nullable=True)
        last_inbound_at = Column(DateTime, nullable=True)
        last_outbound_at = Column(DateTime, nullable=True)
        created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
        updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)


    class WhatsAppInboundEvent(Base):  # type: ignore[misc]
        """Durable raw + normalized inbound WhatsApp event with DB-enforced dedup."""
        __tablename__ = "whatsapp_inbound_events"
        __table_args__ = (
            UniqueConstraint("provider", "phone_number_id", "external_message_id", name="uq_wa_inbound_dedup"),
        )
        id = Column(Integer, primary_key=True, index=True)
        conversation_id = Column(Integer, ForeignKey("whatsapp_conversations.id"), nullable=False, index=True)
        provider = Column(String(32), default="meta_cloud_api", nullable=False)
        phone_number_id = Column(String(64), default="default", nullable=False)
        external_message_id = Column(String(128), nullable=False, index=True)
        normalized_phone = Column(String(50), nullable=False, index=True)
        sequence_number = Column(Integer, nullable=False)
        correlation_id = Column(String(64), nullable=False, index=True)
        message_type = Column(String(50), nullable=False)
        raw_payload_json = Column(Text, nullable=False)
        normalized_payload_json = Column(Text, nullable=False)
        erasure_generation = Column(Integer, default=0, nullable=False)
        status = Column(String(30), default="received", nullable=False, index=True)
        received_at = Column(DateTime, default=datetime.utcnow, nullable=False)


    class WhatsAppProcessingJob(Base):  # type: ignore[misc]
        """Durable conversation-turn processing job with leases, fencing tokens, retry, and DLQ."""
        __tablename__ = "whatsapp_processing_jobs"
        id = Column(Integer, primary_key=True, index=True)
        inbound_event_id = Column(Integer, ForeignKey("whatsapp_inbound_events.id"), nullable=False, unique=True)
        conversation_id = Column(Integer, ForeignKey("whatsapp_conversations.id"), nullable=False, index=True)
        sequence_number = Column(Integer, nullable=False)
        erasure_generation = Column(Integer, default=0, nullable=False)
        status = Column(String(30), default="PENDING", nullable=False, index=True)
        attempt_count = Column(Integer, default=0, nullable=False)
        max_attempts = Column(Integer, default=5, nullable=False)
        fencing_token = Column(Integer, default=0, nullable=False)
        lease_token = Column(String(64), nullable=True)
        lease_owner = Column(String(64), nullable=True)
        lease_expires_at = Column(DateTime, nullable=True, index=True)
        next_retry_at = Column(DateTime, nullable=True, index=True)
        last_error_code = Column(String(100), nullable=True)
        last_error_message = Column(Text, nullable=True)
        completed_at = Column(DateTime, nullable=True)
        created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
        updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)


    class WhatsAppOutboundJob(Base):  # type: ignore[misc]
        """Durable outbound delivery queue with 8-state lifecycle, multipart ordering, and unknown-delivery safety."""
        __tablename__ = "whatsapp_outbound_jobs"
        __table_args__ = (
            UniqueConstraint("logical_message_id", "multipart_index", name="uq_wa_outbound_logical_part"),
        )
        id = Column(Integer, primary_key=True, index=True)
        conversation_id = Column(Integer, ForeignKey("whatsapp_conversations.id"), nullable=True, index=True)
        inbound_event_id = Column(Integer, ForeignKey("whatsapp_inbound_events.id"), nullable=True, index=True)
        logical_message_id = Column(String(100), nullable=False)
        multipart_index = Column(Integer, default=0, nullable=False)
        provider = Column(String(32), default="meta_cloud_api", nullable=False)
        phone_number_id = Column(String(64), default="default", nullable=False)
        normalized_phone = Column(String(50), nullable=False, index=True)
        correlation_id = Column(String(64), nullable=False, index=True)
        message_kind = Column(String(40), default="service", nullable=False)
        payload_type = Column(String(40), default="text", nullable=False)
        payload_json = Column(Text, nullable=False)
        requires_opt_in = Column(Boolean, default=False, nullable=False)
        requires_template_outside_window = Column(Boolean, default=False, nullable=False)
        erasure_generation = Column(Integer, default=0, nullable=False)
        status = Column(String(30), default="PENDING", nullable=False, index=True)
        attempt_count = Column(Integer, default=0, nullable=False)
        max_attempts = Column(Integer, default=5, nullable=False)
        fencing_token = Column(Integer, default=0, nullable=False)
        lease_token = Column(String(64), nullable=True)
        lease_owner = Column(String(64), nullable=True)
        lease_expires_at = Column(DateTime, nullable=True, index=True)
        next_retry_at = Column(DateTime, nullable=True, index=True)
        provider_message_id = Column(String(128), nullable=True, unique=True, index=True)
        status_rank = Column(Integer, default=0, nullable=False)
        delivery_uncertain = Column(Boolean, default=False, nullable=False)
        consent_checked_at = Column(DateTime, nullable=True)
        last_error_code = Column(String(100), nullable=True)
        last_error_message = Column(Text, nullable=True)
        sent_at = Column(DateTime, nullable=True)
        delivered_at = Column(DateTime, nullable=True)
        read_at = Column(DateTime, nullable=True)
        created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
        updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)


    class WhatsAppDeliveryAttempt(Base):  # type: ignore[misc]
        """Immutable per-attempt audit trail for outbound Meta Cloud API calls."""
        __tablename__ = "whatsapp_delivery_attempts"
        id = Column(Integer, primary_key=True, index=True)
        outbound_job_id = Column(Integer, ForeignKey("whatsapp_outbound_jobs.id"), nullable=False, index=True)
        attempt_number = Column(Integer, nullable=False)
        fencing_token = Column(Integer, default=0, nullable=False)
        worker_id = Column(String(64), nullable=True)
        outcome = Column(String(40), nullable=False)
        http_status = Column(Integer, nullable=True)
        provider_message_id = Column(String(128), nullable=True)
        error_code = Column(String(100), nullable=True)
        error_message = Column(Text, nullable=True)
        duration_ms = Column(Float, default=0.0, nullable=False)
        created_at = Column(DateTime, default=datetime.utcnow, nullable=False)


    class WhatsAppStatusEvent(Base):  # type: ignore[misc]
        """Raw Meta status webhook history and unmatched callback reconciliation store."""
        __tablename__ = "whatsapp_status_events"
        id = Column(Integer, primary_key=True, index=True)
        provider = Column(String(32), default="meta_cloud_api", nullable=False)
        phone_number_id = Column(String(64), nullable=True)
        provider_message_id = Column(String(128), nullable=False, index=True)
        status = Column(String(40), nullable=False)
        status_rank = Column(Integer, default=0, nullable=False)
        provider_timestamp = Column(String(64), nullable=True)
        raw_payload_json = Column(Text, nullable=False)
        matched_outbound_job_id = Column(Integer, ForeignKey("whatsapp_outbound_jobs.id"), nullable=True, index=True)
        reconciled = Column(Boolean, default=False, nullable=False, index=True)
        applied = Column(Boolean, default=False, nullable=False)
        ignore_reason = Column(String(100), nullable=True)
        created_at = Column(DateTime, default=datetime.utcnow, nullable=False)


    class WhatsAppWorkerHeartbeat(Base):  # type: ignore[misc]
        """Persistent health & liveness heartbeat for independent background workers."""
        __tablename__ = "whatsapp_worker_heartbeats"
        worker_name = Column(String(80), primary_key=True)
        worker_role = Column(String(40), nullable=False)
        last_heartbeat_at = Column(DateTime, default=datetime.utcnow, nullable=False)
        processed_count = Column(Integer, default=0, nullable=False)
        failed_count = Column(Integer, default=0, nullable=False)
        details_json = Column(Text, nullable=True)


    class WhatsAppObservabilityCounter(Base):  # type: ignore[misc]
        """Durable database-backed metric counters surviving restarts."""
        __tablename__ = "whatsapp_observability_counters"
        metric_name = Column(String(100), primary_key=True)
        metric_value = Column(Integer, default=0, nullable=False)
        updated_at = Column(DateTime, default=datetime.utcnow, nullable=False)


    class WhatsAppIdempotentAction(Base):  # type: ignore[misc]
        """Idempotency ledger preventing duplicate business side effects across turn retries."""
        __tablename__ = "whatsapp_idempotent_actions"
        id = Column(Integer, primary_key=True, index=True)
        action_key = Column(String(128), unique=True, nullable=False)
        action_type = Column(String(60), nullable=False)
        result_json = Column(Text, nullable=False)
        created_at = Column(DateTime, default=datetime.utcnow, nullable=False)


    # ------------------------------------------------------------------
    # WhatsApp V2 Phase 2: Conversational Intelligence & Durable Memory
    # ------------------------------------------------------------------
    class WhatsAppConversationMemory(Base):  # type: ignore[misc]
        """Durable working memory & entity slots keyed strictly per canonical conversation."""
        __tablename__ = "whatsapp_conversation_memory"
        id = Column(Integer, primary_key=True, index=True)
        conversation_id = Column(Integer, ForeignKey("whatsapp_conversations.id", ondelete="CASCADE"), unique=True, nullable=False, index=True)
        schema_version = Column(Integer, default=1, nullable=False)
        context_version = Column(Integer, default=1, nullable=False)
        erasure_generation = Column(Integer, default=0, nullable=False)
        active_topic = Column(String(80), nullable=True)
        preferred_language = Column(String(16), default="en", nullable=False)
        temporary_language = Column(String(16), nullable=True)
        entities_json = Column(Text, default="{}", nullable=False)
        pending_clarification_json = Column(Text, nullable=True)
        topic_stack_json = Column(Text, default="[]", nullable=False)
        recent_tool_refs_json = Column(Text, default="[]", nullable=False)
        active_goals_json = Column(Text, default="[]", nullable=False)
        last_user_intent = Column(String(64), nullable=True)
        memory_json = Column(Text, default="{}", nullable=False)
        created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
        updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)


    class WhatsAppConversationTurn(Base):  # type: ignore[misc]
        """Bounded verbatim conversational turn history linked to canonical conversation."""
        __tablename__ = "whatsapp_conversation_turns"
        __table_args__ = (
            UniqueConstraint("conversation_id", "turn_sequence", "role", name="uq_wa_turn_conv_seq_role"),
        )
        id = Column(Integer, primary_key=True, index=True)
        conversation_id = Column(Integer, ForeignKey("whatsapp_conversations.id", ondelete="CASCADE"), nullable=False, index=True)
        inbound_event_id = Column(Integer, ForeignKey("whatsapp_inbound_events.id", ondelete="CASCADE"), nullable=True, index=True)
        turn_sequence = Column(Integer, nullable=False)
        erasure_generation = Column(Integer, default=0, nullable=False)
        role = Column(String(20), nullable=False)
        language = Column(String(16), default="en", nullable=False)
        content = Column(Text, nullable=False)
        intent = Column(String(64), nullable=True)
        entities_json = Column(Text, default="{}", nullable=False)
        summarized = Column(Boolean, default=False, nullable=False)
        created_at = Column(DateTime, default=datetime.utcnow, nullable=False)


    class WhatsAppConversationSummary(Base):  # type: ignore[misc]
        """Rolling compaction summary preserving verified facts when old turns compact."""
        __tablename__ = "whatsapp_conversation_summaries"
        id = Column(Integer, primary_key=True, index=True)
        conversation_id = Column(Integer, ForeignKey("whatsapp_conversations.id", ondelete="CASCADE"), nullable=False, index=True)
        erasure_generation = Column(Integer, default=0, nullable=False)
        start_seq = Column(Integer, nullable=False)
        end_seq = Column(Integer, nullable=False)
        summary_text = Column(Text, nullable=False)
        retained_facts_json = Column(Text, default="{}", nullable=False)
        created_at = Column(DateTime, default=datetime.utcnow, nullable=False)


    class WhatsAppAISessionMapping(Base):  # type: ignore[misc]
        """Durable AI orchestrator session mapping & compact snapshot across worker restarts."""
        __tablename__ = "whatsapp_ai_session_mappings"
        id = Column(Integer, primary_key=True, index=True)
        conversation_id = Column(Integer, ForeignKey("whatsapp_conversations.id", ondelete="CASCADE"), unique=True, nullable=False, index=True)
        session_key_hmac = Column(String(128), nullable=False, index=True)
        ai_session_id = Column(String(128), nullable=False)
        erasure_generation = Column(Integer, default=0, nullable=False)
        session_snapshot_json = Column(Text, default="{}", nullable=False)
        turn_count = Column(Integer, default=0, nullable=False)
        created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
        updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)


    class WhatsAppIntentDecision(Base):  # type: ignore[misc]
        """Privacy-safe structured semantic understanding decision telemetry per inbound turn."""
        __tablename__ = "whatsapp_intent_decisions"
        id = Column(Integer, primary_key=True, index=True)
        conversation_id = Column(Integer, ForeignKey("whatsapp_conversations.id", ondelete="CASCADE"), nullable=False, index=True)
        inbound_event_id = Column(Integer, ForeignKey("whatsapp_inbound_events.id", ondelete="CASCADE"), nullable=True, unique=True)
        erasure_generation = Column(Integer, default=0, nullable=False)
        primary_intent = Column(String(64), nullable=False, index=True)
        secondary_intents_json = Column(Text, default="[]", nullable=False)
        detected_language = Column(String(16), nullable=False)
        response_language = Column(String(16), nullable=False)
        confidence = Column(Float, default=0.0, nullable=False)
        decision_source = Column(String(40), nullable=False)
        execution_action = Column(String(40), nullable=False)
        entities_json = Column(Text, default="{}", nullable=False)
        used_context = Column(Boolean, default=False, nullable=False)
        clarification_asked = Column(Boolean, default=False, nullable=False)
        fallback_used = Column(Boolean, default=False, nullable=False)
        shadow_mode = Column(Boolean, default=False, nullable=False)
        created_at = Column(DateTime, default=datetime.utcnow, nullable=False)


    class WhatsAppCapabilityExecution(Base):  # type: ignore[misc]
        """Audit trail of agricultural/platform capabilities executed during a turn."""
        __tablename__ = "whatsapp_capability_executions"
        id = Column(Integer, primary_key=True, index=True)
        conversation_id = Column(Integer, ForeignKey("whatsapp_conversations.id", ondelete="CASCADE"), nullable=False, index=True)
        inbound_event_id = Column(Integer, ForeignKey("whatsapp_inbound_events.id", ondelete="CASCADE"), nullable=True, index=True)
        erasure_generation = Column(Integer, default=0, nullable=False)
        capability_name = Column(String(80), nullable=False, index=True)
        status = Column(String(32), nullable=False)
        source_url = Column(String(300), nullable=True)
        duration_ms = Column(Float, default=0.0, nullable=False)
        freshness_note = Column(String(200), nullable=True)
        error_code = Column(String(80), nullable=True)
        created_at = Column(DateTime, default=datetime.utcnow, nullable=False)


    class WhatsAppAIUsageRecord(Base):  # type: ignore[misc]
        """Token & latency accounting per turn distinguishing provider-reported vs estimated usage."""
        __tablename__ = "whatsapp_ai_usage_records"
        id = Column(Integer, primary_key=True, index=True)
        conversation_id = Column(Integer, ForeignKey("whatsapp_conversations.id", ondelete="CASCADE"), nullable=False, index=True)
        inbound_event_id = Column(Integer, ForeignKey("whatsapp_inbound_events.id", ondelete="CASCADE"), nullable=True, index=True)
        feature = Column(String(80), nullable=False)
        model = Column(String(80), nullable=False)
        token_source = Column(String(32), default="provider_reported", nullable=False)
        prompt_tokens = Column(Integer, default=0, nullable=False)
        output_tokens = Column(Integer, default=0, nullable=False)
        total_tokens = Column(Integer, default=0, nullable=False)
        latency_ms = Column(Float, default=0.0, nullable=False)
        status = Column(String(32), default="ok", nullable=False)
        created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
