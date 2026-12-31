from django.urls import path

from . import views

urlpatterns = [
    path("", views.upload, name="upload"),
    path("result/<uuid:pk>/", views.result, name="result"),
    path("result/<uuid:pk>/delete/", views.delete, name="delete"),
]
