from django import forms
from django.forms.utils import pretty_name
from django.utils.translation import gettext_lazy as _

from .models import ContactMessage

INPUT = {"class": "form-control"}


class TranslatedLabelsMixin:
    """Show every field label, help text and choice in the reader's language.

    The labels come from model verbose names and from Django's own field
    defaults, so they are plain English strings. Translating them once here
    covers every form in the project instead of wrapping each field.
    """

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for name, field in self.fields.items():
            label = field.label or pretty_name(name)
            field.label = _(str(label))
            if field.help_text:
                field.help_text = _(str(field.help_text))
            choices = getattr(field, "choices", None)
            if choices:
                field.choices = [(value, _(str(label)) if label else label) for value, label in choices]


class ContactForm(TranslatedLabelsMixin, forms.ModelForm):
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
