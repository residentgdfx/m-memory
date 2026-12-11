"""One new fixture per scenario family, not used in the main pilot counts."""
from dataclasses import asdict
import json
from admission import KINDS, world

if __name__ == "__main__":
    rows = []
    for i, kind in enumerate(KINDS):
        (a, _, c), (n, _, k, intact, expected) = world(i, 1800+i, 7000+i, i % 2 == 0, kind)
        rows.append(dict(scenario=kind, initial=asdict(a), before=asdict(c),
                         final=asdict(n), after=asdict(k), intact=intact, expected=expected))
    print(json.dumps(rows))
