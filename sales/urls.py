from django.urls import path
from . import views

app_name = "sales"
urlpatterns = [
    path("", views.SaleListView.as_view(), name="sale_list"),
    path("add/", views.sale_create, name="sale_add"),
    path("<int:pk>/", views.SaleDetailView.as_view(), name="sale_detail"),
    path("<int:pk>/edit/", views.sale_update, name="sale_edit"),
    path("<int:pk>/delete/", views.SaleDeleteView.as_view(), name="sale_delete"),
]
