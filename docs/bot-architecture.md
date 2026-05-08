# Bot Architecture

## Bot types

- Deterministic bots
  - connector execution
  - affiliate URL generation
  - click logging
  - pricing logic
- AI-assisted bots
  - normalization
  - deduplication help
- Full-AI bots
  - query understanding
  - explanation and recommendation

## Current orchestration

`MainShoppingBrainBot` coordinates:

- `QueryUnderstandingBot`
- `MarketplacePlannerBot`
- marketplace bots
- `ProductNormalizerBot`
- `DeduplicationBot`
- `DealScoringBot`
- `RecommendationBot`

## Fallback examples

- Query understanding falls back to a safe keyword parse
- Marketplace bot failures return partial results
- Affiliate link generation falls back to original URL
- Recommendation failures return ranked products without AI prose
