from enum import Enum
from typing import List


class Role(str, Enum):
    DIRECTOR = "DIRECTOR"
    SUPER_ADMIN = "SUPER_ADMIN"
    ADMIN = "ADMIN"
    DOCTOR = "DOCTOR"
    PATIENT = "PATIENT"


class Permission(str, Enum):
    # System level
    MANAGE_SUPER_ADMINS = "manage_super_admins"
    MANAGE_SYSTEM = "manage_system"
    
    # Hospital level
    MANAGE_HOSPITALS = "manage_hospitals"
    MANAGE_ADMINS = "manage_admins"
    VIEW_REVENUE = "view_revenue"
    
    # Management level
    MANAGE_DOCTORS = "manage_doctors"
    MANAGE_PATIENTS = "manage_patients"
    MANAGE_DEPARTMENTS = "manage_departments"
    MANAGE_SCHEDULES = "manage_schedules"
    MANAGE_APPOINTMENTS = "manage_appointments"
    
    # Doctor level
    VIEW_OWN_APPOINTMENTS = "view_own_appointments"
    MANAGE_OWN_PROFILE = "manage_own_profile"
    CREATE_PRESCRIPTIONS = "create_prescriptions"
    VIEW_PATIENT_RECORDS = "view_patient_records"
    UPDATE_APPOINTMENT_STATUS = "update_appointment_status"
    
    # Patient level
    BOOK_APPOINTMENTS = "book_appointments"
    VIEW_OWN_RECORDS = "view_own_records"
    MANAGE_OWN_PATIENT_PROFILE = "manage_own_patient_profile"


# Role-based permissions mapping
ROLE_PERMISSIONS: dict[Role, List[Permission]] = {
    Role.DIRECTOR: [
        Permission.MANAGE_SYSTEM,
        Permission.MANAGE_SUPER_ADMINS,
        Permission.MANAGE_HOSPITALS,
        Permission.MANAGE_ADMINS,
        Permission.MANAGE_DOCTORS,
        Permission.MANAGE_PATIENTS,
        Permission.MANAGE_DEPARTMENTS,
        Permission.MANAGE_SCHEDULES,
        Permission.MANAGE_APPOINTMENTS,
        Permission.VIEW_REVENUE,
        Permission.VIEW_PATIENT_RECORDS,
    ],
    Role.SUPER_ADMIN: [
        Permission.MANAGE_HOSPITALS,
        Permission.MANAGE_ADMINS,
        Permission.MANAGE_DOCTORS,
        Permission.MANAGE_PATIENTS,
        Permission.MANAGE_DEPARTMENTS,
        Permission.MANAGE_SCHEDULES,
        Permission.MANAGE_APPOINTMENTS,
        Permission.VIEW_REVENUE,
        Permission.VIEW_PATIENT_RECORDS,
    ],
    Role.ADMIN: [
        Permission.MANAGE_DOCTORS,
        Permission.MANAGE_PATIENTS,
        Permission.MANAGE_DEPARTMENTS,
        Permission.MANAGE_SCHEDULES,
        Permission.MANAGE_APPOINTMENTS,
    ],
    Role.DOCTOR: [
        Permission.VIEW_OWN_APPOINTMENTS,
        Permission.MANAGE_OWN_PROFILE,
        Permission.CREATE_PRESCRIPTIONS,
        Permission.VIEW_PATIENT_RECORDS,
        Permission.UPDATE_APPOINTMENT_STATUS,
    ],
    Role.PATIENT: [
        Permission.BOOK_APPOINTMENTS,
        Permission.VIEW_OWN_RECORDS,
        Permission.MANAGE_OWN_PATIENT_PROFILE,
    ],
}


def get_role_permissions(role: Role) -> List[Permission]:
    """Get permissions for a role"""
    return ROLE_PERMISSIONS.get(role, [])


def has_permission(role: Role, permission: Permission) -> bool:
    """Check if a role has a specific permission"""
    return permission in ROLE_PERMISSIONS.get(role, [])


def can_create_role(creator_role: Role, target_role: Role) -> bool:
    """
    Check if a role can create another role
    DIRECTOR -> SUPER_ADMIN
    SUPER_ADMIN -> ADMIN, DOCTOR
    ADMIN -> DOCTOR
    """
    hierarchy = {
        Role.DIRECTOR: [Role.SUPER_ADMIN],
        Role.SUPER_ADMIN: [Role.ADMIN, Role.DOCTOR],
        Role.ADMIN: [Role.DOCTOR],
    }
    return target_role in hierarchy.get(creator_role, [])
