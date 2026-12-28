"""The first Curio API: a transparent recommender, not an LLM yet."""
import json
from pathlib import Path
from typing import Literal
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field
from ml.recommender import recommend

ROOT = Path(__file__).resolve().parents[1]
MODEL = ROOT/'artifacts/model.json'
app = FastAPI(title='Curio AI', version='0.1.0')

class MusicRequest(BaseModel):
    liked_item_ids: list[str] = Field(default_factory=list, max_length=50)
    genre: str | None = Field(default=None, max_length=80)
    limit: int = Field(default=5, ge=1, le=20)

class DiscoveryRequest(BaseModel):
    topic: str = Field(min_length=2, max_length=100)
    level: Literal['beginner','intermediate','advanced']
    minutes: int = Field(ge=10, le=240)


def artifact():
    if not MODEL.exists():
        raise HTTPException(status_code=503, detail='Run python -m ml.train from the project root first.')
    return json.loads(MODEL.read_text(encoding='utf-8'))


@app.get('/')
def home():
    return {'message': 'Curio AI is running', 'docs': '/docs'}


@app.get('/music/catalog')
def music_catalog():
    data = artifact()
    return {'dataset': data['dataset_label'], 'items': list(data['catalog'].values())[:100]}


@app.post('/music/recommend')
def music_recommend(request: MusicRequest):
    data = artifact()
    catalog = data['catalog']
    unknown = sorted(set(request.liked_item_ids) - set(catalog))
    if unknown:
        raise HTTPException(status_code=400, detail=f'Unknown item IDs: {unknown}')
    candidates = [i for i, row in catalog.items() if not request.genre or row['genre'].casefold() == request.genre.strip().casefold()]
    ranked = recommend(data['model'], request.liked_item_ids, request.limit, candidates)
    return {'dataset': data['dataset_label'], 'recommendations': [{**catalog[r['item_id']], **r} for r in ranked]}


@app.get('/music/evaluation')
def evaluation():
    data = artifact()
    return {'dataset': data['dataset_label'], **data['evaluation']}


@app.post('/curate')
def curate(request: DiscoveryRequest):
    # Preserves the previous learning-discovery endpoint from our first lesson.
    topic = request.topic
    return {'topic': topic, 'level': request.level, 'time_budget': request.minutes,
            'search_plan': [f'{topic} {request.level} introduction', f'{topic} explained with examples', f'{topic} practical applications'],
            'note': 'Rules-based search plan only; no platform API calls yet.'}
