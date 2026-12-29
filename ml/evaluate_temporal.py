import argparse
import csv
import json
from collections import defaultdict
from datetime import datetime, timezone
from heapq import nsmallest
from math import ceil, log2
from pathlib import Path
from ml.recommender import fit, histories

ROOT = Path(__file__).resolve().parents[1]


def ranked_items(model, seeds, popular_order, k=5, baseline=False):
    seeds = set(seeds)
    pop = model['popularity']
    scores = defaultdict(float)
    if not baseline:
        for seed in sorted(seeds):
            for item, similarity in model['similarities'].get(seed, {}).items():
                if item not in seeds and item in pop:
                    scores[item] += similarity
    ranked = nsmallest(k, scores, key=lambda item: (-scores[item], -pop[item], item))
    chosen = set(ranked) | seeds
    for item in popular_order:
        if len(ranked) >= k:
            break
        if item not in chosen:
            ranked.append(item)
    return ranked, bool(scores)


def evaluate_temporal(events, train_fraction=0.8, k=5):
    if len(events) < 2 or not 0 < train_fraction < 1 or k < 1:
        raise ValueError('Invalid evaluation settings')
    events = sorted(events, key=lambda row: row[2])
    cutoff = events[min(len(events)-1, int(len(events)*train_fraction))][2]
    train = [row for row in events if row[2] < cutoff]
    test = [row for row in events if row[2] >= cutoff]
    if not train:
        raise ValueError('No events precede cutoff')
    model = fit(train)
    past = {user: set(items) for user, items in histories(train).items()}
    popularity = model['popularity']
    popular_order = sorted(popularity, key=lambda item: (-popularity[item], item))
    top = set(popular_order[:ceil(len(popular_order)*0.1)])
    targets = {}
    for user, item, _ in test:
        if item not in past.get(user, set()):
            targets.setdefault(user, item)
    known_history = {u:t for u,t in targets.items() if u in past}
    warm = {u:t for u,t in known_history.items()
            if t in popularity and any(s in popularity for s in past[u])}
    metrics = {}
    neighbor_cases = 0
    for name, baseline in [('popularity', True), ('item_item_cf', False)]:
        hits = ndcg = outside_top = recommendations = 0
        recommended = set()
        for user, target in warm.items():
            ranking, has_neighbors = ranked_items(model, past[user], popular_order, k, baseline)
            if not baseline:
                neighbor_cases += has_neighbors
            if target in ranking:
                hits += 1
                ndcg += 1 / log2(ranking.index(target)+2)
            recommended.update(ranking)
            outside_top += sum(item not in top for item in ranking)
            recommendations += len(ranking)
        n = len(warm)
        metrics[name] = {
            f'recall_at_{k}': round(hits/n, 4) if n else None,
            f'ndcg_at_{k}': round(ndcg/n, 4) if n else None,
            'catalog_coverage': round(len(recommended)/len(popularity), 4) if n else None,
            'outside_top_10pct_share': round(outside_top/recommendations, 4) if recommendations else None,
            'hits': hits
        }
    return {
        'cutoff_utc': datetime.fromtimestamp(cutoff, timezone.utc).isoformat(),
        'train_events': len(train),
        'test_events': len(test),
        'training_catalog_items': len(popularity),
        'future_users_with_novel_target': len(targets),
        'users_with_past_history': len(known_history),
        'warm_test_users': len(warm),
        'cold_or_ineligible_users': len(targets)-len(warm),
        'warm_users_with_cf_neighbors': neighbor_cases,
        'metrics_warm_users_only': metrics
    }


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--interactions', type=Path,
                        default=ROOT/'data/processed/listenbrainz/interactions.csv')
    parser.add_argument('--train-fraction', type=float, default=0.8)
    parser.add_argument('--k', type=int, default=5)
    args = parser.parse_args()
    with args.interactions.open(encoding='utf-8-sig', newline='') as f:
        events = [(r['user_id'], r['item_id'], int(r['timestamp'])) for r in csv.DictReader(f)]
    print(json.dumps(evaluate_temporal(events, args.train_fraction, args.k), indent=2))


if __name__ == '__main__':
    main()
