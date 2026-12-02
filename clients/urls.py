from django.urls import path
from . import views

app_name = "clients"
urlpatterns = [
    path("", views.ClientListView.as_view(), name="client_list"),
    path("add/", views.ClientCreateView.as_view(), name="client_add"),
    path("<int:pk>/", views.ClientDetailView.as_view(), name="client_detail"),
    path("<int:pk>/edit/", views.ClientUpdateView.as_view(), name="client_edit"),
    path("<int:pk>/delete/", views.ClientDeleteView.as_view(), name="client_delete"),
    path("admins/", views.AdminListView.as_view(), name="admin_list"),
    path("admins/add/", views.AdminCreateView.as_view(), name="admin_add"),
    path("admins/<int:pk>/edit/", views.AdminUpdateView.as_view(), name="admin_edit"),
    path("admins/<int:pk>/delete/", views.AdminDeleteView.as_view(), name="admin_delete"),
]
