# API Docs

Base url: http://localhost:8000

## POST /webhook/payments

Accepts payment webhook JSON (Razorpay format).

**Headers**
- Content-Type: application/json
- X-Razorpay-Signature: signature string

**Signature check**

Uses secret `test_secret`. Computes HMAC-SHA256 on the raw request body. The mock payloads in this repo work with header value `TEST_SIGNATURE`.

**Body example**

```json
{
  "event": "payment.authorized",
  "id": "evt_auth_014",
  "payload": {
    "payment": {
      "entity": {
        "id": "pay_014",
        "status": "authorized",
        "amount": 5000,
        "currency": "INR"
      }
    }
  },
  "created_at": 1751889865
}
```

From this we pull:
- `id` -> event_id
- `event` -> event_type (dots replaced with underscores)
- `payload.payment.entity.id` -> payment_id

**Responses**
- 200 - event accepted
- 400 - bad json or missing fields
- 403 - signature missing/wrong

Same event_id won't be saved twice.

---

## GET /payments/{payment_id}/events

Returns list of events for that payment, oldest first.

Example response:

```json
[
  {
    "event_type": "payment_authorized",
    "received_at": "2025-07-08T12:00:00Z"
  },
  {
    "event_type": "payment_captured",
    "received_at": "2025-07-08T12:01:23Z"
  }
]
```

Empty list if nothing found for that payment id.
