from app.schemas.common import ProductSummary


class ReviewAnalysisAgent:
    def summarize(self, product: ProductSummary) -> dict:
        return {
            "summary": product.review_insights.summary,
            "pros": product.review_insights.pros,
            "cons": product.review_insights.cons,
            "trust_signal": product.review_insights.trust_signal,
        }


review_analysis_agent = ReviewAnalysisAgent()
