import json
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase
from fastapi.testclient import TestClient
from backend.main import app
from ml.recommender import fit, recommend, evaluate
from ml.import_listenbrainz import convert

class RecommenderTests(TestCase):
    def test_similarity_and_exclusions(self):
        events = [('a','x',1),('a','y',2),('b','x',3),('b','y',4),('c','z',5)]
        model = fit(events)
        self.assertEqual(model['similarities']['x']['y'], 1)
        ranked = recommend(model,['x'],k=3)
        self.assertEqual(ranked[0]['item_id'],'y')
        self.assertNotIn('x',[r['item_id'] for r in ranked])
        self.assertEqual(recommend(model,['x'],candidates=['z'])[0]['item_id'],'z')

    def test_temporal_holdout(self):
        events = [('a','x',1),('a','y',2),('b','x',1),('b','y',2),('c','y',1),('c','x',2)]
        result = evaluate(events)
        self.assertEqual(result['test_users'],3)
        self.assertEqual(result['train_events'],3)
        self.assertIn('item_item_cf', result['metrics'])

    def test_import_excludes_usernames(self):
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            source = root/'0.listens'
            sample = {'user_name':'private-example', 'listened_at':1700000000,
                      'track_metadata':{'track_name':'Fictional song','artist_name':'Fictional artist','additional_info':{}}}
            source.write_text(json.dumps(sample)+'\ninvalid\n',encoding='utf-8')
            report = convert(source,root/'output',100)
            self.assertEqual(report['accepted'],1)
            self.assertEqual(report['skipped'],1)
            self.assertNotIn('private-example',(root/'output/interactions.csv').read_text())

class ApiTests(TestCase):
    def setUp(self):
        self.client = TestClient(app)
    def test_catalog(self):
        self.assertEqual(self.client.get('/music/catalog').status_code,200)
    def test_recommendation(self):
        response = self.client.post('/music/recommend',json={'liked_item_ids':['m04'],'limit':3})
        self.assertEqual(response.status_code,200)
        items = response.json()['recommendations']
        self.assertTrue(items)
        self.assertNotIn('m04',[r['item_id'] for r in items])
    def test_invalid_request(self):
        self.assertEqual(self.client.post('/music/recommend',json={'liked_item_ids':['unknown']}).status_code,400)
        self.assertEqual(self.client.post('/music/recommend',json={'limit':0}).status_code,422)
    def test_learning(self):
        response = self.client.post('/curate',json={'topic':'SQL','level':'beginner','minutes':30})
        self.assertEqual(response.status_code,200)
        self.assertEqual(len(response.json()['search_plan']),3)
