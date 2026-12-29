"""Convert a local official ListenBrainz .listens JSONL file into CSV.

This reads only listening metadata; no audio. Real usernames are replaced by
local row IDs. Use a recent authorized open-data dump; do not publish raw dumps.
"""
import argparse
import csv
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def convert(source, out, limit):
    if limit < 1:
        raise ValueError('limit must be positive')
    out.mkdir(parents=True, exist_ok=True)
    user_ids = {}
    catalog = {}
    accepted = skipped = 0
    with source.open(encoding='utf-8') as raw, (out/'interactions.csv').open('w', encoding='utf-8', newline='') as f:
        writer = csv.writer(f)
        writer.writerow(['user_id','item_id','timestamp'])
        for line in raw:
            if accepted >= limit:
                break
            try:
                listen = json.loads(line)
                metadata = listen['track_metadata']
                user = listen.get('user_id') or listen.get('user_name')
                title = metadata.get('track_name')
                artist = metadata.get('artist_name')
                timestamp = int(listen.get('listened_at', listen.get('timestamp')))
                if not user or not title or not artist:
                    raise ValueError('missing fields')
                extra = metadata.get('additional_info') or {}
                item = extra.get('recording_mbid')
                if not isinstance(item, str) or not item:
                    key = f'{artist.strip().casefold()}\x1f{title.strip().casefold()}'
                    item = 'text_' + hashlib.sha256(key.encode()).hexdigest()[:24]
                uid = user_ids.setdefault(str(user), f'local_{len(user_ids)+1:06}')
                duration_ms = extra.get('duration_ms')
                minutes = round(float(duration_ms)/60000, 2) if isinstance(duration_ms,(int,float)) and duration_ms > 0 else ''
                writer.writerow([uid,item,timestamp])
                catalog.setdefault(item, {'item_id': item, 'title': title, 'artist': artist, 'genre': '', 'duration_minutes': minutes})
                accepted += 1
            except (KeyError, TypeError, ValueError, AttributeError):
                skipped += 1
    with (out/'catalog.csv').open('w', encoding='utf-8', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=['item_id','title','artist','genre','duration_minutes'])
        writer.writeheader()
        writer.writerows(catalog.values())
    return {'accepted':accepted,'skipped':skipped,'distinct_users':len(user_ids),'distinct_items':len(catalog)}


def main():
    parser = argparse.ArgumentParser(description='Import a local ListenBrainz listens file')
    parser.add_argument('source', type=Path, help='Extracted .listens JSONL file')
    parser.add_argument('--output', type=Path, default=ROOT/'data/processed/listenbrainz')
    parser.add_argument('--limit', type=int, default=50000)
    args = parser.parse_args()
    report = convert(args.source, args.output, args.limit)
    print(json.dumps(report, indent=2))
    if not report['accepted']:
        raise SystemExit('No usable listens found; check input format.')

if __name__ == '__main__':
    main()

