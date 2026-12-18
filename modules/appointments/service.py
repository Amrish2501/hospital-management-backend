from motor.motor_asyncio import AsyncIOMotorDatabase
from bson import ObjectId
from typing import Dict, Any, List
from datetime import datetime
from modules.appointments.repository import AppointmentRepository
from modules.appointments.schemas import CreateAppointmentRequest, UpdateAppointmentStatusRequest
from common.exceptions import NotFoundException, BadRequestException, ConflictException, ForbiddenException


class AppointmentService:
    def __init__(self, db: AsyncIOMotorDatabase):
        self.repository = AppointmentRepository(db)
        self.db = db
    
    async def create_appointment(
        self, 
        data: CreateAppointmentRequest, 
        patient_user: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Create appointment"""
        # Get patient profile
        patient = await self.db.patients.find_one({"user_id": patient_user["_id"]})
        if not patient:
            raise NotFoundException("Patient profile not found")
        
        # Verify doctor exists
        doctor = await self.db.doctors.find_one({"_id": ObjectId(data.doctor_id)})
        if not doctor:
            raise NotFoundException("Doctor not found")
        
        if not doctor.get("is_active", True):
            raise BadRequestException("Doctor is not accepting appointments")
        
        # Check if slot is available
        is_available = await self.repository.check_slot_availability(
            data.doctor_id,
            data.appointment_date,
            data.start_time
        )
        
        if not is_available:
            raise ConflictException("This time slot is already booked")
        
        # Create appointment
        appointment_data = {
            "doctor_id": ObjectId(data.doctor_id),
            "patient_id": patient["_id"],
            "appointment_date": data.appointment_date,
            "start_time": data.start_time,
            "end_time": data.end_time,
            "status": "PENDING",
            "reason": data.reason,
            "symptoms": data.symptoms,
            "consultation_fee": doctor.get("consultation_fee", 0)
        }
        
        appointment = await self.repository.create_appointment(appointment_data)
        
        if not appointment:
            raise ConflictException("Failed to book appointment. Slot may have been taken.")
        
        return await self.get_appointment(str(appointment["_id"]))
    
    async def get_appointment(self, appointment_id: str) -> Dict[str, Any]:
        """Get appointment with full details"""
        appointment = await self.repository.get_appointment_with_details(appointment_id)
        if not appointment:
            raise NotFoundException("Appointment not found")
        return self._to_dict(appointment)
    
    async def get_my_appointments(self, user: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Get user's appointments (patient or doctor)"""
        role = user.get("role")
        
        if role == "PATIENT":
            patient = await self.db.patients.find_one({"user_id": user["_id"]})
            if not patient:
                return []
            appointments = await self.repository.get_patient_appointments(str(patient["_id"]))
        
        elif role == "DOCTOR":
            doctor = await self.db.doctors.find_one({"user_id": user["_id"]})
            if not doctor:
                return []
            appointments = await self.repository.get_doctor_appointments(str(doctor["_id"]))
        
        else:
            raise ForbiddenException("Only patients and doctors can view appointments")
        
        # Get full details for each appointment
        result = []
        for apt in appointments:
            full_apt = await self.repository.get_appointment_with_details(str(apt["_id"]))
            if full_apt:
                result.append(self._to_dict(full_apt))
        
        return result
    
    async def update_appointment_status(
        self,
        appointment_id: str,
        data: UpdateAppointmentStatusRequest,
        current_user: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Update appointment status"""
        appointment = await self.repository.get_appointment_by_id(appointment_id)
        if not appointment:
            raise NotFoundException("Appointment not found")
        
        role = current_user.get("role")
        
        # Patients can only cancel their own appointments
        if role == "PATIENT":
            patient = await self.db.patients.find_one({"user_id": current_user["_id"]})
            if not patient or str(appointment["patient_id"]) != str(patient["_id"]):
                raise ForbiddenException("Cannot modify this appointment")
            
            if data.status not in ["CANCELLED"]:
                raise ForbiddenException("Patients can only cancel appointments")
        
        # Doctors can confirm, reject, complete appointments
        elif role == "DOCTOR":
            doctor = await self.db.doctors.find_one({"user_id": current_user["_id"]})
            if not doctor or str(appointment["doctor_id"]) != str(doctor["_id"]):
                raise ForbiddenException("Cannot modify this appointment")
            
            if data.status not in ["CONFIRMED", "REJECTED", "COMPLETED", "NO_SHOW"]:
                raise BadRequestException("Invalid status for doctor")
        
        # Admins can do anything
        elif role not in ["DIRECTOR", "SUPER_ADMIN", "ADMIN"]:
            raise ForbiddenException("Insufficient permissions")
        
        await self.repository.update_appointment_status(appointment_id, data.status)
        return await self.get_appointment(appointment_id)
    
    async def cancel_appointment(
        self,
        appointment_id: str,
        current_user: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Cancel appointment"""
        appointment = await self.repository.get_appointment_by_id(appointment_id)
        if not appointment:
            raise NotFoundException("Appointment not found")
        
        # Check if user owns this appointment
        patient = await self.db.patients.find_one({"user_id": current_user["_id"]})
        if not patient or str(appointment["patient_id"]) != str(patient["_id"]):
            raise ForbiddenException("Cannot cancel this appointment")
        
        if appointment["status"] in ["CANCELLED", "COMPLETED"]:
            raise BadRequestException(f"Cannot cancel appointment with status: {appointment['status']}")
        
        await self.repository.update_appointment_status(appointment_id, "CANCELLED")
        return await self.get_appointment(appointment_id)
    
    def _to_dict(self, appointment: Dict[str, Any]) -> Dict[str, Any]:
        doctor_user = appointment.get("doctor_user", {})
        patient_user = appointment.get("patient_user", {})
        
        return {
            "id": str(appointment["_id"]),
            "doctor_id": str(appointment["doctor_id"]),
            "doctor_name": doctor_user.get("full_name", "Unknown"),
            "patient_id": str(appointment["patient_id"]),
            "patient_name": patient_user.get("full_name", "Unknown"),
            "appointment_date": appointment["appointment_date"],
            "start_time": appointment["start_time"],
            "end_time": appointment["end_time"],
            "status": appointment["status"],
            "reason": appointment.get("reason"),
            "symptoms": appointment.get("symptoms"),
            "consultation_fee": appointment.get("consultation_fee"),
            "created_at": appointment["created_at"].isoformat()
        }
