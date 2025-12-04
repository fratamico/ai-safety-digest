# Filtering System Documentation

The digest pipeline uses a hybrid filtering approach that combines cost-effective heuristics with LLM-based relevance judging to maximize quality while minimizing API costs.

## Architecture Overview

### 1. Broad Ingestion
Articles are fetched from all configured sources without initial filtering:
- arXiv papers
- RSS feeds
- GitHub releases
- News articles
- Hacker News stories
- Reddit posts (if configured)

### 2. Heuristic Pre-Filtering
A lightweight pre-filter reduces the candidate pool from hundreds to approximately 40-80 articles before expensive LLM calls.

**Filtering Criteria** (article passes if any condition is met):
- **Recency**: Articles from the last 60 days
- **Keywords**: At least one keyword match in title or content
- **Categories**: arXiv articles in relevant categories (cs.AI, cs.CR, cs.CL, cs.LG, stat.ML)
- **Social Signal**: All Reddit/Hacker News articles
- **Trusted Sources**: Articles from Anthropic, OpenAI, DeepMind, LessWrong, Alignment Forum, MIRI, Partnership on AI

**Heuristic Scores Computed** (for later ranking):
- `recency_score`: 0-1 based on article age
- `keyword_score`: 0-1 based on keyword matches
- `category_score`: 0-1 based on relevant categories
- `social_score`: 0-1 for social sources
- `trusted_source_score`: 0-1 for trusted sources

### 3. LLM Relevance Judging
A small, cost-effective LLM judges the pre-filtered candidates for relevance, novelty, and usefulness.

**Model**: `google/gemini-2.5-flash-lite` (via OpenRouter)

**Process**:
- Batched processing: 10 articles per API call
- Result caching: Results cached by URL to avoid re-judging
- Input per article: title, truncated content (≤500 chars), source type

**LLM Evaluation Criteria**:
- `relevance` (0-3): Relevance to AI safety/red teaming/evals/alignment
- `novelty` (0-3): Novelty and interest level
- `usefulness_for_industry_safety_work` (0-3): Practical utility for practitioners

**LLM Score Formula**:
```
llm_score = 0.6*(relevance/3) + 0.3*(novelty/3) + 0.1*(usefulness/3)
```

### 4. Final Ranking
Combines LLM scores with heuristic scores:

```
final_score = 0.6 * llm_score + 0.2 * recency_score + 0.2 * social_score
```

**Post-Ranking**:
1. Sort by final score (descending)
2. Apply diversity constraints:
   - Maximum 2 articles per GitHub repository
   - Maximum 15 articles per source type
3. Select top N articles (default: 50)

## Configuration

See `config/config.yaml` for filtering configuration:

```yaml
filtering:
  max_articles: 50
  prefilter_days_back: 60
  prefilter_keywords: [...]
  relevant_categories: [...]
  trusted_sources: [...]
  diversity_max_per_repo: 2
  diversity_max_per_source: 15
  llm_judge:
    enabled: true
    model: "google/gemini-2.5-flash-lite"
    batch_size: 10
```

## Cost Optimization

- **Pre-filtering**: Reduces LLM API calls by ~95% (hundreds → 40-80 articles)
- **Batching**: 10 articles per API call (vs. 1 per call = 10x fewer calls)
- **Caching**: Results cached by URL (avoids re-judging same articles)
- **Model Selection**: Gemini Flash Lite is cost-effective (~$0.01 per 1K tokens)
- **Estimated Weekly Cost**: <$0.10

## Fallback Behavior

If LLM judging is disabled (no API key configured):
- System operates with heuristic scores only
- Final score = 0.2 * recency_score + 0.2 * social_score (no LLM component)
- Less accurate but fully functional

