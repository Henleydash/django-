from django.urls import path
from . import views

app_name = "menu"
urlpatterns = [
    path("", views.DishListView.as_view(), name="dish_list"),
    path("add/", views.DishCreateView.as_view(), name="dish_add"),
    path("<int:pk>/edit/", views.DishUpdateView.as_view(), name="dish_edit"),
    path("<int:pk>/delete/", views.DishDeleteView.as_view(), name="dish_delete"),
    path("categories/", views.CategoryListView.as_view(), name="category_list"),
    path("categories/add/", views.CategoryCreateView.as_view(), name="category_add"),
    path("categories/<int:pk>/edit/", views.CategoryUpdateView.as_view(), name="category_edit"),
    path("categories/<int:pk>/delete/", views.CategoryDeleteView.as_view(), name="category_delete"),
]
