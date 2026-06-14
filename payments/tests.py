import json

from django.test import TestCase
from django.urls import reverse

from .models import PaymentEvent


class WebhookTests(TestCase):
    def setUp(self):
        self.url = reverse("payment-webhook")
        self.sample = {
            "event": "payment.authorized",
            "payload": {
                "payment": {
                    "entity": {
                        "id": "pay_014",
                        "status": "authorized",
                        "amount": 5000,
                        "currency": "INR",
                    }
                }
            },
            "created_at": 1751889865,
            "id": "evt_auth_014",
        }

    def post_webhook(self, payload=None, signature="TEST_SIGNATURE"):
        body = json.dumps(payload or self.sample)
        return self.client.post(
            self.url,
            data=body,
            content_type="application/json",
            HTTP_X_RAZORPAY_SIGNATURE=signature,
        )

    def test_webhook_saves_event(self):
        resp = self.post_webhook()
        self.assertEqual(resp.status_code, 200)
        self.assertEqual(PaymentEvent.objects.count(), 1)

    def test_bad_signature(self):
        resp = self.post_webhook(signature="wrong")
        self.assertEqual(resp.status_code, 403)

    def test_no_signature(self):
        resp = self.client.post(
            self.url,
            data=json.dumps(self.sample),
            content_type="application/json",
        )
        self.assertEqual(resp.status_code, 403)

    def test_invalid_json(self):
        resp = self.client.post(
            self.url,
            data="not json",
            content_type="application/json",
            HTTP_X_RAZORPAY_SIGNATURE="TEST_SIGNATURE",
        )
        self.assertEqual(resp.status_code, 400)

    def test_same_event_not_saved_twice(self):
        self.post_webhook()
        self.post_webhook()
        self.assertEqual(PaymentEvent.objects.count(), 1)


class EventsApiTests(TestCase):
    def test_get_events_by_payment_id(self):
        PaymentEvent.objects.create(
            event_id="e1",
            payment_id="pay_014",
            event_type="payment_authorized",
            payload={},
        )
        PaymentEvent.objects.create(
            event_id="e2",
            payment_id="pay_014",
            event_type="payment_captured",
            payload={},
        )

        url = reverse("payment-events", kwargs={"payment_id": "pay_014"})
        resp = self.client.get(url)
        self.assertEqual(resp.status_code, 200)
        self.assertEqual(len(resp.json()), 2)
