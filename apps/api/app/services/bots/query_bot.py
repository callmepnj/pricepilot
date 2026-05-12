from __future__ import annotations

import re
from typing import Any

from app.schemas.search import QueryIntent
from app.services.bots.base import ShoppingBot


class QueryUnderstandingBot(ShoppingBot):
    name = "QueryUnderstandingBot"
    bot_type = "full_ai"
    model_name = "gpt-4.1-mini"
    max_tokens = 350
    timeout_ms = 3500

    async def execute(self, input_data: dict[str, Any]) -> dict[str, Any]:
        raw_query = input_data["query"]
        category_hint = input_data.get("category")
        q = raw_query.lower()
        budget_match = re.search(r"(under|below|less than)\s+₹?\s?([\d,]+)", q)
        storage_match = re.search(r"(\d+gb)", q)
        quantity_match = re.search(r"(\d+)\s?(kg|g|ml|l)", q)
        brands = [
            "apple",
            "samsung",
            "nike",
            "adidas",
            "lenovo",
            "dell",
            "oneplus",
            "minimalist",
            "l'oreal",
            "sony",
            "libas",
            "raymond",
        ]
        models = {
            "iphone 15": "iPhone 15",
            "s24": "Galaxy S24",
            "macbook air": "MacBook Air",
            "loq": "LOQ 15",
            "12r": "12R",
        }
        categories = {
            "iphone": ("Electronics", "Mobiles"),
            "mobile": ("Electronics", "Mobiles"),
            "phone": ("Electronics", "Mobiles"),
            "laptop": ("Electronics", "Laptops"),
            "shoes": ("Sports", "Shoes"),
            "shirt": ("Fashion", "Men"),
            "kurti": ("Fashion", "Women"),
            "atta": ("Grocery", "Staples"),
            "rice": ("Grocery", "Staples"),
            "shampoo": ("Beauty", "Haircare"),
            "sunscreen": ("Beauty", "Skincare"),
            "headphones": ("Electronics", "Audio"),
            "smartwatch": ("Electronics", "Smart watches"),
            "refrigerator": ("Home", "Appliances"),
            "washing machine": ("Home", "Appliances"),
            "skincare": ("Beauty", "Skincare"),
        }
        color = next((shade.title() for shade in ["black", "blue", "white", "maroon", "silver"] if shade in q), None)
        brand = next((name.title() for name in brands if name in q), None)
        if "iphone" in q and not brand:
            brand = "Apple"
        detected_category = category_hint
        detected_subcategory = None
        for token, (category, subcategory) in categories.items():
            if token in q:
                detected_category = category
                detected_subcategory = subcategory
                break
        model = next((value for token, value in models.items() if token in q), None)
        intent = "product_search"
        if "best" in q or "for" in q:
            intent = "recommendation"
        if "lowest price" in q or "cheapest" in q:
            intent = "grocery_price_compare" if any(item in q for item in ["atta", "rice", "grocery"]) else "lowest_price"
        if "same" in q or "similar" in q or "this image" in q:
            intent = "visual_match"
        parsed = QueryIntent(
            intent=intent,
            product_name="atta" if "atta" in q else ("rice" if "rice" in q else None),
            category=detected_category,
            subcategory=detected_subcategory,
            brand=brand,
            model=model,
            color=color,
            quantity=quantity_match.group(0).replace(" ", "") if quantity_match else None,
            gender="women" if "women" in q else ("men" if "men" in q else None),
            use_case="AI coding" if "ai coding" in q else ("running" if "running" in q else None),
            budget_min=None,
            budget_max=float(budget_match.group(2).replace(",", "")) if budget_match else None,
            urgency="urgent" if "today" in q or "fast" in q else None,
            location_required="near me" in q or bool(input_data.get("pincode")),
            marketplace_preference=[],
            raw_query=raw_query,
            storage=storage_match.group(1).upper() if storage_match else None,
            sort="lowest_price" if "lowest price" in q or "cheapest" in q else None,
            size="UK 9" if "uk 9" in q else None,
        )
        return parsed.model_dump()

    def fallback(self, input_data: dict[str, Any], error: Exception) -> Any:
        return QueryIntent(intent="product_search", raw_query=input_data["query"], location_required=False).model_dump()
