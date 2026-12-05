from django.contrib import messages
from django.db.models import Q
from django.shortcuts import redirect
from django.urls import reverse_lazy
from django.views.generic import CreateView, DeleteView, DetailView, ListView, UpdateView

from accounts.mixins import AdminManagerRequiredMixin, AdminRequiredMixin
from accounts.models import User
from config.utils import querystring_without_page
from .forms import AdminCreateForm, AdminUpdateForm, ClientForm
from .models import Client


class SearchMixin:
    search_fields = ()

    def get_queryset(self):
        qs = super().get_queryset()
        q = self.request.GET.get("q", "").strip()
        if q:
            cond = Q()
            for f in self.search_fields:
                cond |= Q(**{f"{f}__icontains": q})
            qs = qs.filter(cond)
        return qs

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx["q"] = self.request.GET.get("q", "")
        ctx["qs"] = querystring_without_page(self.request)
        return ctx


# ----- Clients -----
class ClientListView(AdminRequiredMixin, SearchMixin, ListView):
    model = Client
    template_name = "clients/client_list.html"
    paginate_by = 10
    search_fields = ("first_name", "last_name", "email", "phone")


class ClientDetailView(AdminRequiredMixin, DetailView):
    model = Client
    template_name = "clients/client_detail.html"


class ClientCreateView(AdminRequiredMixin, CreateView):
    model = Client
    form_class = ClientForm
    template_name = "generic/form.html"
    success_url = reverse_lazy("clients:client_list")
    extra_context = {"title": "Ajouter un client", "back_url": reverse_lazy("clients:client_list")}


class ClientUpdateView(AdminRequiredMixin, UpdateView):
    model = Client
    form_class = ClientForm
    template_name = "generic/form.html"
    success_url = reverse_lazy("clients:client_list")
    extra_context = {"title": "Modifier le client", "back_url": reverse_lazy("clients:client_list")}


class ClientDeleteView(AdminRequiredMixin, DeleteView):
    model = Client
    template_name = "generic/confirm_delete.html"
    success_url = reverse_lazy("clients:client_list")
    extra_context = {"back_url": reverse_lazy("clients:client_list")}

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["sale_count"] = self.object.sales.count()
        return context


# ----- Administrateurs -----
class AdminListView(AdminManagerRequiredMixin, SearchMixin, ListView):
    model = User
    template_name = "clients/admin_list.html"
    paginate_by = 10
    search_fields = ("username", "first_name", "last_name", "email")

    def get_queryset(self):
        self.queryset = User.objects.filter(role=User.ROLE_ADMIN).order_by("username")
        return super().get_queryset()


class AdminCreateView(AdminManagerRequiredMixin, CreateView):
    model = User
    form_class = AdminCreateForm
    template_name = "generic/form.html"
    success_url = reverse_lazy("clients:admin_list")
    extra_context = {"title": "Ajouter un administrateur", "back_url": reverse_lazy("clients:admin_list")}


class AdminUpdateView(AdminManagerRequiredMixin, UpdateView):
    form_class = AdminUpdateForm
    template_name = "generic/form.html"
    success_url = reverse_lazy("clients:admin_list")
    extra_context = {"title": "Modifier l'administrateur", "back_url": reverse_lazy("clients:admin_list")}

    def get_queryset(self):
        return User.objects.filter(role=User.ROLE_ADMIN)


class AdminDeleteView(AdminManagerRequiredMixin, DeleteView):
    model = User
    template_name = "generic/confirm_delete.html"
    success_url = reverse_lazy("clients:admin_list")
    extra_context = {"back_url": reverse_lazy("clients:admin_list")}

    def get_queryset(self):
        return User.objects.filter(role=User.ROLE_ADMIN)

    def post(self, request, *args, **kwargs):
        if self.get_object() == request.user:
            messages.error(request, "Vous ne pouvez pas supprimer votre propre compte.")
            return redirect(self.success_url)
        return super().post(request, *args, **kwargs)
