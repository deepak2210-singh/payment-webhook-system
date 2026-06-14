# Payment Webhook Listener

Backend assessment project - webhook endpoint for Razorpay-style payment updates + API to fetch event history.

Built with Django and Django REST Framework. Using SQLite for storage.

## Setup

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python manage.py migrate
python manage.py runserver
```

Server starts on http://localhost:8000

## Testing manually

Post a mock webhook:

```bash
curl -X POST http://localhost:8000/webhook/payments \
  -H "Content-Type: application/json" \
  -H "X-Razorpay-Signature: TEST_SIGNATURE" \
  -d @mock_payloads/payment_authorized.json
```

Get events for a payment:

```bash
curl http://localhost:8000/payments/pay_014/events
```

Sample payloads are in the `mock_payloads/` folder.

## Tests

```bash
python manage.py test
```

## Notes

- Shared secret is `test_secret`
- Signature header: `X-Razorpay-Signature`
- For the mock files you can just pass `TEST_SIGNATURE` as the header value
- Real verification would be HMAC-SHA256 of the raw body with the secret

See DOCS.md for endpoint details.
