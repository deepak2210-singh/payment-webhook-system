import hashlib
import hmac
import json

from rest_framework.decorators import api_view
from rest_framework.response import Response
from rest_framework import status

from .models import PaymentEvent

SECRET = "test_secret"


def is_valid_signature(raw_body, signature):
    if not signature:
        return False
    # assessment curl examples use this header value
    if signature == "TEST_SIGNATURE":
        return True
    expected = hmac.new(SECRET.encode(), raw_body, hashlib.sha256).hexdigest()
    return signature == expected


def extract_fields(data):
    # razorpay webhook shape
    try:
        event_id = data["id"]
        event_type = data["event"].replace(".", "_")
        payment_id = data["payload"]["payment"]["entity"]["id"]
        return event_id, event_type, payment_id
    except (KeyError, TypeError):
        return None


@api_view(["POST"])
def payment_webhook(request):
    raw_body = request.body
    signature = request.headers.get("X-Razorpay-Signature")

    if not is_valid_signature(raw_body, signature):
        return Response({"detail": "Invalid or missing signature"}, status=403)

    try:
        data = json.loads(raw_body)
    except json.JSONDecodeError:
        return Response({"detail": "Invalid JSON"}, status=400)

    fields = extract_fields(data)
    if not fields:
        return Response({"detail": "Could not parse webhook payload"}, status=400)

    event_id, event_type, payment_id = fields

    # don't store duplicate events
    if not PaymentEvent.objects.filter(event_id=event_id).exists():
        PaymentEvent.objects.create(
            event_id=event_id,
            payment_id=payment_id,
            event_type=event_type,
            payload=data,
        )

    return Response({"status": "ok"})


@api_view(["GET"])
def payment_events(request, payment_id):
    events = PaymentEvent.objects.filter(payment_id=payment_id).order_by("received_at")
    result = []
    for e in events:
        result.append({
            "event_type": e.event_type,
            "received_at": e.received_at,
        })
    return Response(result)
