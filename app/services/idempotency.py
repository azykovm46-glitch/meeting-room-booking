import hashlib
import json

from app.schemas.booking import CreateBookingRequest


def calculate_request_hash(
    data: CreateBookingRequest
) -> str:
    content = json.dumps(
        data.model_dump(mode="json"),
        sort_keys=True,
        ensure_ascii=False
    )

    return hashlib.sha256(
        content.encode("utf-8")
    ).hexdigest()