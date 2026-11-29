from django.urls import path , include
from . import views

app_name = "accounts"

urlpatterns = [
    path("api/v1/", include("accounts.api.v1.urls"), name="accounts_api"),
    
    path("login/", views.staff_login, name="staff_login"),
]
