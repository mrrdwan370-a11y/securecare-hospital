from core.forms import TranslatedLabelsMixin
"""Administrator forms: doctor accounts and profile data in one form."""
from django import forms
from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError

from accounts.models import DoctorProfile, User

INPUT = {"class": "form-control"}
SELECT = {"class": "form-select"}


class DoctorForm(TranslatedLabelsMixin, forms.ModelForm):
    """Creates or edits a doctor: the login account and the profile together."""

    username = forms.CharField(max_length=150, widget=forms.TextInput(attrs=INPUT))
    first_name = forms.CharField(max_length=50, widget=forms.TextInput(attrs=INPUT))
    last_name = forms.CharField(max_length=50, widget=forms.TextInput(attrs=INPUT))
    account_email = forms.EmailField(
        required=False, widget=forms.EmailInput(attrs=INPUT),
        help_text="Used to sign in and to receive notifications.",
    )
    password = forms.CharField(
        required=False,
        widget=forms.PasswordInput(attrs=INPUT, render_value=False),
        help_text="Required for a new doctor. Leave empty to keep the current password.",
    )

    class Meta:
        model = DoctorProfile
        fields = (
            "specialty", "qualification", "years_experience", "bio",
            "consultation_fee", "clinic", "phone", "email", "photo", "is_available",
        )
        widgets = {
            "specialty": forms.Select(attrs=SELECT),
            "qualification": forms.TextInput(attrs=INPUT),
            "years_experience": forms.NumberInput(attrs=INPUT),
            "bio": forms.Textarea(attrs={**INPUT, "rows": 3}),
            "consultation_fee": forms.NumberInput(attrs=INPUT),
            "clinic": forms.TextInput(attrs=INPUT),
            "phone": forms.TextInput(attrs=INPUT),
            "email": forms.EmailInput(attrs=INPUT),
            "is_available": forms.CheckboxInput(attrs={"class": "form-check-input"}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        if self.instance and self.instance.pk:
            user = self.instance.user
            self.fields["username"].initial = user.username
            self.fields["first_name"].initial = user.first_name
            self.fields["last_name"].initial = user.last_name
            self.fields["account_email"].initial = user.email

    def clean_username(self):
        username = self.cleaned_data["username"].strip()
        qs = User.objects.filter(username__iexact=username)
        if self.instance and self.instance.pk:
            qs = qs.exclude(pk=self.instance.user_id)
        if qs.exists():
            raise ValidationError(_("This username is already taken."))
        return username

    def clean_password(self):
        password = self.cleaned_data.get("password") or ""
        if not (self.instance and self.instance.pk) and not password:
            raise ValidationError(_("A password is required for a new doctor account."))
        if password:
            validate_password(password)
        return password

    def save(self, commit=True):
        data = self.cleaned_data
        if self.instance and self.instance.pk:
            profile = self.instance
            user = profile.user
        else:
            user = User(role=User.Role.DOCTOR)
            profile = DoctorProfile()

        user.username = data["username"]
        user.first_name = data["first_name"]
        user.last_name = data["last_name"]
        user.email = data.get("account_email", "")
        user.role = User.Role.DOCTOR          # a doctor form can never create an admin
        user.is_staff = False
        user.is_superuser = False
        if data.get("password"):
            user.set_password(data["password"])

        if commit:
            user.save()
            profile.user = user
            profile.specialty = data["specialty"]
            profile.qualification = data["qualification"]
            profile.years_experience = data["years_experience"]
            profile.bio = data.get("bio", "")
            profile.consultation_fee = data["consultation_fee"]
            profile.clinic = data["clinic"]
            profile.phone = data.get("phone", "")
            profile.email = data.get("email", "")
            if data.get("photo"):
                profile.photo = data["photo"]
            profile.is_available = data["is_available"]
            profile.save()
        return profile
