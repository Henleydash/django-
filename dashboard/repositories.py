"""Repository : toutes les requêtes statistiques au même endroit."""
from datetime import timedelta

from django.db.models import Count, F, Sum
from django.db.models.functions import TruncDate
from django.utils import timezone

from clients.models import Client
from sales.models import Sale, SaleLine

PAID = {"status": "paid"}


class StatsRepository:
    @staticmethod
    def totals():
        paid = Sale.objects.filter(**PAID)
        return {
            "revenue": paid.aggregate(t=Sum("total"))["t"] or 0,
            "sales_count": paid.count(),
            "clients_count": Client.objects.count(),
        }

    @staticmethod
    def sales_per_day(days=30):
        since = timezone.now() - timedelta(days=days)
        rows = (Sale.objects.filter(date__gte=since, **PAID)
                .annotate(day=TruncDate("date")).values("day")
                .annotate(total=Sum("total")).order_by("day"))
        return [{"label": r["day"].strftime("%d/%m"), "value": int(r["total"])} for r in rows]

    @staticmethod
    def top_dishes(limit=5):
        rows = (SaleLine.objects.filter(sale__status="paid")
                .values("dish__name").annotate(qty=Sum("quantity"))
                .order_by("-qty")[:limit])
        return [{"label": r["dish__name"], "value": r["qty"]} for r in rows]

    @staticmethod
    def revenue_by_category():
        rows = (SaleLine.objects.filter(sale__status="paid")
                .values("dish__category__name")
                .annotate(total=Sum(F("quantity") * F("unit_price"))).order_by("-total"))
        return [{"label": r["dish__category__name"], "value": int(r["total"])} for r in rows]

    @staticmethod
    def sales_by_status():
        rows = Sale.objects.values("status").annotate(n=Count("id"))
        names = dict(Sale.STATUS_CHOICES)
        return [{"label": names[r["status"]], "value": r["n"]} for r in rows]
