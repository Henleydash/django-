from django.contrib.auth.mixins import LoginRequiredMixin
from django.views.generic import TemplateView

from accounts.mixins import AdminRequiredMixin
from menu.models import Category, Dish
from .repositories import StatsRepository as Stats


class HomeView(LoginRequiredMixin, TemplateView):
    """Accueil = menu des plats (tout le monde)."""
    template_name = "dashboard/home.html"

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx["dishes"] = Dish.objects.filter(is_archived=False).select_related("category")
        ctx["categories"] = Category.objects.filter(dishes__is_archived=False).distinct()
        return ctx


class StatsView(AdminRequiredMixin, TemplateView):
    """Page Statistiques (administrateurs)."""
    template_name = "dashboard/stats.html"

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        days = self.request.GET.get("days")
        days = int(days) if days in ("7", "30", "90", "365") else 30
        ctx["days"] = days
        ctx["totals"] = Stats.totals()
        ctx["charts"] = {
            "per_day": Stats.sales_per_day(days),
            "top_dishes": Stats.top_dishes(),
            "by_category": Stats.revenue_by_category(),
            "by_status": Stats.sales_by_status(),
        }
        return ctx
