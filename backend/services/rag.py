import json
import os
import re
import uuid
from collections import Counter, defaultdict
from typing import Dict, List

from dotenv import load_dotenv


STOPWORDS = set(
    """
    a an and are as at be by for from has have he her his i in is it its of on or our she that the their them they this to was we were will with you your yojana scheme govt government maharashtra
    """.split()
)


def simple_tokenize(text: str) -> List[str]:
    text = text.lower()
    text = re.sub(r"[^a-z0-9\s]", " ", text)
    tokens = [t for t in text.split() if t and t not in STOPWORDS]
    return tokens


class RAGService:
    def __init__(self, data_path: str) -> None:
        load_dotenv(os.path.join(os.path.dirname(data_path), "..", ".env"))
        self.data_path = data_path
        self._schemes: List[Dict] = []
        self._inv_index: Dict[str, List[int]] = defaultdict(list)
        self._title_boost = 2.0
        self.admin_key = os.getenv("ADMIN_KEY", "")
        self._load()

    def _load(self) -> None:
        if not os.path.exists(self.data_path):
            self._schemes = []
        else:
            with open(self.data_path, "r", encoding="utf-8") as f:
                self._schemes = json.load(f)
        self._build_index()

    def _save(self) -> None:
        os.makedirs(os.path.dirname(self.data_path), exist_ok=True)
        with open(self.data_path, "w", encoding="utf-8") as f:
            json.dump(self._schemes, f, ensure_ascii=False, indent=2)

    def _build_index(self) -> None:
        self._inv_index.clear()
        for idx, s in enumerate(self._schemes):
            chunks = [s.get("title", ""), s.get("description", ""), s.get("eligibility", ""), s.get("benefits", ""), s.get("documents", ""), s.get("how_to_apply", ""), " ".join(s.get("tags", []))]
            full = " \n ".join(chunks)
            for tok in set(simple_tokenize(full)):
                self._inv_index[tok].append(idx)

    def all_schemes(self) -> List[Dict]:
        return list(self._schemes)

    def add_scheme(self, data: Dict) -> Dict:
        new_id = data.get("id") or str(uuid.uuid4())
        item = {"id": new_id, **data}
        self._schemes.append(item)
        self._save()
        self._build_index()
        return item

    def search(self, query: str, top_k: int = 5) -> List[Dict]:
        q_tokens = simple_tokenize(query)
        if not q_tokens:
            return self._schemes[:top_k]

        candidate_scores: Dict[int, float] = defaultdict(float)
        q_counts = Counter(q_tokens)

        # Candidate selection via inverted index
        candidates = set()
        for tok in q_counts:
            for idx in self._inv_index.get(tok, []):
                candidates.add(idx)

        # Fallback: if no candidate from index, score all
        if not candidates:
            candidates = set(range(len(self._schemes)))

        for idx in candidates:
            s = self._schemes[idx]
            # Combine fields with title boosting
            title_toks = simple_tokenize(s.get("title", ""))
            body_toks = simple_tokenize(" ".join(
                [
                    s.get("description", ""),
                    s.get("eligibility", ""),
                    s.get("benefits", ""),
                    s.get("documents", ""),
                    s.get("how_to_apply", ""),
                    " ".join(s.get("tags", [])),
                ]
            ))
            body_counts = Counter(body_toks)
            title_counts = Counter(title_toks)

            score = 0.0
            for t, qf in q_counts.items():
                if t in title_counts:
                    score += self._title_boost * qf
                if t in body_counts:
                    score += 1.0 * qf
            candidate_scores[idx] = score

        ranked = sorted(candidate_scores.items(), key=lambda x: x[1], reverse=True)
        top = [self._schemes[i] for i, sc in ranked if sc > 0][:top_k]
        if not top:
            # If nothing scored > 0, return some diverse defaults
            top = self._schemes[:top_k]
        return top

    def suggest_followups(self, query: str, items: List[Dict]) -> List[str]:
        fups = [
            "Who is eligible?",
            "What documents are needed?",
            "How to apply online?",
            "Where is the nearest office?",
        ]
        # Light tweak based on category
        cats = {i.get("category", "").lower() for i in items}
        if any("farmer" in c for c in cats):
            fups.append("Is there any seasonal assistance?")
        return fups[:5]

