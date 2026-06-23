import os
import urllib.parse
import urllib.request


def send_order_notification(order: dict, items: list[dict]) -> bool:
    token = os.getenv("TELEGRAM_BOT_TOKEN", "")
    chat_id = os.getenv("TELEGRAM_CHAT_ID", "")
    if not token or not chat_id:
        return False

    item_lines = "\n".join(
        f"- {item['quantity']} x {item['name']} (${item['unit_price']:.2f})" for item in items
    )
    text = (
        f"New cafe order #{order['id']}\n"
        f"Customer: {order['customer_name']}\n"
        f"Phone: {order['customer_phone']}\n"
        f"Total: ${order['total']:.2f}\n"
        f"Status: {order['status']}\n\n"
        f"{item_lines}"
    )
    if order.get("note"):
        text += f"\n\nNote: {order['note']}"

    data = urllib.parse.urlencode({"chat_id": chat_id, "text": text}).encode()
    url = f"https://api.telegram.org/bot{token}/sendMessage"

    try:
        request = urllib.request.Request(url, data=data, method="POST")
        with urllib.request.urlopen(request, timeout=8) as response:
            return 200 <= response.status < 300
    except Exception:
        return False
