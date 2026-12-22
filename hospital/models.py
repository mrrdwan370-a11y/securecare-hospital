"""Specialties, weekly schedules, time off and hospital holidays."""
from django.core.exceptions import ValidationError
from django.db import models
from django.utils.translation import gettext_lazy as _
from django.db.models import F, Q
from django.urls import reverse

WEEKDAYS = [
    (0, _("Monday")),
    (1, _("Tuesday")),
    (2, _("Wednesday")),
    (3, _("Thursday")),
    (4, _("Friday")),
    (5, _("Saturday")),
    (6, _("Sunday")),
]
WEEKDAY_AR = {
    0: "الإثنين",
    1: "الثلاثاء",
    2: "الأربعاء",
    3: "الخميس",
    4: "الجمعة",
    5: "السبت",
    6: "الأحد",
}


class Specialty(models.Model):
    """A medical specialty. Never hardcoded in templates: everything is data."""

    name_en = models.CharField(max_length=80, unique=True)
    name_ar = models.CharField(max_length=80, unique=True)
    slug = models.SlugField(max_length=90, unique=True)
    description_en = models.TextField(max_length=500, blank=True)
    description_ar = models.TextField(max_length=500, blank=True)
    icon = models.CharField(
        max_length=60,
        default="fa-stethoscope",
        help_text="Font Awesome class, e.g. fa-heart-pulse",
    )
    image = models.ImageField(upload_to="specialties/", blank=True, null=True)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["name_en"]
        verbose_name_plural = "Specialties"

    def __str__(self):
        return self.name_en

    def get_absolute_url(self):
        return reverse("hospital:specialty_detail", kwargs={"slug": self.slug})



    @property
    def display_name(self):
        """Name in the interface language, falling back to English when empty."""
        from django.utils.translation import get_language

        if get_language() == "ar" and self.name_ar:
            return self.name_ar
        return self.name_en

class DoctorSchedule(models.Model):
    """One weekly working window for one doctor."""

    doctor = models.ForeignKey(
        "accounts.DoctorProfile", on_delete=models.CASCADE, related_name="schedules"
    )
    day_of_week = models.PositiveSmallIntegerField(choices=WEEKDAYS)
    start_time = models.TimeField()
    end_time = models.TimeField()
    slot_duration = models.PositiveSmallIntegerField(
        default=30, help_text="Length of one appointment in minutes"
    )
    max_appointments = models.PositiveSmallIntegerField(
        default=16, help_text="Maximum appointments in this working window"
    )
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["doctor", "day_of_week", "start_time"]
        constraints = [
            models.CheckConstraint(
                check=Q(end_time__gt=F("start_time")), name="schedule_end_after_start"
            ),
            models.CheckConstraint(
                check=Q(slot_duration__gte=10) & Q(slot_duration__lte=240),
                name="schedule_slot_duration_range",
            ),
            models.UniqueConstraint(
                fields=["doctor", "day_of_week", "start_time"],
                name="unique_doctor_schedule_window",
            ),
        ]

    def __str__(self):
        return f"{self.doctor.full_name} - {self.get_day_of_week_display()} {self.start_time:%H:%M}-{self.end_time:%H:%M}"

    @property
    def day_ar(self):
        return WEEKDAY_AR.get(self.day_of_week, "")

    def clean(self):
        if self.start_time and self.end_time and self.end_time <= self.start_time:
            raise ValidationError({"end_time": "End time must be after the start time."})
        if self.slot_duration and (self.slot_duration < 10 or self.slot_duration > 240):
            raise ValidationError({"slot_duration": "Slot duration must be between 10 and 240 minutes."})


class DoctorTimeOff(models.Model):
    """Vacation, temporary schedule change or emergency absence."""

    class Kind(models.TextChoices):
        VACATION = "vacation", "Vacation"
        TEMPORARY = "temporary", "Temporary schedule change"
        EMERGENCY = "emergency", "Emergency absence"

    doctor = models.ForeignKey(
        "accounts.DoctorProfile", on_delete=models.CASCADE, related_name="time_off"
    )
    start_date = models.DateField()
    end_date = models.DateField()
    kind = models.CharField(max_length=12, choices=Kind.choices, default=Kind.VACATION)
    note = models.CharField(max_length=200, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-start_date"]
        constraints = [
            models.CheckConstraint(
                check=Q(end_date__gte=F("start_date")), name="time_off_end_after_start"
            )
        ]

    def __str__(self):
        return f"{self.doctor.full_name} off {self.start_date} to {self.end_date}"

    def clean(self):
        if self.start_date and self.end_date and self.end_date < self.start_date:
            raise ValidationError({"end_date": "End date cannot be before the start date."})


class Holiday(models.Model):
    """A hospital-wide holiday: no appointments on that date at all."""

    date = models.DateField(unique=True)
    name_en = models.CharField(max_length=100)
    name_ar = models.CharField(max_length=100, blank=True)
    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ["date"]

    def __str__(self):
        return f"{self.date} - {self.name_en}"
