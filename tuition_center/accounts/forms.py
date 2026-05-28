from django import forms
from .models import User
import re


# ===============================
# SIGNUP FORM
# ===============================
class SignupForm(forms.ModelForm):
    confirm_password = forms.CharField(widget=forms.PasswordInput)

    class Meta:
        model = User
        fields = ['username', 'email', 'phone', 'password', 'role']
        widgets = {
            'password': forms.PasswordInput()
        }

    def clean_phone(self):
        phone = self.cleaned_data.get('phone')
        if not re.match(r'^[0-9]{10}$', phone):
            raise forms.ValidationError("Phone must be 10 digits.")
        return phone

    def clean_password(self):
        password = self.cleaned_data.get('password')

        # Minimum 8 characters
        if len(password) < 8:
            raise forms.ValidationError("Password must be at least 8 characters long.")

        # At least one uppercase
        if not re.search(r'[A-Z]', password):
            raise forms.ValidationError("Password must contain at least one uppercase letter.")

        # At least one lowercase
        if not re.search(r'[a-z]', password):
            raise forms.ValidationError("Password must contain at least one lowercase letter.")

        # At least one number
        if not re.search(r'[0-9]', password):
            raise forms.ValidationError("Password must contain at least one number.")

        return password

    def clean(self):
        cleaned_data = super().clean()
        password = cleaned_data.get("password")
        confirm_password = cleaned_data.get("confirm_password")

        if password and confirm_password and password != confirm_password:
            raise forms.ValidationError("Passwords do not match.")

        return cleaned_data


# ===============================
# CHANGE PASSWORD FORM (NO OLD PASSWORD)
# ===============================
class ChangePasswordForm(forms.Form):
    new_password = forms.CharField(
        widget=forms.PasswordInput(attrs={'class': 'form-control'}),
        label="New Password"
    )
    confirm_password = forms.CharField(
        widget=forms.PasswordInput(attrs={'class': 'form-control'}),
        label="Confirm Password"
    )

    def clean_new_password(self):
        password = self.cleaned_data.get('new_password')

        # Minimum 8 characters
        if len(password) < 8:
            raise forms.ValidationError("Password must be at least 8 characters long.")

        # At least one uppercase
        if not re.search(r'[A-Z]', password):
            raise forms.ValidationError("Password must contain at least one uppercase letter.")

        # At least one lowercase
        if not re.search(r'[a-z]', password):
            raise forms.ValidationError("Password must contain at least one lowercase letter.")

        # At least one number
        if not re.search(r'[0-9]', password):
            raise forms.ValidationError("Password must contain at least one number.")

        return password

    def clean(self):
        cleaned_data = super().clean()
        new_password = cleaned_data.get("new_password")
        confirm_password = cleaned_data.get("confirm_password")

        if new_password and confirm_password and new_password != confirm_password:
            raise forms.ValidationError("Passwords do not match.")

        return cleaned_data
