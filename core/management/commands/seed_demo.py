"""Fill the database with realistic demo data.

Usage:
    python manage.py seed_demo

It creates: 10 specialties, 8 doctors with weekly schedules, holidays, one
administrator, a few patients, sample appointments and the fake records used by
the isolated SQL injection lab.
"""
from datetime import timedelta

from django.core.management.base import BaseCommand
from django.db import transaction
from django.utils import timezone

from accounts.models import DoctorProfile, PatientProfile, User
from appointments.models import Appointment
from appointments.services import BookingError, book_appointment
from hospital.models import DoctorSchedule, Holiday, Specialty
from securitylab.models import LabUser

SPECIALTIES = [
    ("Cardiology", "القلب", "fa-heart-pulse", "Heart and blood vessel diseases, ECG and follow-up care."),
    ("Neurology", "المخ والأعصاب", "fa-brain", "Brain, spine and nervous system disorders."),
    ("Orthopedics", "العظام", "fa-bone", "Bones, joints, fractures and sports injuries."),
    ("Pediatrics", "طب الأطفال", "fa-baby", "Medical care for infants, children and teenagers."),
    ("Dermatology", "الجلدية", "fa-hand-dots", "Skin, hair and nail conditions."),
    ("Dentistry", "طب الأسنان", "fa-tooth", "Dental check-ups, fillings and oral surgery."),
    ("General Medicine", "الطب العام", "fa-stethoscope", "First-line assessment for general complaints."),
    ("Ophthalmology", "طب العيون", "fa-eye", "Eye examinations, vision correction and surgery."),
    ("Internal Medicine", "الباطنة", "fa-lungs", "Chronic disease management and internal diagnosis."),
    ("Gynecology", "النساء والتوليد", "fa-person-pregnant", "Women's health, pregnancy and postnatal care."),
]

DOCTORS = [
    ("dr.hassan", "Hassan", "Mahmoud", "Cardiology", "MD, PhD - Cairo University", 15, 350, "Cardiology Clinic A", "Saturday morning, Monday morning"),
    ("dr.mona", "Mona", "Salah", "Neurology", "MD - Ain Shams University", 11, 300, "Neurology Clinic", "Sunday morning, Tuesday morning"),
    ("dr.adel", "Adel", "Fahmy", "Orthopedics", "MSc Orthopedic Surgery", 9, 275, "Orthopedics Clinic", "Monday afternoon, Wednesday afternoon"),
    ("dr.sara", "Sara", "Ibrahim", "Pediatrics", "MD Pediatrics - Menoufia University", 8, 200, "Children's Clinic", "Saturday morning, Wednesday morning"),
    ("dr.karim", "Karim", "Nabil", "Dermatology", "MD Dermatology", 6, 250, "Dermatology Clinic", "Tuesday afternoon, Thursday morning"),
    ("dr.nour", "Nour", "Elsayed", "Dentistry", "BDS, MSc Endodontics", 7, 300, "Dental Unit 2", "Sunday afternoon, Thursday afternoon"),
    ("dr.tarek", "Tarek", "Gamal", "General Medicine", "MBBS", 12, 150, "Outpatient Clinic 1", "Saturday afternoon, Monday afternoon"),
    ("dr.hala", "Hala", "Mostafa", "Ophthalmology", "MD Ophthalmology", 10, 275, "Eye Clinic", "Tuesday morning, Thursday morning"),
]

# day_of_week: 0 = Monday ... 6 = Sunday
SCHEDULE_PLAN = {
    "Saturday morning": (5, "09:00", "13:00", 30, 8),
    "Saturday afternoon": (5, "14:00", "18:00", 30, 8),
    "Sunday morning": (6, "09:00", "13:00", 30, 8),
    "Sunday afternoon": (6, "14:00", "18:00", 30, 8),
    "Monday morning": (0, "09:00", "13:00", 30, 8),
    "Monday afternoon": (0, "14:00", "18:00", 30, 8),
    "Tuesday morning": (1, "10:00", "14:00", 30, 8),
    "Tuesday afternoon": (1, "15:00", "19:00", 30, 8),
    "Wednesday morning": (2, "09:00", "13:00", 30, 8),
    "Wednesday afternoon": (2, "14:00", "18:00", 30, 8),
    "Thursday morning": (3, "09:00", "13:00", 30, 8),
    "Thursday afternoon": (3, "14:00", "18:00", 30, 8),
}

LAB_USERS = [
    ("ahmed.ali", "Ahmed Ali", "patient", "FAKE-SECRET-001"),
    ("mona.sami", "Mona Sami", "patient", "FAKE-SECRET-002"),
    ("dr.hassan", "Hassan Mahmoud", "doctor", "FAKE-SECRET-003"),
    ("admin", "System Administrator", "admin", "FAKE-SECRET-004"),
    ("test.user", "Test User", "patient", "FAKE-SECRET-005"),
]


