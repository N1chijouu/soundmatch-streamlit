"""SoundMatch inference. Uses frozen Stage 3 artifacts, never retrains."""
from pathlib import Path
import json
import numpy as np
import pandas as pd
from scipy import sparse


def rank_top10(scores, seeds, popularity, k=10):
    scores = np.asarray(scores, dtype=np.float64).copy()
    if not np.isfinite(scores).all():
        raise ValueError('Skor model tidak valid.')
    scores[seeds] = -np.inf
    # Same ranking and tie-break as Stage 3: score, train popularity, catalog index.
    ids = np.arange(len(scores))
    ordered = np.lexsort((ids, -popularity, -scores))
    out = [int(i) for i in ordered if i not in seeds][:k]
    if len(out) != k:
        raise ValueError('Katalog tidak cukup untuk Top 10.')
    return out


class SoundMatch:
    def __init__(self, root):
        root = Path(root)
        models = root / 'models' / 'stage3'
        processed = root / 'data' / 'processed'
        self.catalog = pd.read_csv(models / 'catalog.csv', keep_default_na=False)
        self.config = json.loads((models / 'model_config.json').read_text(encoding='utf-8'))
        if self.config.get('smoke') or self.config.get('winner') != 'Item CF':
            raise ValueError('Gunakan hasil training final Stage 3 dengan pemenang Item CF.')
        self.pop = np.load(models / 'popularity.npy', allow_pickle=False)
        self.cf = sparse.load_npz(models / 'item_cf.npz').tocsr()
        self.genre = sparse.load_npz(models / 'genre_baseline.npz').tocsr()
        self.genre.data[:] = 1
        self.m = len(self.catalog)
        self.ids = self.catalog.artist_id.astype(int).tolist()
        self.names = self.catalog.artist.astype(str).tolist()
        if self.m < 15 or len(set(self.ids)) != self.m or self.ids != sorted(self.ids):
            raise ValueError('Urutan katalog tidak valid.')
        if self.cf.shape != (self.m, self.m) or self.genre.shape[0] != self.m or self.pop.shape != (self.m,):
            raise ValueError('Dimensi artefak model tidak cocok dengan katalog.')
        if not np.array_equal(self.pop, self.catalog.train_listeners.to_numpy()):
            raise ValueError('Popularitas tidak cocok dengan katalog.')
        self.genre_sizes = np.asarray(self.genre.sum(axis=1)).ravel()
        self.profiles = {}
        with (processed / 'artist_profiles.jsonl').open(encoding='utf-8') as f:
            for line in f:
                if line.strip():
                    p = json.loads(line)
                    self.profiles[int(p['artist_id'])] = p
        for aid, name in zip(self.ids, self.names):
            p = self.profiles.get(aid)
            if p is None or p['artist'] != name:
                raise ValueError(f'Profil artis tidak cocok: {aid}')
        songs = pd.read_csv(processed / 'song_metadata.csv', usecols=['artist_id','song'], keep_default_na=False)
        songs = songs.drop_duplicates().sort_values(['artist_id','song'], kind='stable')
        self.songs = {int(a): group.song.head(3).tolist() for a, group in songs.groupby('artist_id', sort=False)}

    def recommend(self, seeds, mode='personal'):
        seeds = [int(i) for i in seeds]
        if not 3 <= len(seeds) <= 5 or len(set(seeds)) != len(seeds) or any(i < 0 or i >= self.m for i in seeds):
            raise ValueError('Pilih 3–5 artis yang berbeda dari katalog.')
        if mode == 'personal':
            scores = np.asarray(self.cf[seeds].sum(axis=0)).ravel() / len(seeds)
            # The positive row values are directed retained neighbor similarities.
            contributions = self.cf[seeds].toarray()
        elif mode == 'genre':
            union = sparse.csr_matrix(self.genre[seeds].sum(axis=0))
            union.data[:] = 1
            inter = (union @ self.genre.T).toarray().ravel()
            denom = float(union.sum()) + self.genre_sizes - inter
            scores = np.divide(inter, denom, out=np.zeros_like(inter), where=denom > 0)
            contributions = None
        else:
            raise ValueError('Metode tidak dikenal.')
        ranked = rank_top10(scores, seeds, self.pop)
        seed_genres = set().union(*(self.profiles[self.ids[i]]['genres'] for i in seeds))
        result = []
        for pos in ranked:
            p = self.profiles[self.ids[pos]]
            genre_list = sorted(p['genres'], key=lambda k: (-p['genres'][k], k))
            tags = sorted(p['tags'], key=lambda k: (-p['tags'][k], k))
            strongest = []
            if contributions is not None:
                strongest = [(self.names[seeds[j]], float(contributions[j,pos])) for j in range(len(seeds)) if contributions[j,pos] > 0]
                strongest.sort(key=lambda x: -x[1])
            result.append({'artist': self.names[pos], 'artist_id': self.ids[pos], 'score': float(scores[pos]),
                           'genres': genre_list[:4], 'tags': tags[:5], 'songs': self.songs.get(self.ids[pos], []),
                           'strongest': strongest, 'overlap': sorted(seed_genres & set(genre_list)),
                           'train_listeners': int(self.pop[pos])})
        return result
