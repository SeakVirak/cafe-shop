import os


def _tlv(tag: str, value: str) -> str:
    return f"{tag}{len(value):02d}{value}"


def _crc16(payload: str) -> str:
    crc = 0xFFFF
    for byte in payload.encode("ascii"):
        crc ^= byte << 8
        for _ in range(8):
            if crc & 0x8000:
                crc = (crc << 1) ^ 0x1021
            else:
                crc <<= 1
            crc &= 0xFFFF
    return f"{crc:04X}"


def create_khqr_payload(order_id: int, amount: float) -> str:
    merchant_id = os.getenv("KHQR_MERCHANT_ID", "your_merchant_id")
    merchant_name = os.getenv("KHQR_MERCHANT_NAME", "CAFE SHOP")[:25]
    merchant_city = os.getenv("KHQR_MERCHANT_CITY", "PHNOM PENH")[:15]
    currency = os.getenv("KHQR_CURRENCY", "USD").upper()
    currency_code = "840" if currency == "USD" else "116"

    merchant_account = "".join(
        [
            _tlv("00", "kh.gov.nbc.bakong"),
            _tlv("01", merchant_id),
        ]
    )

    payload = "".join(
        [
            _tlv("00", "01"),
            _tlv("01", "12"),
            _tlv("29", merchant_account),
            _tlv("52", "5812"),
            _tlv("53", currency_code),
            _tlv("54", f"{amount:.2f}"),
            _tlv("58", "KH"),
            _tlv("59", merchant_name),
            _tlv("60", merchant_city),
            _tlv("62", _tlv("05", f"ORDER-{order_id}")),
        ]
    )
    payload_for_crc = payload + "6304"
    return payload_for_crc + _crc16(payload_for_crc)
