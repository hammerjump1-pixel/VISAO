import json
import os

class RankingManager:
    def __init__(self, filepath='ranking.json'):
        self.filepath = filepath
        self.ranking = self._load_ranking()

    def _load_ranking(self):
        if os.path.exists(self.filepath):
            try:
                with open(self.filepath, 'r') as f:
                    return json.load(f)
            except Exception:
                return []
        return []

    def _save_ranking(self):
        try:
            with open(self.filepath, 'w') as f:
                json.dump(self.ranking, f, indent=4)
        except Exception:
            pass

    def add_score(self, name, score):
        self.ranking.append({'name': name, 'score': score})
        self.ranking.sort(key=lambda x: x['score'], reverse=True)
        self.ranking = self.ranking[:10]
        self._save_ranking()

    def get_top10(self):
        return self.ranking
