from django.urls import path

from .views import SMSSimulateView, TwilioSMSWebhookView

# Sprint 1 — SMS simulé + webhook prêt pour Twilio/Africa's Talking.
urlpatterns = [
    path("sms/simulate/", SMSSimulateView.as_view(), name="sms-simulate"),
    path("webhooks/sms/", TwilioSMSWebhookView.as_view(), name="sms-webhook"),
]
