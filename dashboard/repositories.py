"""Repository : toutes les requêtes statistiques au même endroit."""
from datetime import timedelta

from django.conf import settings
from django.db.models import Count, F, Sum
from django.db.models.functions import TruncDate
from django.utils import timezone

from clients.models import Client
from sales.models import Sale, SaleLine

PALETTE = ["#5b3a63", "#ec8a5a", "#d9cfcc", "#b8c9d6", "#0f9d8a", "#f5b21b"]
STATUS_COLORS = {"paid": "#ec8a5a", "pending": "#5b3a63", "cancelled": "#d9cfcc"}


def _since(days):
    return timezone.now() - timedelta(days=days)


def _sum(qs, field="total"):
    return int(qs.aggregate(t=Sum(field))["t"] or 0)


class StatsRepository:
    @staticmethod
    def totals(days=30):
        paid = Sale.objects.filter(status="paid")
        current = paid.filter(date__gte=_since(days))
        previous = paid.filter(date__gte=_since(2 * days), date__lt=_since(days))
        revenue, before, count = _sum(current), _sum(previous), current.count()
        return {
            "revenue": revenue,
            "sales_count": count,
            "avg_ticket": revenue // count if count else 0,
            "clients_count": Client.objects.count(),
            "pending_amount": _sum(Sale.objects.filter(status="pending", date__gte=_since(days))),
            "change": round((revenue - before) * 100 / before, 1) if before else None,  # variation vs période précédente
        }

    @staticmethod
    def sales_per_day(days=30):
        today = timezone.localdate()
        start = today - timedelta(days=days - 1)
        rows = (Sale.objects.filter(status="paid", date__date__gte=start)
                .annotate(day=TruncDate("date")).values("day").annotate(t=Sum("total")))
        by_day = {r["day"]: int(r["t"]) for r in rows}
        return [{"label": (start + timedelta(days=i)).strftime("%d/%m"),
                 "value": by_day.get(start + timedelta(days=i), 0)} for i in range(days)]

    @staticmethod
    def revenue_by_category(days=30):
        rows = (SaleLine.objects.filter(sale__status="paid", sale__date__gte=_since(days))
                .values("dish__category__name")
                .annotate(total=Sum(F("quantity") * F("unit_price"))).order_by("-total"))
        total = sum(int(r["total"]) for r in rows)
        return [{"label": r["dish__category__name"], "value": int(r["total"]),
                 "pct": round(int(r["total"]) * 100 / total) if total else 0,
                 "color": PALETTE[i % len(PALETTE)]} for i, r in enumerate(rows)]

    @staticmethod
    def sales_by_status(days=30):
        names = dict(Sale.STATUS_CHOICES)
        rows = Sale.objects.filter(date__gte=_since(days)).values("status").annotate(n=Count("id"))
        counts = {r["status"]: r["n"] for r in rows}
        total = sum(counts.values())
        return [{"key": k, "label": names[k], "value": counts.get(k, 0),
                 "pct": round(counts.get(k, 0) * 100 / total) if total else 0,
                 "color": STATUS_COLORS[k]} for k in ("paid", "pending", "cancelled")]

    @staticmethod
    def top_dishes(days=30, limit=5):
        rows = (SaleLine.objects.filter(sale__status="paid", sale__date__gte=_since(days))
                .values("dish__name", "dish__image")
                .annotate(qty=Sum("quantity"), revenue=Sum(F("quantity") * F("unit_price")))
                .order_by("-qty")[:limit])
        media = "/" + settings.MEDIA_URL.strip("/") + "/"
        return [{"label": r["dish__name"], "value": r["qty"], "revenue": int(r["revenue"]),
                 "image": media + r["dish__image"] if r["dish__image"] else ""} for r in rows]

    @staticmethod
    def recent_sales(limit=4):
        return Sale.objects.select_related("client").order_by("-date")[:limit]
