

import json
from models.schemas import RecoveryCase


def load_cases(path: str = "synthetic_cases.json") -> list[RecoveryCase]:
    with open(path) as f:
        raw = json.load(f)
    return [RecoveryCase(**item) for item in raw]