from core.forms import TranslatedLabelsMixin
"""Administrator forms for specialties, schedules, time off and holidays."""
from django import forms

from .models import DoctorSchedule, DoctorTimeOff, Holiday, Specialty

INPUT = {"class": "form-control"}
SELECT = {"class": "form-select"}


class SpecialtyForm(TranslatedLabelsMixin, forms.ModelForm):
    class Meta:
        model = Specialty
        fields = ("name_en", "name_ar", "slug", "description_en", "description_ar", "icon", "image", "is_active")
        widgets = {
            "name_en": forms.TextInput(attrs=INPUT),
            "name_ar": forms.TextInput(attrs=INPUT),
            "slug": forms.TextInput(attrs=INPUT),
            "description_en": forms.Textarea(attrs={**INPUT, "rows": 3}),
            "description_ar": forms.Textarea(attrs={**INPUT, "rows": 3}),
            "icon": forms.TextInput(attrs={**INPUT, "placeholder": "fa-heart-pulse"}),
            "is_active": forms.CheckboxInput(attrs={"class": "form-check-input"}),
        }


class DoctorScheduleForm(TranslatedLabelsMixin, forms.ModelForm):
    class Meta:
        model = DoctorSchedule
        fields = ("doctor", "day_of_week", "start_time", "end_time", "slot_duration",
                  "max_appointments", "is_active")
        widgets = {
            "doctor": forms.Select(attrs=SELECT),
            "day_of_week": forms.Select(attrs=SELECT),
            "start_time": forms.TimeInput(attrs={**INPUT, "type": "time"}),
            "end_time": forms.TimeInput(attrs={**INPUT, "type": "time"}),
            "slot_duration": forms.NumberInput(attrs=INPUT),
            "max_appointments": forms.NumberInput(attrs=INPUT),
            "is_active": forms.CheckboxInput(attrs={"class": "form-check-input"}),
        }


class DoctorTimeOffForm(TranslatedLabelsMixin, forms.ModelForm):
    class Meta:
        model = DoctorTimeOff
        fields = ("doctor", "start_date", "end_date", "kind", "note")
        widgets = {
            "doctor": forms.Select(attrs=SELECT),
            "start_date": forms.DateInput(attrs={**INPUT, "type": "date"}),
            "end_date": forms.DateInput(attrs={**INPUT, "type": "date"}),
            "kind": forms.Select(attrs=SELECT),
            "note": forms.TextInput(attrs=INPUT),
        }


class HolidayForm(TranslatedLabelsMixin, forms.ModelForm):
    class Meta:
        model = Holiday
        fields = ("date", "name_en", "name_ar", "is_active")
        widgets = {
            "date": forms.DateInput(attrs={**INPUT, "type": "date"}),
            "name_en": forms.TextInput(attrs=INPUT),
            "name_ar": forms.TextInput(attrs=INPUT),
            "is_active": forms.CheckboxInput(attrs={"class": "form-check-input"}),
        }
