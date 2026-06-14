from django.db import models


class PaymentEvent(models.Model):
    event_id = models.CharField(max_length=255, unique=True)
    payment_id = models.CharField(max_length=255, db_index=True)
    event_type = models.CharField(max_length=255)
    payload = models.JSONField()
    received_at = models.DateTimeField(auto_now_add=True)
