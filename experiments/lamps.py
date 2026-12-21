"""48 outputs, either correct or one static transposition. No device I/O."""
from itertools import combinations

PINS = tuple(range(1, 49))
SWAPS = tuple(combinations(PINS, 2))


def patterns():
    bits = tuple(frozenset(i for i in PINS if i & (1 << k)) for k in range(6))
    parity = frozenset(i for i in PINS if bin(i).count("1") % 2)
    return {
        "all": (frozenset(PINS),),
        "odd-even": (bits[0], frozenset(PINS) - bits[0]),
        "spot-3-7": (frozenset([3]), frozenset([7])),
        "two-bits": bits[:2],
        "bits-0-2": (bits[0], bits[2]),
        "six-bits": bits,
        "parity": bits + (parity,),
        "chase": tuple(frozenset([i]) for i in PINS),
    }


def observe(frames, swapped=None, lost=None):
    """Physical positions, with independently known frame numbers."""
    physical = {i: i for i in PINS}
    if swapped:
        a, b = swapped
        physical[a], physical[b] = b, a
    return tuple((t, frozenset(physical[i] for i in frame))
                 for t, frame in enumerate(frames) if t != lost)


def trial(frames, lost=None):
    reference = observe(frames, lost=lost)
    missed = [pair for pair in SWAPS if observe(frames, pair, lost) == reference]
    # Independent cross-check: equal columns are indistinguishable.
    columns = {tuple(i in lit for _, lit in reference) for i in PINS}
    return {
        "frames": len(frames),
        "lost": lost,
        "distinct": len(columns),
        "same_as_good": missed,
        "good_if_guarded": "pass" if len(columns) == len(PINS) else "unknown",
    }


def cases():
    for name, frames in patterns().items():
        yield name, trial(frames)
        if name in ("six-bits", "parity", "chase"):
            yield name + "-lost0", trial(frames, lost=0)
