from core.forms import TranslatedLabelsMixin
"""The booking form: the slot list is built from the service layer, never from
data posted by the browser."""
from django import forms
from django.utils.translation import gettext_lazy as _

from .services import get_available_slots

INPUT = {"class": "form-control"}


class BookingForm(TranslatedLabelsMixin, forms.Form):
    date = forms.DateField(widget=forms.HiddenInput)
    start_time = forms.ChoiceField(
        choices=[], widget=forms.RadioSelect(attrs={"class": "slot-radio"})
    )
    reason = forms.CharField(
        label=_("Reason for the visit"),
        min_length=10,
        max_length=500,
        widget=forms.Textarea(
            attrs={**INPUT, "rows": 3, "placeholder": _("Describe your symptoms or the reason for the visit")}
        ),
    )

    def __init__(self, *args, doctor=None, day=None, **kwargs):
        super().__init__(*args, **kwargs)
        self.doctor = doctor
        self.day = day
        slots = get_available_slots(doctor, day) if (doctor and day) else []
        self.fields["start_time"].choices = [
            (start.strftime("%H:%M"), f"{start.strftime('%I:%M %p')} - {end.strftime('%I:%M %p')}")
            for start, end in slots
        ]
        self.fields["date"].initial = day
