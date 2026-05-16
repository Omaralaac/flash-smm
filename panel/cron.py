import requests
from django.utils import timezone
from .models import Order

API_URL = "https://smmtigers.com/api/v2"
API_KEY = "cfcdff5f1581687197a368c906474eea"


STATUS_MAP = {
    "pending": "Pending",
    "in progress": "Processing",
    "processing": "Processing",
    "completed": "Completed",
    "partial": "Partial",
    "canceled": "Cancelled",
    "cancelled": "Cancelled",
}


def update_orders_status():

    active_orders = Order.objects.filter(
        status__in=["Pending", "Processing"]
    ).exclude(provider_id__isnull=True)

    for order in active_orders:

        payload = {
            "key": API_KEY,
            "action": "status",
            "order": order.provider_id
        }

        try:
            response = requests.post(API_URL, data=payload, timeout=10).json()

            api_status = response.get("status")

            if not api_status:
                continue

            normalized_status = STATUS_MAP.get(
                api_status.lower(),
                api_status
            )

            if order.status != normalized_status:

                order.status = normalized_status
                order.save(update_fields=["status"])

                print(f"[✓] Order {order.id} -> {normalized_status}")

        except requests.RequestException as e:

            print(f"[API ERROR] Order {order.id}: {e}")