from app.services.data_store import store


class ImageSearchAgent:
    def infer(self, filename: str) -> dict:
        lowered = filename.lower()
        if "shoe" in lowered:
            category = "Sports"
            brand = "Nike"
        elif "phone" in lowered or "iphone" in lowered:
            category = "Electronics"
            brand = "Apple"
        else:
            category = "Fashion"
            brand = None
        similar = [product for product in store.list_products() if product.category == category][:4]
        return {
            "detected_category": category,
            "detected_brand": brand,
            "detected_text": filename.replace(".", " "),
            "similar_products": similar,
            "confidence": 0.79,
        }


image_search_agent = ImageSearchAgent()
