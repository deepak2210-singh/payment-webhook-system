from django.urls import path

from . import views

urlpatterns = [
    path("webhook/payments", views.payment_webhook, name="payment-webhook"),
    path("payments/<str:payment_id>/events", views.payment_events, name="payment-events"),
]
