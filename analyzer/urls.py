from django.contrib.auth import views as auth_views
from django.urls import include, path

from . import views

urlpatterns = [
    path("", views.home, name="home"),
    path("pricing/", views.pricing, name="pricing"),
    path("privacy/", views.privacy, name="privacy"),
    path("terms/", views.terms, name="terms"),
    path("sample/", views.sample, name="sample"),
    path("signup/", views.signup, name="signup"),
    path("accounts/login/", auth_views.LoginView.as_view(redirect_authenticated_user=True),
         name="login"),
    path("accounts/", include("django.contrib.auth.urls")),
    path("account/delete/", views.delete_account, name="delete_account"),
    path("dashboard/", views.dashboard, name="dashboard"),
    path("analyze/", views.upload, name="upload"),
    path("result/<uuid:pk>/", views.result, name="result"),
    path("result/<uuid:pk>/delete/", views.delete, name="delete"),
]
