from __future__ import annotations

import re

from app.schemas.search import QueryIntent


class QueryUnderstandingAgent:
    def parse(self, raw_query: str, category_hint: str | None = None) -> QueryIntent:
        q = raw_query.lower()
        budget_match = re.search(r"(under|below)\s+(\d+)", q)
        quantity_match = re.search(r"(\d+)\s?(kg|g|ml|l)", q)
        brands = ["apple", "samsung", "nike", "adidas", "lenovo", "dell", "oneplus", "minimalist", "l'oreal", "sony"]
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
        }
        color = next((shade.title() for shade in ["black", "blue", "white", "maroon"] if shade in q), None)
        brand = next((name.title() for name in brands if name in q), None)
        detected_category = category_hint
        detected_subcategory = None
        for token, (category, subcategory) in categories.items():
            if token in q:
                detected_category = category
                detected_subcategory = subcategory
                break
        intent = "search"
        if "best" in q or "for" in q:
            intent = "recommendation"
        if "lowest price" in q or "cheapest" in q:
            intent = "lowest_price"
        if "same" in q or "similar" in q:
            intent = "visual_match"
        return QueryIntent(
            intent=intent,
            category=detected_category,
            subcategory=detected_subcategory,
            brand=brand,
            model="iPhone 15" if "iphone 15" in q else None,
            color=color,
            quantity=quantity_match.group(0) if quantity_match else None,
            use_case="AI coding" if "ai coding" in q else ("running" if "running" in q else None),
            budget_max=float(budget_match.group(2)) if budget_match else None,
            urgency="urgent" if "today" in q or "fast" in q else None,
            location_required="near me" in q or "pincode" in q,
            marketplace_preference=[],
            raw_query=raw_query,
        )


query_understanding_agent = QueryUnderstandingAgent()
