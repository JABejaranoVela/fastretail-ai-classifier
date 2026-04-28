import os
import re
from typing import Any

from dotenv import load_dotenv


load_dotenv()

DEFAULT_MIN_CONFIDENCE = 70.0

CATEGORIES = (
    "Ropa",
    "Calzado",
    "Bolso/Mochila",
    "Accesorio",
    "Joyeria",
    "Otros",
)


KEYWORDS_BY_CATEGORY = {
    "Ropa": {
        "apparel",
        "clothing",
        "fashion",
        "garment",
        "shirt",
        "t-shirt",
        "top",
        "blouse",
        "pants",
        "trousers",
        "jeans",
        "dress",
        "skirt",
        "jacket",
        "coat",
        "sweater",
        "hoodie",
        "shorts",
    },
    "Calzado": {
        "shoe",
        "shoes",
        "footwear",
        "sneaker",
        "trainers",
        "boot",
        "boots",
        "sandal",
        "sandals",
        "slipper",
        "high heel",
    },
    "Bolso/Mochila": {
        "bag",
        "bags",
        "handbag",
        "backpack",
        "purse",
        "briefcase",
        "luggage",
        "suitcase",
        "tote",
        "satchel",
    },
    "Accesorio": {
        "watch",
        "wristwatch",
        "sunglasses",
        "glasses",
        "eyeglasses",
        "belt",
        "hat",
        "cap",
        "scarf",
        "wallet",
        "tie",
        "necktie",
    },
    "Joyeria": {
        "jewelry",
        "jewellery",
        "ring",
        "necklace",
        "bracelet",
        "earring",
        "earrings",
        "pendant",
        "gemstone",
        "brooch",
    },
}


def get_min_confidence() -> float:
    configured_value = os.getenv("MIN_CONFIDENCE")
    if not configured_value:
        return DEFAULT_MIN_CONFIDENCE

    try:
        return float(configured_value)
    except ValueError:
        return DEFAULT_MIN_CONFIDENCE


def normalize_text(value: str) -> str:
    return re.sub(r"[^a-z0-9]+", " ", value.lower()).strip()


def normalize_labels(labels: list[dict[str, Any]]) -> list[dict[str, Any]]:
    normalized_labels = []
    for label in labels:
        label_name = str(label.get("Name", "")).strip()
        if not label_name:
            continue

        try:
            confidence = float(label.get("Confidence", 0))
        except (TypeError, ValueError):
            confidence = 0.0

        normalized_labels.append(
            {
                "name": label_name,
                "confidence": round(confidence, 2),
            }
        )

    return sorted(
        normalized_labels,
        key=lambda item: item["confidence"],
        reverse=True,
    )


def classify_product(labels: list[dict[str, Any]]) -> str:
    min_confidence = get_min_confidence()
    normalized_labels = normalize_labels(labels)
    category_scores = {category: 0.0 for category in CATEGORIES if category != "Otros"}

    for label in normalized_labels:
        if label["confidence"] < min_confidence:
            continue

        normalized_name = normalize_text(label["name"])
        for category, keywords in KEYWORDS_BY_CATEGORY.items():
            normalized_keywords = {normalize_text(keyword) for keyword in keywords}
            if any(keyword in normalized_name for keyword in normalized_keywords):
                category_scores[category] += label["confidence"]

    best_category = max(category_scores, key=category_scores.get)
    if category_scores[best_category] == 0:
        return "Otros"

    return best_category
