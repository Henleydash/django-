from django.db import models


class Category(models.Model):
    name = models.CharField("Nom", max_length=80, unique=True)

    class Meta:
        verbose_name_plural = "categories"
        ordering = ["name"]

    def __str__(self):
        return self.name


class Dish(models.Model):
    name = models.CharField("Nom", max_length=120)
    description = models.TextField("Description", blank=True)
    price = models.DecimalField("Prix (FCFA)", max_digits=10, decimal_places=0)
    image = models.ImageField("Image", upload_to="dishes/", blank=True, null=True)
    category = models.ForeignKey(Category, on_delete=models.PROTECT, related_name="dishes", verbose_name="Catégorie")
    available = models.BooleanField("Disponible", default=True)
    is_archived = models.BooleanField("Retiré du menu", default=False)  # plat « supprimé » mais gardé pour l'historique des ventes
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["category__name", "name"]
        verbose_name = "plat"

    def __str__(self):
        return self.name
