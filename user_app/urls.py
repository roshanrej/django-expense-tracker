from django.urls import path 
from . import views

urlpatterns = [
    path("", views.landing_page, name="landing"),
    path("register/", views.user_register, name="user_register"),
    path("login/", views.user_login, name="user_login"),
    path("logout/", views.user_logout, name="user_logout"),
    path("landingpage/", views.landing_page, name="landingpage"),
    path("dashboard/", views.dashboard, name="dashboard"),
    path("dashboard/add-category/", views.add_category, name="add_category"),
    path("dashboard/add-transaction/", views.transaction, name="add_transaction"),
]
