from django.urls import path
from . import views

app_name = "board"

urlpatterns = [
    path("", views.home, name="home"),

    path("inbox/", views.inbox, name="inbox"),
    path("inbox/<int:message_id>/approve/", views.approve_message, name="approve"),
    path("inbox/<int:message_id>/reject/", views.reject_message, name="reject"),

    path("u/<slug:slug>/ask/", views.send_message, name="ask"),
    path("u/<slug:slug>/", views.profile_detail, name="profile"),
]