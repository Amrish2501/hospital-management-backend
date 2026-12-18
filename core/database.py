from motor.motor_asyncio import AsyncIOMotorClient, AsyncIOMotorDatabase
from pymongo import ASCENDING, DESCENDING, IndexModel
from core.config import settings
import logging

logger = logging.getLogger(__name__)


class Database:
    client: AsyncIOMotorClient = None
    db: AsyncIOMotorDatabase = None


db = Database()


async def connect_to_mongo():
    """Connect to MongoDB"""
    try:
        logger.info(f"Connecting to MongoDB at {settings.MONGODB_URL}")
        db.client = AsyncIOMotorClient(settings.MONGODB_URL)
        db.db = db.client[settings.DATABASE_NAME]
        
        # Test connection
        await db.client.admin.command('ping')
        logger.info("Successfully connected to MongoDB")
        
        # Create indexes
        await create_indexes()
        
    except Exception as e:
        logger.error(f"Failed to connect to MongoDB: {e}")
        raise


async def close_mongo_connection():
    """Close MongoDB connection"""
    try:
        if db.client:
            db.client.close()
            logger.info("MongoDB connection closed")
    except Exception as e:
        logger.error(f"Error closing MongoDB connection: {e}")


async def create_indexes():
    """Create database indexes"""
    try:
        # Users collection indexes
        await db.db.users.create_indexes([
            IndexModel([("email", ASCENDING)], unique=True),
            IndexModel([("phone", ASCENDING)], unique=True, sparse=True),
            IndexModel([("role", ASCENDING)]),
            IndexModel([("hospital_id", ASCENDING)]),
            IndexModel([("is_active", ASCENDING)])
        ])
        
        # Refresh tokens
        await db.db.refresh_tokens.create_indexes([
            IndexModel([("user_id", ASCENDING)]),
            IndexModel([("token", ASCENDING)], unique=True),
            IndexModel([("expires_at", ASCENDING)], expireAfterSeconds=0)
        ])
        
        # Hospitals
        await db.db.hospitals.create_indexes([
            IndexModel([("name", ASCENDING)]),
            IndexModel([("is_active", ASCENDING)])
        ])
        
        # Branches
        await db.db.branches.create_indexes([
            IndexModel([("hospital_id", ASCENDING)]),
            IndexModel([("is_active", ASCENDING)])
        ])
        
        # Departments
        await db.db.departments.create_indexes([
            IndexModel([("hospital_id", ASCENDING)]),
            IndexModel([("name", ASCENDING)]),
            IndexModel([("is_active", ASCENDING)])
        ])
        
        # Doctors
        await db.db.doctors.create_indexes([
            IndexModel([("user_id", ASCENDING)], unique=True),
            IndexModel([("hospital_id", ASCENDING)]),
            IndexModel([("department_id", ASCENDING)]),
            IndexModel([("specialization", ASCENDING)]),
            IndexModel([("registration_number", ASCENDING)], unique=True, sparse=True)
        ])
        
        # Patients
        await db.db.patients.create_indexes([
            IndexModel([("user_id", ASCENDING)], unique=True),
            IndexModel([("phone", ASCENDING)])
        ])
        
        # Doctor schedules
        await db.db.doctor_schedules.create_indexes([
            IndexModel([("doctor_id", ASCENDING)]),
            IndexModel([("day_of_week", ASCENDING)]),
            IndexModel([("is_active", ASCENDING)])
        ])
        
        # Doctor leaves
        await db.db.doctor_leaves.create_indexes([
            IndexModel([("doctor_id", ASCENDING)]),
            IndexModel([("start_date", ASCENDING)]),
            IndexModel([("end_date", ASCENDING)])
        ])
        
        # Appointments - Critical for preventing double booking
        await db.db.appointments.create_indexes([
            IndexModel(
                [("doctor_id", ASCENDING), ("appointment_date", ASCENDING), ("start_time", ASCENDING)],
                unique=True,
                partialFilterExpression={"status": {"$in": ["PENDING", "CONFIRMED"]}}
            ),
            IndexModel([("patient_id", ASCENDING)]),
            IndexModel([("status", ASCENDING)]),
            IndexModel([("appointment_date", ASCENDING)])
        ])
        
        # Medical records
        await db.db.medical_records.create_indexes([
            IndexModel([("patient_id", ASCENDING)]),
            IndexModel([("doctor_id", ASCENDING)]),
            IndexModel([("appointment_id", ASCENDING)]),
            IndexModel([("created_at", DESCENDING)])
        ])
        
        # Prescriptions
        await db.db.prescriptions.create_indexes([
            IndexModel([("patient_id", ASCENDING)]),
            IndexModel([("doctor_id", ASCENDING)]),
            IndexModel([("appointment_id", ASCENDING)]),
            IndexModel([("created_at", DESCENDING)])
        ])
        
        # Notifications
        await db.db.notifications.create_indexes([
            IndexModel([("user_id", ASCENDING)]),
            IndexModel([("is_read", ASCENDING)]),
            IndexModel([("created_at", DESCENDING)])
        ])
        
        # Audit logs
        await db.db.audit_logs.create_indexes([
            IndexModel([("user_id", ASCENDING)]),
            IndexModel([("action", ASCENDING)]),
            IndexModel([("created_at", DESCENDING)])
        ])
        
        logger.info("Database indexes created successfully")
        
    except Exception as e:
        logger.error(f"Error creating indexes: {e}")
        raise


def get_database() -> AsyncIOMotorDatabase:
    """Get database instance"""
    return db.db
