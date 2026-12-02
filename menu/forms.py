from django import forms
from config.forms import BootstrapMixin
from .models import Category, Dish


class CategoryForm(BootstrapMixin, forms.ModelForm):
    class Meta:
        model = Category
        fields = ("name",)


class DishForm(BootstrapMixin, forms.ModelForm):
    class Meta:
        model = Dish
        fields = ("name", "description", "price", "image", "category", "available")
        widgets = {"description": forms.Textarea(attrs={"rows": 3})}
