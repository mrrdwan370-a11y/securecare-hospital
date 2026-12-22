"""The Appointment model and its database-level safety constraints."""
from django.conf import settings
from django.core.exceptions import ValidationError
from django.db import models
from django.utils.translation import gettext_lazy as _
from django.db.models import F, Q
from django.urls import reverse

# Statuses that keep a time slot reserved. A cancelled or rejected appointment
# releases the slot immediately.
ACTIVE_STATUSES = ("pending", "approved", "completed")


class Appointment(models.Model):
    class Status(models.TextChoices):
        PENDING = "pending", _("Pending")
        APPROVED = "approved", _("Approved")
        REJECTED = "rejected", _("Rejected")
        CANCELLED = "cancelled", _("Cancelled")
        COMPLETED = "completed", _("Completed")

    patient = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="appointments",
        limit_choices_to={"role": "patient"},
    )
    doctor = models.ForeignKey(
        "accounts.DoctorProfile", on_delete=models.CASCADE, related_name="appointments"
    )
    date = models.DateField()
    start_time = models.TimeField()
    end_time = models.TimeField()
    reason = models.TextField(max_length=500)
    status = models.CharField(max_length=10, choices=Status.choices, default=Status.PENDING)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-date", "-start_time"]
        indexes = [
            models.Index(fields=["doctor", "date"], name="idx_appt_doctor_date"),
            models.Index(fields=["patient", "date"], name="idx_appt_patient_date"),
            models.Index(fields=["status"], name="idx_appt_status"),
        ]
        constraints = [
            # 1) The database itself refuses two active appointments for the same
            #    doctor at the same start time - the final guard against a race
            #    between two simultaneous requests.
            models.UniqueConstraint(
                fields=["doctor", "date", "start_time"],
                condition=Q(status__in=ACTIVE_STATUSES),
                name="unique_active_doctor_slot",
            ),
            # 2) A time range must make sense.
            models.CheckConstraint(
                check=Q(end_time__gt=F("start_time")), name="appointment_end_after_start"
            ),
        ]

    def __str__(self):
        return f"{self.patient.display_name} with {self.doctor.full_name} on {self.date} {self.start_time:%H:%M}"

    def get_absolute_url(self):
        return reverse("appointments:detail", kwargs={"pk": self.pk})

    @property
    def is_active(self):
        return self.status in ACTIVE_STATUSES

    @property
    def status_badge(self):
        return {
            "pending": "warning",
            "approved": "success",
            "rejected": "danger",
            "cancelled": "secondary",
            "completed": "info",
        }.get(self.status, "secondary")

    def clean(self):
        if self.start_time and self.end_time and self.end_time <= self.start_time:
            raise ValidationError({"end_time": "End time must be after the start time."})
