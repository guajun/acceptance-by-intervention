"""Facilitator's offline console. Show only the card output to participants."""
import argparse
from random import Random

import lamps


def deck(seed):
    # (physical swap, first frame lost). Match good/bad counts within each stratum.
    rng = Random(seed)
    fixed = [(3, 7), (2, 3), (1, 17), (16, 48)]
    extra = rng.sample([s for s in lamps.SWAPS if s not in fixed], 2)
    trials = ([(None, False)] * 4 + [(None, True)] * 2
              + [(pair, False) for pair in (fixed[0], fixed[2], *extra)]
              + [(pair, True) for pair in (fixed[1], fixed[3])])
    rng.shuffle(trials)
    return trials


def line(frame):
    cells = "".join("#" if pin in frame else "." for pin in lamps.PINS)
    return " ".join(cells[i:i+8] for i in range(0, len(cells), 8))


def card(trial, pattern):
    pair, lost = trial
    frames = lamps.patterns()[pattern]
    actual = dict(lamps.observe(frames, pair, 0 if lost else None))
    for t, frame in enumerate(frames):
        yield f"{t:02} REF  {line(frame)}"
        yield f"{t:02} OBS  {line(actual[t]) if t in actual else '[missing]'}"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("seed", type=int)
    parser.add_argument("trial", choices=["key"] + [str(i) for i in range(1, 13)])
    parser.add_argument("pattern", nargs="?", choices=list(lamps.patterns()))
    args = parser.parse_args()
    trials = deck(args.seed)
    if args.trial == "key":
        if args.pattern:
            parser.error("key takes no pattern")
        for i, (pair, lost) in enumerate(trials, 1):
            print(i, "bad" if pair else "good", pair, "lost0" if lost else "intact")
    elif args.pattern is None:
        parser.error("choose a pattern for this card")
    else:
        print("\n".join(card(trials[int(args.trial) - 1], args.pattern)))


if __name__ == "__main__":
    main()
