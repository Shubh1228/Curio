# Validation of the first milestone

Ran using Python 3.12 on the synthetic demo fixture: 32 fictional users, 15 fictional catalog entries, 128 events. One last distinct item per user was held out, leaving 96 training events. Both models used the same split.

| Algorithm | Recall@5 | NDCG@5 | Catalog coverage |
|---|---:|---:|---:|
| Popularity | 0.6562 | 0.3881 | 0.5333 |
| Item-item collaborative filtering | 1.0000 | 0.9728 | 1.0000 |

These unusually high collaborative-filtering results arise from deliberately simple fictional patterns, and are only a functional check. They are **not** results on real listener histories or evidence of production recommendation performance.

Seven automated tests passed. A running Uvicorn server returned a successful root response, a music recommendation response, and interactive API documentation. Windows setup commands are provided in the README; Windows itself was not tested here.
