import io
import random
import unicodedata
from datetime import timedelta

from django.core.files.base import ContentFile
from django.core.management.base import BaseCommand
from django.utils import timezone
from PIL import Image, ImageDraw, ImageFont

from accounts.models import User
from clients.models import Client
from menu.models import Category, Dish
from sales.models import Sale, SaleLine

PALETTE = ["#f59e0b", "#10b981", "#ef4444", "#3b82f6", "#8b5cf6", "#ec4899", "#14b8a6", "#f97316"]


def placeholder_image(text, color):
    """Image d'illustration simple (assiette + nom du plat).
    À remplacer par de vraies photos via le bouton « Modifier » du menu."""
    text = unicodedata.normalize("NFKD", text).encode("ascii", "ignore").decode()  # police par défaut sans accents
    w, h = 600, 400
    img = Image.new("RGB", (w, h), color)
    d = ImageDraw.Draw(img)
    d.ellipse((w / 2 - 110, 40, w / 2 + 110, 260), fill="white")
    d.ellipse((w / 2 - 80, 70, w / 2 + 80, 230), fill=color)
    font = ImageFont.load_default(size=34)
    tw = d.textlength(text, font=font)
    d.text(((w - tw) / 2, 310), text, fill="white", font=font)
    buf = io.BytesIO()
    img.save(buf, "JPEG", quality=85)
    return ContentFile(buf.getvalue())


class Command(BaseCommand):
    help = "Crée des données de démonstration avec images (admin / admin1234 et client / client1234)."

    def handle(self, *args, **opts):
        admin, created = User.objects.get_or_create(
            username="admintest", defaults={"role": "admin", "is_staff": True, "is_superuser": True})
        if created:
            admin.set_password("Qwerty2026")
            admin.save()

        demo, made = User.objects.get_or_create(
            username="client", defaults={"role": "client", "first_name": "Awa", "last_name": "Ouedraogo"})
        if made:
            demo.set_password("client1234")
            demo.save()
            Client.objects.get_or_create(user=demo, defaults={"first_name": "Awa", "last_name": "Ouedraogo"})

        data = {
            "Plats": [("Riz gras", 1500), ("Tô sauce gombo", 1200), ("Poulet braisé", 3000), ("Attiéké poisson", 2000)],
            "Boissons": [("Bissap", 500), ("Gingembre", 500), ("Eau minérale", 300)],
            "Desserts": [("Salade de fruits", 800), ("Beignets", 400)],
        }
        dishes = []
        for cat_name, items in data.items():
            cat, _ = Category.objects.get_or_create(name=cat_name)
            for name, price in items:
                d, _ = Dish.objects.get_or_create(name=name, defaults={"price": price, "category": cat})
                if not d.image:
                    d.image.save(f"{d.pk}.jpg", placeholder_image(name, random.choice(PALETTE)))
                dishes.append(d)

        clients = [Client.objects.get_or_create(first_name=f, last_name=l, defaults={"phone": "70000000"})[0]
                   for f, l in [("Awa", "Ouedraogo"), ("Ibrahim", "Sawadogo"), ("Fatou", "Traore"), ("Moussa", "Kabore")]]

        demo_users = User.objects.filter(username__in=["admin", "admintest"])
        while Sale.objects.filter(created_by__in=demo_users).count() < 40:
            sale = Sale.objects.create(client=random.choice(clients), created_by=admin,
                                       status=random.choice(["paid"] * 4 + ["pending", "cancelled"]))
            Sale.objects.filter(pk=sale.pk).update(date=timezone.now() - timedelta(days=random.randint(0, 29)))
            for d in random.sample(dishes, random.randint(1, 3)):
                SaleLine.objects.create(
                    sale=sale,
                    dish=d,
                    quantity=random.randint(1, 3),
                    unit_price=d.price,
                )
            sale.recompute_total()

        demo_users = User.objects.filter(username__in=["admin", "admintest"])
        for sale in Sale.objects.filter(created_by__in=demo_users).prefetch_related("lines__dish"):
            Sale.objects.filter(pk=sale.pk).update(date=timezone.now() - timedelta(days=random.randint(0, 29)))
            for line in sale.lines.all():
                line.unit_price = line.dish.price
                line.save(update_fields=["unit_price"])
            sale.recompute_total()
        self.stdout.write(self.style.SUCCESS("Données de démo créées. admin / admin1234  |  client / client1234"))
