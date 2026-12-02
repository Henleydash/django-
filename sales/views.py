from django.contrib import messages
from django.contrib.auth.decorators import login_required, user_passes_test
from django.db.models import Q
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse_lazy
from django.views.generic import DeleteView, DetailView, ListView

from accounts.mixins import AdminRequiredMixin
from config.utils import querystring_without_page
from .forms import SaleForm, SaleLineFormSet
from .models import Sale
from .services import save_sale


class SaleListView(AdminRequiredMixin, ListView):
    model = Sale
    template_name = "sales/sale_list.html"
    paginate_by = 10

    def get_queryset(self):
        qs = Sale.objects.select_related("client")
        q = self.request.GET.get("q", "").strip()
        status = self.request.GET.get("status")
        if q:
            qs = qs.filter(Q(client__first_name__icontains=q) | Q(client__last_name__icontains=q))
        if status:
            qs = qs.filter(status=status)
        if self.request.GET.get("date_from"):
            qs = qs.filter(date__date__gte=self.request.GET["date_from"])
        if self.request.GET.get("date_to"):
            qs = qs.filter(date__date__lte=self.request.GET["date_to"])
        return qs

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx["q"] = self.request.GET.get("q", "")
        ctx["status_choices"] = Sale.STATUS_CHOICES
        ctx["selected_status"] = self.request.GET.get("status", "")
        ctx["date_from"] = self.request.GET.get("date_from", "")
        ctx["date_to"] = self.request.GET.get("date_to", "")
        ctx["qs"] = querystring_without_page(self.request)
        return ctx


class SaleDetailView(AdminRequiredMixin, DetailView):
    model = Sale
    template_name = "sales/sale_detail.html"


class SaleDeleteView(AdminRequiredMixin, DeleteView):
    model = Sale
    template_name = "generic/confirm_delete.html"
    success_url = reverse_lazy("sales:sale_list")
    extra_context = {"back_url": reverse_lazy("sales:sale_list")}


def _sale_form_view(request, sale=None):
    form = SaleForm(request.POST or None, instance=sale)
    formset = SaleLineFormSet(request.POST or None, instance=sale)
    if request.method == "POST" and form.is_valid() and formset.is_valid():
        saved = save_sale(form, formset, request.user)
        messages.success(request, f"Vente #{saved.pk} enregistrée.")
        return redirect("sales:sale_detail", pk=saved.pk)
    return render(request, "sales/sale_form.html", {
        "form": form, "formset": formset,
        "title": "Modifier la vente" if sale else "Nouvelle vente",
    })


@login_required
@user_passes_test(lambda u: u.is_restaurant_admin)
def sale_create(request):
    return _sale_form_view(request)


@login_required
@user_passes_test(lambda u: u.is_restaurant_admin)
def sale_update(request, pk):
    return _sale_form_view(request, get_object_or_404(Sale, pk=pk))
