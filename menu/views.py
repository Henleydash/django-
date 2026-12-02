from django.contrib import messages
from django.contrib.auth.mixins import LoginRequiredMixin
from django.db.models import Q
from django.shortcuts import redirect
from django.urls import reverse_lazy
from django.views.generic import CreateView, DeleteView, ListView, UpdateView

from accounts.mixins import AdminRequiredMixin
from .forms import CategoryForm, DishForm
from .models import Category, Dish


class DishListView(LoginRequiredMixin, ListView):
    """Menu visible par tous les utilisateurs connectés, avec recherche + filtre."""
    model = Dish
    template_name = "menu/dish_list.html"

    def get_queryset(self):
        qs = Dish.objects.select_related("category")
        q = self.request.GET.get("q", "").strip()
        cat = self.request.GET.get("category")
        if q:
            qs = qs.filter(Q(name__icontains=q) | Q(description__icontains=q))
        if cat:
            qs = qs.filter(category_id=cat)
        return qs

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx["categories"] = Category.objects.all()
        ctx["q"] = self.request.GET.get("q", "")
        ctx["selected_category"] = self.request.GET.get("category", "")
        return ctx


class DishCreateView(AdminRequiredMixin, CreateView):
    model = Dish
    form_class = DishForm
    template_name = "generic/form.html"
    success_url = reverse_lazy("menu:dish_list")
    extra_context = {"title": "Ajouter un plat", "back_url": reverse_lazy("menu:dish_list")}


class DishUpdateView(AdminRequiredMixin, UpdateView):
    model = Dish
    form_class = DishForm
    template_name = "generic/form.html"
    success_url = reverse_lazy("menu:dish_list")
    extra_context = {"title": "Modifier le plat", "back_url": reverse_lazy("menu:dish_list")}


class DishDeleteView(AdminRequiredMixin, DeleteView):
    model = Dish
    template_name = "generic/confirm_delete.html"
    success_url = reverse_lazy("menu:dish_list")
    extra_context = {"back_url": reverse_lazy("menu:dish_list")}

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        n = self.object.saleline_set.count()
        if n:
            ctx["note"] = (f"Ce plat figure dans {n} ligne(s) de vente : il sera retiré du menu, "
                           "mais il restera visible dans l'historique des ventes.")
        return ctx

    def form_valid(self, form):
        dish = self.object
        if dish.saleline_set.exists():
            # déjà vendu : on le retire du menu sans toucher aux ventes
            dish.is_archived = True
            dish.available = False
            dish.save(update_fields=["is_archived", "available"])
            messages.success(self.request, f"« {dish.name} » a été retiré du menu. Les ventes enregistrées sont conservées.")
            return redirect(self.success_url)
        return super().form_valid(form)  # jamais vendu : suppression définitive


class CategoryListView(AdminRequiredMixin, ListView):
    model = Category
    template_name = "menu/category_list.html"

    def get_queryset(self):
        qs = Category.objects.all()
        q = self.request.GET.get("q", "").strip()
        return qs.filter(name__icontains=q) if q else qs

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx["q"] = self.request.GET.get("q", "")
        return ctx


class CategoryCreateView(AdminRequiredMixin, CreateView):
    model = Category
    form_class = CategoryForm
    template_name = "generic/form.html"
    success_url = reverse_lazy("menu:category_list")
    extra_context = {"title": "Nouvelle catégorie", "back_url": reverse_lazy("menu:category_list")}


class CategoryUpdateView(AdminRequiredMixin, UpdateView):
    model = Category
    form_class = CategoryForm
    template_name = "generic/form.html"
    success_url = reverse_lazy("menu:category_list")
    extra_context = {"title": "Modifier la catégorie", "back_url": reverse_lazy("menu:category_list")}


class CategoryDeleteView(AdminRequiredMixin, DeleteView):
    model = Category
    template_name = "generic/confirm_delete.html"
    success_url = reverse_lazy("menu:category_list")
    extra_context = {"back_url": reverse_lazy("menu:category_list")}

    def form_valid(self, form):
        try:
            return super().form_valid(form)
        except Exception:
            messages.error(self.request, "Impossible : cette catégorie contient des plats.")
            return self.render_to_response(self.get_context_data())
