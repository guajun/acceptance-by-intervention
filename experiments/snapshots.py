"""Real in-memory ZIPs, synthetic update policies and reader faults."""
from collections import Counter
from io import BytesIO
from warnings import catch_warnings, filterwarnings
from zipfile import ZIP_DEFLATED, ZIP_STORED, ZipFile

OLD = (("a", "old"), ("b", "keep"), ("d", "retired"))
NOW = (("a", "edit"), ("b", "keep"), ("c", "new"))
GOOD = ("copy", "reordered")
BAD = ("stale", "no-edit", "no-add", "no-delete", "corrupt-b", "swap-ac", "duplicate-b")
READERS = ("clear", "hide-c", "hide-d", "target-only-d")
RULES = ("count", "a+c", "a+d", "exact", "guarded", "audit")


def archive(rows, compression=ZIP_STORED):
    buffer = BytesIO()
    with ZipFile(buffer, "w", compression) as z, catch_warnings():
        filterwarnings("ignore", message="Duplicate name: 'b'", category=UserWarning)
        for name, value in rows:
            z.writestr(name, value)
    return buffer.getvalue()


def export(policy, source):
    """Apply one implementation to either an unchanged or a changed source."""
    if policy not in GOOD + BAD:
        raise ValueError(policy)
    if policy == "reordered":
        return archive(reversed(source), ZIP_DEFLATED)
    data, old = dict(source), dict(OLD)
    if policy == "stale":
        data = old
    elif policy == "no-edit":
        data["a"] = old["a"]
    elif policy == "no-add":
        data.pop("c", None)
    elif policy == "no-delete":
        data["d"] = old["d"]
    elif policy == "corrupt-b":
        data["b"] = "broken"
    elif policy == "swap-ac" and "c" in data:
        data["a"], data["c"] = data["c"], data["a"]
    rows = list(data.items())
    if policy == "duplicate-b":
        rows.append(("b", data["b"]))
    return archive(rows)


def read(blob, reader="clear", *, control=False):
    """Iterate ZipInfo objects so even identically named members are observed."""
    if reader not in READERS:
        raise ValueError(reader)
    hidden = {"hide-c": "c", "hide-d": "d"}.get(reader)
    if reader == "target-only-d" and not control:
        hidden = "d"
    with ZipFile(BytesIO(blob)) as z:
        return tuple((info.filename, z.read(info).decode("utf-8"))
                     for info in z.infolist() if info.filename != hidden)


CONTROL = (("a", "A"), ("b", "B"), ("c", "C"))
EXTRA = CONTROL + (("d", "D"),)


def controls(reader):
    # Independent fixture values. The negative control has one forbidden member.
    return [read(archive(rows), reader, control=True) for rows in (CONTROL, EXTRA)]


def check(observed, rule, calibration=None, names=None, *, ran=True):
    """Decide from observations, optional controls and listing, never policy labels."""
    if not ran:
        return "not-run"
    if observed is None:
        return "unknown"
    if rule == "audit":
        if names is None or Counter(names) != Counter(k for k, _ in observed):
            return "unknown"
    if rule in ("guarded", "audit"):
        if not calibration or len(calibration) != 2:
            return "unknown"
        positive, negative = calibration
        if Counter(positive) != Counter(CONTROL) or Counter(negative) != Counter(EXTRA):
            return "unknown"
    if rule == "count":
        ok = len(observed) == 3
    elif rule == "a+c":
        ok = ("a", "edit") in observed and ("c", "new") in observed
    elif rule == "a+d":
        ok = ("a", "edit") in observed and all(k != "d" for k, _ in observed)
    elif rule in ("exact", "guarded", "audit"):
        ok = Counter(observed) == Counter(NOW)
    else:
        raise ValueError(rule)
    return "pass" if ok else "fail"


def cases():
    for policy in GOOD + BAD:
        before, after = export(policy, OLD), export(policy, NOW)
        # Direct directory listing bypasses the simulated display filter only.
        with ZipFile(BytesIO(after)) as z:
            names = z.namelist()
        for reader in READERS:
            observation = read(after, reader)
            calibration = controls(reader)
            verdicts = {rule: check(observation, rule, calibration, names) for rule in RULES}
            yield {
                "policy": policy, "truth": "good" if policy in GOOD else "bad",
                "reader": reader, "before_clear": read(before), "after_clear": read(after),
                "observed": observation, "controls": calibration, "names": names,
                "verdicts": verdicts,
            }
