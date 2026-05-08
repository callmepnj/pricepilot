from app.services.agents.query_understanding import query_understanding_agent


def test_query_understanding_extracts_budget_and_category() -> None:
    intent = query_understanding_agent.parse("best laptop for AI coding under 70000")
    assert intent.intent == "recommendation"
    assert intent.category == "Electronics"
    assert intent.subcategory == "Laptops"
    assert intent.budget_max == 70000
    assert intent.use_case == "AI coding"
