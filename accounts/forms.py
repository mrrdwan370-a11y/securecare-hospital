from core.forms import TranslatedLabelsMixin
"""Registration, login and profile forms."""
from django import forms
from django.utils.translation import gettext_lazy as _
from django.contrib.auth.forms import AuthenticationForm, UserCreationForm

from .models import PatientProfile, User

INPUT = {"class": "form-control"}
SELECT = {"class": "form-select"}


class PatientRegistrationForm(TranslatedLabelsMixin, UserCreationForm):
    """Self-service registration. Always creates a PATIENT - the role field is
    never taken from the request, so nobody can register as an administrator."""

    first_name = forms.CharField(max_length=50, widget=forms.TextInput(attrs=INPUT))
    last_name = forms.CharField(max_length=50, widget=forms.TextInput(attrs=INPUT))
    email = forms.EmailField(widget=forms.EmailInput(attrs=INPUT))
    phone = forms.CharField(
        max_length=20,
        required=False,
        widget=forms.TextInput(attrs={**INPUT, "placeholder": "01xxxxxxxxx"}),
    )

    class Meta:
        model = User
        fields = ("username", "first_name", "last_name", "email", "phone")
        labels = {
            "username": _("Username"),
            "first_name": _("First name"),
            "last_name": _("Last name"),
            "email": _("Email"),
            "phone": _("Phone"),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for name in ("username", "password1", "password2"):
            self.fields[name].widget.attrs.update(INPUT)
        self.fields["username"].help_text = _("Letters, digits and @/./+/-/_ only.")
        self.fields["password1"].help_text = _("At least 8 characters, not a common password.")

    def clean_email(self):
        email = self.cleaned_data["email"].lower().strip()
        if User.objects.filter(email__iexact=email).exists():
            raise forms.ValidationError(_("An account with this email already exists."))
        return email

    def save(self, commit=True):
        user = super().save(commit=False)
        user.role = User.Role.PATIENT          # fixed, not user-controlled
        user.email = self.cleaned_data["email"]
        user.phone = self.cleaned_data.get("phone", "")
        if commit:
            user.save()
            PatientProfile.objects.create(user=user)
        return user


class SecureAuthenticationForm(TranslatedLabelsMixin, AuthenticationForm):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["username"].widget.attrs.update(INPUT)
        self.fields["password"].widget.attrs.update(INPUT)


class PatientProfileForm(TranslatedLabelsMixin, forms.ModelForm):
    phone = forms.CharField(max_length=20, required=False, widget=forms.TextInput(attrs=INPUT))

    class Meta:
        model = PatientProfile
        fields = ("date_of_birth", "gender", "address")
        labels = {
            "date_of_birth": _("Date of birth"),
            "gender": _("Gender"),
            "address": _("Address"),
        }
        widgets = {
            "date_of_birth": forms.DateInput(attrs={**INPUT, "type": "date"}),
            "gender": forms.Select(attrs=SELECT),
            "address": forms.TextInput(attrs=INPUT),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        if self.instance and self.instance.pk:
            self.fields["phone"].initial = self.instance.user.phone

    def save(self, commit=True):
        profile = super().save(commit=commit)
        if commit:
            profile.user.phone = self.cleaned_data.get("phone", "")
            profile.user.save(update_fields=["phone"])
        return profile
