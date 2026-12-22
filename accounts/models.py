"""User model and the two role profiles (patient / doctor)."""
from django.contrib.auth.models import AbstractUser
from django.core.validators import RegexValidator
from django.db import models
from django.templatetags.static import static
from django.utils.translation import gettext_lazy as _


class User(AbstractUser):
    """One login table for all three roles.

    Django's own ``is_staff`` / ``is_superuser`` flags are kept untouched: the
    application's authorisation is driven by ``role``, and only an
    administrator has ``is_staff`` (needed for the Django admin site).
    """

    class Role(models.TextChoices):
        PATIENT = "patient", _("Patient")
        DOCTOR = "doctor", _("Doctor")
        ADMIN = "admin", _("Administrator")

    role = models.CharField(max_length=10, choices=Role.choices, default=Role.PATIENT)
    phone = models.CharField(
        max_length=20,
        blank=True,
        validators=[RegexValidator(r"^[0-9+\-\s()]{7,20}$", "Enter a valid phone number.")],
    )

    class Meta:
        ordering = ["-date_joined"]

    def __str__(self):
        return f"{self.get_full_name() or self.username} ({self.get_role_display()})"

    @property
    def display_name(self):
        return self.get_full_name() or self.username

    @property
    def is_patient(self):
        return self.role == self.Role.PATIENT

    @property
    def is_doctor(self):
        return self.role == self.Role.DOCTOR

    @property
    def is_administrator(self):
        return self.role == self.Role.ADMIN

    def save(self, *args, **kwargs):
        # An administrator must be able to open the Django admin site; a
        # patient or a doctor must never be staff.
        if self.role == self.Role.ADMIN:
            self.is_staff = True
        else:
            self.is_staff = False
            self.is_superuser = False
        super().save(*args, **kwargs)


class PatientProfile(models.Model):
    """Extra information for a patient. Deliberately minimal: no medical
    history is stored, only what booking needs."""

    GENDER_CHOICES = [("F", "Female"), ("M", "Male"), ("O", "Prefer not to say")]

    user = models.OneToOneField(
        User,
        on_delete=models.CASCADE,
        related_name="patient_profile",
        limit_choices_to={"role": User.Role.PATIENT},
    )
    date_of_birth = models.DateField(null=True, blank=True)
    gender = models.CharField(max_length=1, choices=GENDER_CHOICES, blank=True)
    address = models.CharField(max_length=255, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "Patient profile"
        verbose_name_plural = "Patient profiles"

    def __str__(self):
        return f"Patient: {self.user.display_name}"


# Portraits that ship with the project in static/img/doctors/. The demo doctors
# created by "manage.py seed_demo" have no uploaded photo, so their cards fall
# back to these files: a fresh clone shows real portraits with no media folder.
BUNDLED_DOCTOR_PHOTOS = {
    "dr.hassan": "img/doctors/dr-hassan.jpg",
    "dr.mona": "img/doctors/dr-mona.jpg",
    "dr.adel": "img/doctors/dr-adel.jpg",
    "dr.sara": "img/doctors/dr-sara.jpg",
    "dr.karim": "img/doctors/dr-karim.jpg",
    "dr.nour": "img/doctors/dr-nour.jpg",
    "dr.tarek": "img/doctors/dr-tarek.jpg",
    "dr.hala": "img/doctors/dr-hala.jpg",
}


class DoctorProfile(models.Model):
    """Public doctor profile plus the link to the doctor's login account."""

    user = models.OneToOneField(
        User,
        on_delete=models.CASCADE,
        related_name="doctor_profile",
        limit_choices_to={"role": User.Role.DOCTOR},
    )
    specialty = models.ForeignKey(
        "hospital.Specialty", on_delete=models.PROTECT, related_name="doctors"
    )
    qualification = models.CharField(max_length=150, help_text="e.g. MD, PhD - Cairo University")
    years_experience = models.PositiveSmallIntegerField(default=0)
    bio = models.TextField(max_length=800, blank=True)
    bio_ar = models.TextField(
        max_length=800, blank=True, default="", verbose_name="bio in Arabic"
    )
    consultation_fee = models.DecimalField(max_digits=7, decimal_places=2, default=0)
    clinic = models.CharField(max_length=120, help_text="Clinic or department name")
    phone = models.CharField(max_length=20, blank=True)
    email = models.EmailField(blank=True)
    photo = models.ImageField(upload_to="doctors/", blank=True, null=True)
    is_available = models.BooleanField(
        default=True, help_text="Uncheck to hide the doctor from booking (on leave, etc.)"
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["user__first_name", "user__last_name"]
        verbose_name = "Doctor profile"
        verbose_name_plural = "Doctor profiles"

    def __str__(self):
        return f"Dr. {self.user.display_name} - {self.specialty.name_en}"

    @property
    def full_name(self):
        return f"Dr. {self.user.display_name}"

    @property
    def photo_url(self):
        """The uploaded photo when there is one, else the bundled portrait."""
        if self.photo:
            return self.photo.url
        bundled = BUNDLED_DOCTOR_PHOTOS.get((self.user.username or "").lower())
        return static(bundled) if bundled else ""
