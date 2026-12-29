# Curio AI — Music Recommendation Benchmark

## Dataset
- ListenBrainz: 50,000 listening events
- 2,763 listener IDs and 24,507 track IDs
- 40,000 training events and 10,000 test events
- Global chronological split to prevent future-data leakage

## Results
| Model | Recall@5 | NDCG@5 | Outside top 10% popular tracks |
|---|---:|---:|---:|
| Popularity | 6.25% | 0.0269 | 0% |
| Item-item collaborative filtering | 12.50% | 0.0636 | 21.25% |

## Limitations
Only 16 warm-start users qualified for evaluation, of whom 9 had collaborative-filtering neighbors. Results are exploratory, not production accuracy claims.

## Product decision
Use personalized ranking where available and popularity as a fallback. Collect first-party feedback to improve future recommendations.
