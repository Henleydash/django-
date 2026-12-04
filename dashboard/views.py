from django.contrib.auth.mixins import LoginRequiredMixin
from django.shortcuts import redirect
from django.views.generic import TemplateView

from .repositories import StatsRepository as Stats

PERIODS = [(7, "7 j"), (30, "30 j"), (90, "90 j"), (365, "1 an")]
PERIOD_LABELS = {7: "7 derniers jours", 30: "30 derniers jours", 90: "90 derniers jours", 365: "12 derniers mois"}


class HomeView(LoginRequiredMixin, TemplateView):
    """Accueil : tableau de bord pour un administrateur, menu des plats pour un client."""
    template_name = "dashboard/home.html"

    def dispatch(self, request, *args, **kwargs):
        if request.user.is_authenticated and not request.user.is_restaurant_admin:
            return redirect("menu:dish_list")
        return super().dispatch(request, *args, **kwargs)

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        raw = self.request.GET.get("days")
        days = int(raw) if raw in ("7", "30", "90", "365") else 30
        categories = Stats.revenue_by_category(days)
        statuses = Stats.sales_by_status(days)
        top = Stats.top_dishes(days)
        ctx.update(
            days=days, periods=PERIODS, period_label=PERIOD_LABELS[days],
            totals=Stats.totals(days), categories=categories, statuses=statuses,
            status_total=sum(s["value"] for s in statuses), top_dishes=top,
            recent_sales=Stats.recent_sales(),
        )
        ctx["charts"] = {
            "per_day": Stats.sales_per_day(days),
            "categories": categories, "statuses": statuses, "top": top,
        }
        return ctx
