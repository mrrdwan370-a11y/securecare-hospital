from django import forms
from django.utils.translation import gettext_lazy as _

from .models import ContactMessage

INPUT = {"class": "form-control"}


class ContactForm(forms.ModelForm):
    class Meta:
        model = ContactMessage
        fields = ("name", "email", "phone", "subject", "message")
        labels = {
            "name": _("Full name"),
            "email": _("Email"),
            "phone": _("Phone"),
            "subject": _("Subject"),
            "message": _("Message"),
        }
        widgets = {
            "name": forms.TextInput(attrs=INPUT),
            "email": forms.EmailInput(attrs=INPUT),
            "phone": forms.TextInput(attrs=INPUT),
            "subject": forms.TextInput(attrs=INPUT),
            "message": forms.Textarea(attrs={**INPUT, "rows": 4}),
        }