class Command(BaseCommand):
    help = "Create demo specialties, doctors, schedules, holidays, users and appointments."

    @transaction.atomic
    def handle(self, *args, **options):
        self.stdout.write("Seeding SecureCare demo data ...")

        # --- specialties -------------------------------------------------
        specialties = {}
        for index, (name_en, name_ar, icon, description) in enumerate(SPECIALTIES, start=1):
            specialty, _ = Specialty.objects.update_or_create(
                name_en=name_en,
                defaults={
                    "name_ar": name_ar,
                    "slug": name_en.lower().replace(" ", "-"),
                    "description_en": description,
                    "description_ar": f"قسم {name_ar} في مستشفى سيكيور كير.",
                    "icon": icon,
                    "is_active": True,
                },
            )
            specialties[name_en] = specialty
        self.stdout.write(f"  specialties: {Specialty.objects.count()}")

        # --- administrator ----------------------------------------------
        admin, created = User.objects.get_or_create(
            username="admin",
            defaults={
                "first_name": "System",
                "last_name": "Administrator",
                "email": "admin@securecare-hospital.example",
                "role": User.Role.ADMIN,
                "is_staff": True,
                "is_superuser": True,
            },
        )
        if created:
            admin.set_password("Admin@SecureCare2026")
            admin.save()
            self.stdout.write("  administrator created: admin / Admin@SecureCare2026")

        # --- doctors -----------------------------------------------------
        for username, first, last, spec, qualification, years, fee, clinic, windows in DOCTORS:
            user, created = User.objects.get_or_create(
                username=username,
                defaults={
                    "first_name": first,
                    "last_name": last,
                    "email": f"{username}@securecare-hospital.example",
                    "role": User.Role.DOCTOR,
                },
            )
            if created:
                user.set_password("Doctor@2026")
                user.save()
            profile, _ = DoctorProfile.objects.update_or_create(
                user=user,
                defaults={
                    "specialty": specialties[spec],
                    "qualification": qualification,
                    "years_experience": years,
                    "bio": f"Dr. {first} {last} is a consultant in {spec.lower()} with {years} years of experience.",
                    "bio_ar": (
                        f"د. {first} {last} استشاري {specialties[spec].name_ar} "
                        f"بخبرة {years} سنة في التشخيص والعلاج والمتابعة."
                    ),
                    "consultation_fee": fee,
                    "clinic": clinic,
                    "phone": "+20 100 000 00" + str(years % 10),
                    "email": f"{username}@securecare-hospital.example",
                    "is_available": True,
                },
            )
            for label in [w.strip() for w in windows.split(",")]:
                day, start, end, duration, maximum = SCHEDULE_PLAN[label]
                DoctorSchedule.objects.update_or_create(
                    doctor=profile,
                    day_of_week=day,
                    start_time=start,
                    defaults={
                        "end_time": end,
                        "slot_duration": duration,
                        "max_appointments": maximum,
                        "is_active": True,
                    },
                )
        self.stdout.write(f"  doctors: {DoctorProfile.objects.count()}, schedules: {DoctorSchedule.objects.count()}")

        # --- patients ----------------------------------------------------
        patients = []
        for index, (username, first, last) in enumerate(
            [("omar.patient", "Omar", "Radwan"), ("salma.patient", "Salma", "Adel"),
             ("youssef.patient", "Youssef", "Kamal")],
            start=1,
        ):
            user, created = User.objects.get_or_create(
                username=username,
                defaults={
                    "first_name": first,
                    "last_name": last,
                    "email": f"{username}@example.com",
                    "role": User.Role.PATIENT,
                },
            )
            if created:
                user.set_password("Patient@2026")
                user.save()
            PatientProfile.objects.get_or_create(user=user)
            patients.append(user)
        self.stdout.write(f"  patients: {User.objects.filter(role=User.Role.PATIENT).count()}")

        # --- holidays ----------------------------------------------------
        year = timezone.localdate().year + 1
        holidays = [
            (timezone.localdate().replace(year=year, month=1, day=7), "Coptic Christmas", "عيد الميلاد المجيد"),
            (timezone.localdate().replace(year=year, month=1, day=25), "Police Day", "عيد الشرطة"),
            (timezone.localdate().replace(year=year, month=5, day=1), "Labour Day", "عيد العمال"),
        ]
        for day, name_en, name_ar in holidays:
            Holiday.objects.update_or_create(
                date=day, defaults={"name_en": name_en, "name_ar": name_ar, "is_active": True}
            )
        self.stdout.write(f"  holidays: {Holiday.objects.count()}")

        # --- sample appointments (created through the real booking service) ---
        if not Appointment.objects.exists():
            created_count = 0
            for patient in patients:
                for doctor in DoctorProfile.objects.all()[:3]:
                    for offset in range(1, 15):
                        day = timezone.localdate() + timedelta(days=offset)
                        from appointments.services import get_available_slots

                        slots = get_available_slots(doctor, day)
                        if not slots:
                            continue
                        start = slots[min(len(slots) - 1, created_count % len(slots))][0]
                        try:
                            appointment = book_appointment(
                                patient, doctor, day, start,
                                "Routine follow-up visit requested for the demo data.",
                            )
                        except BookingError:
                            continue
                        if created_count % 3 == 1:
                            appointment.status = Appointment.Status.APPROVED
                            appointment.save(update_fields=["status"])
                        elif created_count % 3 == 2:
                            appointment.status = Appointment.Status.COMPLETED
                            appointment.save(update_fields=["status"])
                        created_count += 1
                        break
                    if created_count >= 9:
                        break
                if created_count >= 9:
                    break
            self.stdout.write(f"  appointments: {Appointment.objects.count()}")

        # --- lab sample records -----------------------------------------
        for username, full_name, role, secret in LAB_USERS:
            LabUser.objects.update_or_create(
                username=username,
                defaults={"full_name": full_name, "role": role, "fake_secret": secret},
            )
        self.stdout.write(f"  lab sample records: {LabUser.objects.count()}")

        self.stdout.write(self.style.SUCCESS("Demo data ready."))
        self.stdout.write("  admin    : admin / Admin@SecureCare2026")
        self.stdout.write("  doctor   : dr.hassan / Doctor@2026")
        self.stdout.write("  patient  : omar.patient / Patient@2026")
