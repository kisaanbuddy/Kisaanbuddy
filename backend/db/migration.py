import os
import shutil
import sqlite3
import logging

log = logging.getLogger("krishiai.db.migration")

# Path to local sqlite file (in repo root)
_repo_root = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
DB_FILE = os.path.join(_repo_root, "krishiai.db")

def run_migrations():
    """Verifies table schema and appends missing auth columns to 'users' table in SQLite."""
    # Only migrate if we are using SQLite locally
    db_url = os.getenv("DATABASE_URL", "")
    if db_url and not db_url.startswith("sqlite"):
        log.info("Non-SQLite database configured. Skipping raw SQLite migrations.")
        return

    if not os.path.exists(DB_FILE):
        log.info("Database file %s does not exist yet. It will be initialized by SQLAlchemy.", DB_FILE)
        return

    # 1. Back up database
    backup_file = DB_FILE + ".bak"
    try:
        shutil.copy2(DB_FILE, backup_file)
        log.info("Database backup created successfully: %s", backup_file)
    except Exception as e:
        log.warning("Could not create database backup: %s", e)

    # 2. Alter schema
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()
    try:
        # Get existing columns
        cursor.execute("PRAGMA table_info(users)")
        columns = [row[1] for row in cursor.fetchall()]

        # Columns to add if missing
        new_cols = [
            ("email", "VARCHAR(255) DEFAULT NULL"),
            ("email_verified", "BOOLEAN DEFAULT 0"),
            ("password_hash", "VARCHAR(255) DEFAULT NULL"),
            ("provider", "VARCHAR(50) DEFAULT 'email'"),
            ("provider_id", "VARCHAR(255) DEFAULT NULL"),
            ("profile_image", "TEXT DEFAULT NULL"),
            ("role", "VARCHAR(50) DEFAULT 'Farmer'"),
            ("is_active", "BOOLEAN DEFAULT 1"),
            ("updated_at", "DATETIME DEFAULT CURRENT_TIMESTAMP"),
            ("last_login_at", "DATETIME DEFAULT NULL"),
            ("last_seen_at", "DATETIME DEFAULT NULL"),
        ]

        altered = False
        for name, col_type in new_cols:
            if name not in columns:
                stmt = f"ALTER TABLE users ADD COLUMN {name} {col_type}"
                log.info("Executing migration: %s", stmt)
                cursor.execute(stmt)
                altered = True

        # SQLite supports unique indexes for nullable fields
        cursor.execute("CREATE UNIQUE INDEX IF NOT EXISTS idx_users_email ON users(email) WHERE email IS NOT NULL")
        cursor.execute("CREATE UNIQUE INDEX IF NOT EXISTS idx_users_provider ON users(provider, provider_id) WHERE provider_id IS NOT NULL")

        # Farm context columns are additive so existing local SQLite installs
        # keep their data. New tables are created by SQLAlchemy immediately
        # after this migration in the application lifespan.
        cursor.execute("PRAGMA table_info(farmer_fields)")
        field_columns = [row[1] for row in cursor.fetchall()]
        field_additions = [
            ("acreage", "REAL DEFAULT NULL"),
            ("current_crop", "VARCHAR(100) DEFAULT NULL"),
            ("irrigation_type", "VARCHAR(100) DEFAULT NULL"),
            ("farm_id", "INTEGER DEFAULT NULL"),
            ("area_unit", "VARCHAR(20) DEFAULT 'acre'"),
            ("location_text", "VARCHAR(255) DEFAULT NULL"),
            ("water_source", "VARCHAR(100) DEFAULT NULL"),
            ("crop_variety", "VARCHAR(100) DEFAULT NULL"),
            ("season", "VARCHAR(50) DEFAULT NULL"),
            ("previous_crop", "VARCHAR(100) DEFAULT NULL"),
            ("expected_harvest", "DATE DEFAULT NULL"),
            ("notes", "TEXT DEFAULT NULL"),
        ]
        for name, col_type in field_additions:
            if name not in field_columns:
                cursor.execute(f"ALTER TABLE farmer_fields ADD COLUMN {name} {col_type}")
                altered = True
        cursor.execute("CREATE INDEX IF NOT EXISTS idx_farmer_fields_farm_id ON farmer_fields(farm_id)")

        # Farmer profile extended fields
        cursor.execute("PRAGMA table_info(farmer_profiles)")
        profile_cols = [row[1] for row in cursor.fetchall()]
        profile_additions = [
            ("pin_code", "VARCHAR(10) DEFAULT NULL"),
            ("gps_lat", "REAL DEFAULT NULL"),
            ("gps_lon", "REAL DEFAULT NULL"),
            ("land_ownership", "VARCHAR(50) DEFAULT NULL"),
            ("equipment_list", "TEXT DEFAULT NULL"),
            ("preferred_language", "VARCHAR(10) DEFAULT NULL"),
        ]
        for name, col_type in profile_additions:
            if name not in profile_cols:
                cursor.execute(f"ALTER TABLE farmer_profiles ADD COLUMN {name} {col_type}")
                altered = True

        # Equipment catalog extended columns for supplier-integrated products (e.g. MachinePoint)
        cursor.execute("PRAGMA table_info(equipment_catalog)")
        catalog_cols = [row[1] for row in cursor.fetchall()]
        if catalog_cols:
            catalog_additions = [
                ("indicative_price", "REAL DEFAULT NULL"),
                ("supplier_name", "VARCHAR(100) DEFAULT NULL"),
            ]
            for name, col_type in catalog_additions:
                if name not in catalog_cols:
                    cursor.execute(f"ALTER TABLE equipment_catalog ADD COLUMN {name} {col_type}")
                    altered = True

        # Equipment listings extended columns (Enterprise WhatsApp & genuine rental marketplace)
        cursor.execute("PRAGMA table_info(equipment_listings)")
        equipment_cols = [row[1] for row in cursor.fetchall()]
        if equipment_cols:
            equipment_additions = [
                ("availability_confirmed", "BOOLEAN DEFAULT 0"),
                ("availability_label", "VARCHAR(120) DEFAULT 'Contact Provider for Availability'"),
                ("provider_type", "VARCHAR(60) DEFAULT NULL"),
                ("source_name", "VARCHAR(255) DEFAULT NULL"),
                ("source_url", "VARCHAR(500) DEFAULT NULL"),
                ("verification_category", "VARCHAR(50) DEFAULT 'unverified'"),
                ("is_archived", "BOOLEAN DEFAULT 0"),
                ("archive_reason", "TEXT DEFAULT NULL"),
            ]
            for name, col_type in equipment_additions:
                if name not in equipment_cols:
                    cursor.execute(f"ALTER TABLE equipment_listings ADD COLUMN {name} {col_type}")
                    altered = True

        # Marketplace listings extended columns
        cursor.execute("PRAGMA table_info(marketplace_listings)")
        market_cols = [row[1] for row in cursor.fetchall()]
        if market_cols:
            market_additions = [
                ("is_archived", "BOOLEAN DEFAULT 0"),
                ("archive_reason", "TEXT DEFAULT NULL"),
                ("verification_category", "VARCHAR(50) DEFAULT 'unverified'"),
            ]
            for name, col_type in market_additions:
                if name not in market_cols:
                    cursor.execute(f"ALTER TABLE marketplace_listings ADD COLUMN {name} {col_type}")
                    altered = True

        # Buyer requirements extended columns
        cursor.execute("PRAGMA table_info(buyer_requirements)")
        buyer_cols = [row[1] for row in cursor.fetchall()]
        if buyer_cols:
            buyer_additions = [
                ("verification_category", "VARCHAR(50) DEFAULT 'unverified'"),
                ("is_archived", "BOOLEAN DEFAULT 0"),
                ("archive_reason", "TEXT DEFAULT NULL"),
            ]
            for name, col_type in buyer_additions:
                if name not in buyer_cols:
                    cursor.execute(f"ALTER TABLE buyer_requirements ADD COLUMN {name} {col_type}")
                    altered = True

        # Labour requirements extended columns
        cursor.execute("PRAGMA table_info(labour_requirements)")
        labour_cols = [row[1] for row in cursor.fetchall()]
        if labour_cols:
            labour_additions = [
                ("verification_category", "VARCHAR(50) DEFAULT 'unverified'"),
                ("is_archived", "BOOLEAN DEFAULT 0"),
                ("archive_reason", "TEXT DEFAULT NULL"),
            ]
            for name, col_type in labour_additions:
                if name not in labour_cols:
                    cursor.execute(f"ALTER TABLE labour_requirements ADD COLUMN {name} {col_type}")
                    altered = True

        # Produce listing extended columns for complete sell offers
        cursor.execute("PRAGMA table_info(produce_listings)")
        produce_cols = [row[1] for row in cursor.fetchall()]
        if produce_cols:
            produce_additions = [
                ("village_or_tehsil", "VARCHAR(150) DEFAULT NULL"),
                ("photo_urls", "TEXT DEFAULT NULL"),
                ("last_confirmation_date", "DATE DEFAULT NULL"),
                ("source_origin", "VARCHAR(100) DEFAULT 'kisaanbuddy_farmer'"),
                ("verification_category", "VARCHAR(50) DEFAULT 'unverified'"),
                ("is_archived", "BOOLEAN DEFAULT 0"),
                ("archive_reason", "TEXT DEFAULT NULL"),
            ]
            for name, col_type in produce_additions:
                if name not in produce_cols:
                    cursor.execute(f"ALTER TABLE produce_listings ADD COLUMN {name} {col_type}")
                    altered = True

        # Market price records extended columns
        cursor.execute("PRAGMA table_info(market_price_records)")
        mandi_cols = [row[1] for row in cursor.fetchall()]
        if mandi_cols:
            if "data_retrieval_timestamp" not in mandi_cols:
                cursor.execute("ALTER TABLE market_price_records ADD COLUMN data_retrieval_timestamp DATETIME DEFAULT NULL")
                altered = True

        # Advisory cases extended columns for Supervised Field Pilot (Migration 006)
        cursor.execute("PRAGMA table_info(advisory_cases)")
        advisory_cols = [row[1] for row in cursor.fetchall()]
        if advisory_cols:
            advisory_additions = [
                ("model_version", "VARCHAR(100) DEFAULT NULL"),
                ("artifact_hash", "VARCHAR(64) DEFAULT NULL"),
                ("image_quality_json", "TEXT DEFAULT NULL"),
                ("review_outcome", "VARCHAR(50) DEFAULT NULL"),
                ("expert_crop", "VARCHAR(100) DEFAULT NULL"),
                ("expert_disease", "VARCHAR(150) DEFAULT NULL"),
                ("expert_is_healthy", "BOOLEAN DEFAULT 0"),
                ("reviewed_by_id", "INTEGER DEFAULT NULL"),
                ("reviewer_name", "VARCHAR(150) DEFAULT NULL"),
                ("reviewed_at", "DATETIME DEFAULT NULL"),
                ("consent_for_research", "BOOLEAN DEFAULT 1"),
                ("session_id", "VARCHAR(64) DEFAULT NULL"),
                ("dhash", "VARCHAR(32) DEFAULT NULL"),
                ("image_storage_path", "VARCHAR(255) DEFAULT NULL"),
            ]
            for name, col_type in advisory_additions:
                if name not in advisory_cols:
                    cursor.execute(f"ALTER TABLE advisory_cases ADD COLUMN {name} {col_type}")
                    altered = True
            cursor.execute("CREATE INDEX IF NOT EXISTS idx_advisory_cases_review_outcome ON advisory_cases(review_outcome)")
            cursor.execute("CREATE INDEX IF NOT EXISTS idx_advisory_cases_session_id ON advisory_cases(session_id)")
            cursor.execute("CREATE INDEX IF NOT EXISTS idx_advisory_cases_dhash ON advisory_cases(dhash)")

        conn.commit()
        if altered:
            log.info("Database schema updated with auth/review/marketplace fields.")
        else:
            log.info("Database schema is up to date.")
    except Exception as e:
        conn.rollback()
        log.error("Migration failed: %s", e)
        raise e
    finally:
        cursor.close()
        conn.close()
