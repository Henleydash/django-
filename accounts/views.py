from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.views import LoginView, LogoutView, PasswordChangeView
from django.contrib.auth.mixins import LoginRequiredMixin
from django.shortcuts import redirect
from django.urls import reverse_lazy
from django.views.generic import CreateView, UpdateView

from clients.models import Client
from .forms import LoginForm, ProfileForm, RegisterForm


class UserLoginView(LoginView):
    template_name = "accounts/login.html"
    authentication_form = LoginForm
    redirect_authenticated_user = True


class UserLogoutView(LogoutView):
    pass


class RegisterView(CreateView):
    form_class = RegisterForm
    template_name = "accounts/register.html"
    success_url = reverse_lazy("dashboard:home")

    def form_valid(self, form):
        user = form.save()  # rôle "client" par défaut
        Client.objects.create(
            user=user, first_name=user.first_name, last_name=user.last_name,
            email=user.email, phone=user.phone,
        )
        login(self.request, user)
        messages.success(self.request, "Compte créé avec succès.")
        return redirect(self.success_url)


class UserPasswordChangeView(PasswordChangeView):
    template_name = "generic/form.html"
    success_url = reverse_lazy("accounts:profile")
    extra_context = {"title": "Changer le mot de passe", "back_url": reverse_lazy("accounts:profile")}

    def form_valid(self, form):
        messages.success(self.request, "Mot de passe modifié.")
        return super().form_valid(form)


class ProfileView(LoginRequiredMixin, UpdateView):
    form_class = ProfileForm
    template_name = "accounts/profile.html"
    success_url = reverse_lazy("accounts:profile")

    def get_object(self, queryset=None):
        return self.request.user

    def form_valid(self, form):
        messages.success(self.request, "Profil mis à jour.")
        return super().form_valid(form)
