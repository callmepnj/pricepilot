from app.schemas.search import QueryIntent


class MarketplacePlanningAgent:
    def select(self, intent: QueryIntent) -> list[str]:
        if intent.category == "Grocery":
            return ["jiomart", "bigbasket", "blinkit", "zepto", "swiggy_instamart"]
        if intent.category == "Beauty":
            return ["amazon", "nykaa", "ajio", "jiomart"]
        if intent.category == "Fashion":
            return ["myntra", "ajio", "tatacliq", "meesho"]
        if intent.category == "Sports":
            return ["myntra", "amazon", "ajio", "flipkart"]
        return ["amazon", "flipkart", "croma", "reliance_digital", "myntra"]


marketplace_planning_agent = MarketplacePlanningAgent()
