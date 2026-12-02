from django import forms
from django.contrib.auth.forms import UserCreationForm

from accounts.models import User
from config.forms import BootstrapMixin
from .models import Client


class ClientForm(BootstrapMixin, forms.ModelForm):
    class Meta:
        model = Client
        fields = ("first_name", "last_name", "email", "phone", "address")


class AdminUpdateForm(BootstrapMixin, forms.ModelForm):
    class Meta:
        model = User
        fields = ("first_name", "last_name", "email", "phone")


class AdminCreateForm(BootstrapMixin, UserCreationForm):
    class Meta:
        model = User
        fields = ("username", "first_name", "last_name", "email", "phone")

    def save(self, commit=True):
        user = super().save(commit=False)
        user.role = User.ROLE_ADMIN
        user.is_staff = True
        if commit:
            user.save()
        return user
