"""Small, explainable item-item collaborative filtering model.

Only unique user/item interactions are used. No audio is collected or created.
"""
from collections import Counter, defaultdict
from itertools import combinations
from math import sqrt, log2


def histories(events):
    """Return each user's unique items in order of first observation."""
    result = defaultdict(list)
    seen = defaultdict(set)
    for user, item, timestamp in sorted(events, key=lambda row: row[2]):
        if item not in seen[user]:
            result[user].append(item)
            seen[user].add(item)
    return dict(result)


def fit(events):
    """Learn popularity and cosine similarity from co-listening.

    similarity(A, B) = users who listened to both / sqrt(users(A)*users(B))
    """
    counts = Counter()
    pairs = Counter()
    for items in histories(events).values():
        # Bound the cost of building pairs for users with huge histories.
        items = sorted(items[-50:])
        counts.update(items)
        pairs.update(combinations(items, 2))
    sim = defaultdict(dict)
    for (a, b), count in pairs.items():
        score = count / sqrt(counts[a] * counts[b])
        sim[a][b] = score
        sim[b][a] = score
    return {"popularity": dict(counts), "similarities": dict(sim)}


def recommend(model, seeds, k=5, candidates=None, baseline=False):
    """Recommend unseen items; fall back to popularity for cold starts."""
    unique_seeds = set(seeds)
    popularity = model['popularity']
    allowed = set(popularity) if candidates is None else set(candidates) & set(popularity)
    scores = defaultdict(float)
    if not baseline:
        for seed in unique_seeds:
            for item, similarity in model['similarities'].get(seed, {}).items():
                if item in allowed and item not in unique_seeds:
                    scores[item] += similarity
    eligible = allowed - unique_seeds
    ranked = sorted(eligible, key=lambda item: (-scores[item], -popularity[item], item))
    return [{"item_id": item, "similarity_score": round(scores[item], 4),
             "reason": "co-listening similarity" if scores[item] > 0 else "popularity fallback"}
            for item in ranked[:k]]


def evaluate(events, k=5):
    """Hold out each eligible user's last distinct item, fit on the rest.

    Evaluate both models with the same train/test split. Held-out items that
    don't appear at all in training count as misses (not silently dropped).
    """
    h = histories(events)
    targets = {u: items[-1] for u, items in h.items() if len(items) >= 2}
    if not targets:
        raise ValueError('Need users with at least two unique items')
    train = [row for row in events if targets.get(row[0]) != row[1]]
    model = fit(train)
    metrics = {}
    for name, baseline in [('popularity', True), ('item_item_cf', False)]:
        hits = ndcg = 0.0
        recommended = set()
        for user, target in targets.items():
            seeds = h[user][:-1]
            ranked = [r['item_id'] for r in recommend(model, seeds, k, baseline=baseline)]
            recommended.update(ranked)
            if target in ranked:
                hits += 1
                ndcg += 1 / log2(ranked.index(target) + 2)
        n = len(targets)
        metrics[name] = {f'recall_at_{k}': round(hits/n, 4), f'ndcg_at_{k}': round(ndcg/n, 4),
                         'catalog_coverage': round(len(recommended)/max(1, len(model['popularity'])),4)}
    return {'test_users': len(targets), 'train_events': len(train), 'metrics': metrics}
