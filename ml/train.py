"""Run from the repository root: python -m ml.train"""
import argparse
import csv
import json
from pathlib import Path
from ml.recommender import fit, evaluate

ROOT = Path(__file__).resolve().parents[1]


def main():
    parser = argparse.ArgumentParser(description='Train Curio recommendation model')
    parser.add_argument('--interactions', type=Path, default=ROOT/'data/demo/interactions.csv')
    parser.add_argument('--catalog', type=Path, default=ROOT/'data/demo/catalog.csv')
    parser.add_argument('--dataset-label', default='Synthetic demonstration data')
    parser.add_argument('--output', type=Path, default=ROOT/'artifacts/model.json')
    args = parser.parse_args()
    with args.interactions.open(encoding='utf-8', newline='') as file:
        events = [(r['user_id'], r['item_id'], int(r['timestamp'])) for r in csv.DictReader(file)]
    with args.catalog.open(encoding='utf-8', newline='') as file:
        catalog = {r['item_id']: r for r in csv.DictReader(file)}
    events = [r for r in events if r[1] in catalog]
    if not events:
        raise ValueError('No matching interactions/catalog items')
    report = evaluate(events)
    artifact = {'dataset_label': args.dataset_label, 'catalog': catalog, 'model': fit(events), 'evaluation': report}
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(artifact, indent=2), encoding='utf-8')
    print(json.dumps({'dataset': args.dataset_label, 'events': len(events), **report}, indent=2))
    print(f'Saved model: {args.output}')

if __name__ == '__main__':
    main()
