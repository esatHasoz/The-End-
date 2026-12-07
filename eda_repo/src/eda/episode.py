from __future__ import annotations

import numpy as np
import pandas as pd

from .config import (
    BUFFER_MIN, EPISODE_GAP_MIN, FALLBACK_BLOCKS, GAP_FRACTION, MIN_PER_SPLIT, RATIOS, SEED,
    SINGLE_EPISODE, TEST_BENIGN_SHARE, BENIGN_CHUNK_SHARE,
)
from .split import _blocks, _counts, _time_order


def to_seconds(t):
    t = pd.Series(t).reset_index(drop=True)
    if pd.api.types.is_datetime64_any_dtype(t):
        v = t.to_numpy(dtype="datetime64[ns]").astype("int64").astype("float64") / 1e9
        v[t.isna().to_numpy()] = np.nan
        return v
    return pd.to_numeric(t, errors="coerce").to_numpy(dtype="float64")


def class_episodes(t, labels, benign, gap_s):
    rows = []
    for cls in sorted(set(labels) - {benign}):
        tc = np.sort(t[labels == cls])
        if not len(tc):
            continue
        cut = np.flatnonzero(np.diff(tc) > gap_s)
        starts = np.r_[0, cut + 1]
        ends = np.r_[cut, len(tc) - 1]
        for s, e in zip(starts, ends):
            rows.append((cls, float(tc[s]), float(tc[e]), int(e - s + 1)))
    return pd.DataFrame(rows, columns=["class", "start", "end", "n"])


def merge_segments(episodes, gap_s):
    segs = []
    for r in episodes.sort_values("start").itertuples():
        if segs and r.start <= segs[-1][1] + gap_s:
            segs[-1][1] = max(segs[-1][1], r.end)
        else:
            segs.append([r.start, r.end])
    return np.array(segs, dtype="float64").reshape(-1, 2)


def build_zones(segs, t, is_benign, gap_s, chunk_share):
    if not len(segs):
        return np.zeros(0), np.zeros(0, dtype=bool)
    k = len(segs)
    mids = (segs[:-1, 1] + segs[1:, 0]) / 2
    lo = np.maximum(segs[:, 0] - gap_s, np.r_[-np.inf, mids])
    hi = np.minimum(segs[:, 1] + gap_s, np.r_[mids, np.inf])
    cuts, kinds = [], []
    quiet = [(-np.inf, lo[0])] + [(hi[i], lo[i + 1]) for i in range(k - 1)] + [(hi[-1], np.inf)]
    tb = t[is_benign]
    total = max(len(tb), 1)
    for i in range(k + 1):
        qlo, qhi = quiet[i]
        inside = np.sort(tb[(tb > qlo) & (tb < qhi)]) if qhi > qlo else np.zeros(0)
        pieces = int(np.ceil(len(inside) / (chunk_share * total))) if len(inside) else 0
        if i > 0:
            cuts.append(qlo)
            kinds.append("benign")
        if pieces > 1:
            q = inside[(np.arange(1, pieces) * len(inside)) // pieces]
            for x in q:
                cuts.append(float(x))
                kinds.append("benign")
        if i < k:
            if qhi > qlo or i > 0:
                cuts.append(lo[i])
                kinds.append("attack")
    cuts = np.asarray(cuts, dtype="float64")
    return cuts, np.asarray(kinds, dtype=object)


def major_zones(zone, labels, cls, min_rows):
    z, n = np.unique(zone[labels == cls], return_counts=True)
    return z[n >= min_rows]


def assign_segments(zone, labels, benign, n_zones, test_share, min_rows):
    zone_split = np.full(n_zones, "", dtype=object)
    if n_zones < 2:
        return None
    attacks = sorted(set(labels) - {benign})
    zones_of = {c: major_zones(zone, labels, c, min_rows) for c in attacks}
    multi = sorted((c for c in attacks if len(zones_of[c]) >= 2),
                   key=lambda c: (len(zones_of[c]), -int((labels == c).sum())))
    for c in multi:
        zs = list(zones_of[c])
        free = [z for z in zs if zone_split[z] == ""]
        roles = {zone_split[z] for z in zs} - {""}
        if "test" not in roles and free and ("train" in roles or len(free) >= 2):
            zone_split[free[-1]] = "test"
            free = free[:-1]
        if "train" not in {zone_split[z] for z in zs} and free:
            zone_split[free[0]] = "train"
    ben = np.bincount(zone[labels == benign], minlength=n_zones).astype("float64")
    total = max(ben.sum(), 1.0)
    for z in range(n_zones - 1, -1, -1):
        if zone_split[z]:
            continue
        share = ben[zone_split == "test"].sum() / total
        zone_split[z] = "test" if share < test_share else "train"
    if not (zone_split == "train").any() or ben[zone_split == "train"].sum() == 0:
        return None
    if not (zone_split == "test").any():
        return None
    return zone_split


def _within(order, n_min):
    lab = _time_order(order, RATIOS, int(len(order) * GAP_FRACTION))
    method = "within_episode"
    c = _counts(lab)
    if min(c["train"], c["val"], c["test"]) < n_min and len(order) >= 3:
        lab = _blocks(order, RATIOS, GAP_FRACTION, FALLBACK_BLOCKS, np.random.default_rng(SEED))
        method = "within_episode_blocks"
    if len(order) < 3:
        lab = np.full(len(order), "train", dtype=object)
        method = "too_small"
    return lab, method


def _iso(s):
    return str(pd.Timestamp(s, unit="s")) if np.isfinite(s) else ""


def episode_split(labels, times, benign, gap_min=EPISODE_GAP_MIN, buffer_min=BUFFER_MIN,
                  test_share=TEST_BENIGN_SHARE, single=SINGLE_EPISODE, min_per_split=MIN_PER_SPLIT,
                  chunk_share=BENIGN_CHUNK_SHARE):
    labels = np.asarray(pd.Series(labels).astype(str), dtype=object)
    t = to_seconds(times)
    n = len(labels)
    gap_s, buf_s = gap_min * 60.0, buffer_min * 60.0
    val_frac = RATIOS[1] / (RATIOS[0] + RATIOS[1])
    split = np.full(n, "no_time", dtype=object)
    view = np.full(n, "", dtype=object)
    segment = np.full(n, -1, dtype=np.int64)
    ok_time = np.isfinite(t)
    labels_v, t_v = labels[ok_time], t[ok_time]
    pos_v = np.flatnonzero(ok_time)

    episodes = class_episodes(t_v, labels_v, benign, gap_s)
    big = episodes[episodes["n"] >= min_per_split] if len(episodes) else episodes
    segs = merge_segments(big, gap_s) if len(big) else np.zeros((0, 2))
    cuts, _ = build_zones(segs, t_v, labels_v == benign, gap_s, chunk_share)
    bounds = np.unique(cuts[np.isfinite(cuts)])
    zone_all = np.searchsorted(bounds, t_v, side="right")
    used = np.unique(zone_all)
    remap = np.full(len(bounds) + 1, -1, dtype=np.int64)
    remap[used] = np.arange(len(used))
    zone = remap[zone_all]
    bounds = bounds[used[1:] - 1] if len(used) > 1 else np.zeros(0)
    n_zones = max(len(used), 1)
    zone_split = assign_segments(zone, labels_v, benign, n_zones, test_share, min_per_split)
    degenerate = zone_split is None
    if degenerate:
        zone_split = np.full(n_zones, "train", dtype=object)
    segment[pos_v] = zone

    lab_v = np.full(len(t_v), "gap", dtype=object)
    view_v = np.full(len(t_v), "", dtype=object)
    rows = []
    for cls in sorted(set(labels_v)):
        idx = np.flatnonzero(labels_v == cls)
        order = idx[np.argsort(t_v[idx], kind="stable")]
        roles = zone_split[zone[order]]
        major = major_zones(zone, labels_v, cls, min_per_split) if cls != benign else np.unique(zone[order])
        major_roles = set(zone_split[major])
        has_train = "train" in major_roles
        has_test = "test" in major_roles
        is_benign = cls == benign
        n_seg = int(len(np.unique(zone[order])))
        if not degenerate and (is_benign or (has_train and has_test)):
            tr = order[roles == "train"]
            te = order[roles == "test"]
            n_tr = len(tr)
            n_va = int(round(n_tr * val_frac))
            g = int(n_tr * GAP_FRACTION)
            lab = np.full(n_tr, "train", dtype=object)
            if n_va > 0:
                lab[n_tr - n_va:] = "val"
                lab[max(0, n_tr - n_va - g):n_tr - n_va] = "gap"
            lab_v[tr] = lab
            lab_v[te] = "test"
            view_v[te] = "heldout"
            method = "segments" if is_benign else "heldout_segments+within_val"
        elif not degenerate and single == "unseen" and has_test and not has_train and len(major) > 0:
            lab_v[order] = "test"
            view_v[order] = "heldout"
            method = "unseen_test"
        else:
            lab, method = _within(order, min_per_split)
            lab_v[order] = lab
            view_v[order[lab == "test"]] = "within"
        rows.append({"class": cls, "n": len(order), "segments": n_seg, "major_segments": int(len(major)),
                     "test_segments": int(len(np.unique(zone[order][roles == "test"]))),
                     "method": method})

    if len(bounds) and not degenerate:
        diff = np.flatnonzero(zone_split[:-1] != zone_split[1:])
        if len(diff):
            b = bounds[diff]
            near = np.zeros(len(t_v), dtype=bool)
            for x in b:
                near |= np.abs(t_v - x) < buf_s
            near &= view_v != "within"
            near &= lab_v != "gap"
            lab_v[near] = "gap"
            view_v[near] = ""

    split[pos_v] = lab_v
    view[pos_v] = view_v

    for r in rows:
        m = labels_v == r["class"]
        lv, vv = lab_v[m], view_v[m]
        r.update({
            "train": int((lv == "train").sum()), "val": int((lv == "val").sum()),
            "test_heldout": int(((lv == "test") & (vv == "heldout")).sum()),
            "test_within": int(((lv == "test") & (vv == "within")).sum()),
            "gap": int((lv == "gap").sum()),
        })
        test_n = r["test_heldout"] + r["test_within"]
        r["ok"] = bool(min(r["train"], r["val"], test_n) >= min_per_split) if r["method"] != "unseen_test" \
            else bool(test_n >= min_per_split)
        r["heldout_ok"] = bool(r["test_heldout"] >= min_per_split)
    report = pd.DataFrame(rows)[["class", "n", "train", "val", "test_heldout", "test_within", "gap",
                                 "segments", "major_segments", "test_segments", "method", "ok", "heldout_ok"]]

    seg_rows = []
    for z in range(n_zones):
        m = zone == z
        cls = pd.Series(labels_v[m & (labels_v != benign)]).value_counts()
        tz = t_v[m]
        seg_rows.append({
            "segment": z,
            "start": _iso(tz.min()) if len(tz) else "",
            "end": _iso(tz.max()) if len(tz) else "",
            "split": zone_split[z],
            "rows": int(m.sum()),
            "benign": int((m & (labels_v == benign)).sum()),
            "attack": int(cls.sum()),
            "attack_classes": "; ".join(f"{k} ({v:,})" for k, v in cls.items()),
        })
    segments = pd.DataFrame(seg_rows)
    ben = labels_v == benign
    info = {
        "method": "episode",
        "episode_gap_min": gap_min,
        "buffer_min": buffer_min,
        "test_benign_share_target": test_share,
        "single_episode_policy": single,
        "episodes": int(len(episodes)),
        "attack_segments": int(len(segs)),
        "segments": int(n_zones),
        "test_segments": int((zone_split == "test").sum()) if not degenerate else 0,
        "degenerate": bool(degenerate),
        "benign_test_share": round(float(((lab_v == "test") & ben).sum() / max(ben.sum(), 1)), 4),
        "heldout_rows": int((view_v == "heldout").sum()),
        "within_test_rows": int((view_v == "within").sum()),
        "heldout_attack_rows": int(((view_v == "heldout") & ~ben).sum()),
        "heldout_benign_rows": int(((view_v == "heldout") & ben).sum()),
    }
    return (pd.Series(split), pd.Series(view), pd.Series(segment), report, segments, info,
            episodes.assign(start=episodes["start"].map(_iso), end=episodes["end"].map(_iso)))


def summary_markdown(name, report, segments, info):
    held = report.loc[report["method"].isin(["heldout_segments+within_val", "unseen_test"]), "class"].tolist()
    within = report.loc[report["method"].str.startswith("within"), "class"].tolist()
    lines = [
        f"# Split summary: {name}",
        "",
        f"- Method: episode split (gap {info['episode_gap_min']} min, buffer {info['buffer_min']} min, "
        f"single-segment policy `{info['single_episode_policy']}`)",
        f"- Episodes: {info['episodes']}, segments: {info['segments']}, test segments: {info['test_segments']}",
        f"- Benign share in test: {info['benign_test_share']:.1%}",
        f"- Held-out test rows: {info['heldout_rows']:,} (benign {info['heldout_benign_rows']:,}, "
        f"attack {info['heldout_attack_rows']:,}); within-episode test rows: {info['within_test_rows']:,}",
        "",
    ]
    if info["degenerate"]:
        lines += ["**No held-out segment could be formed. Every class is split inside its episode "
                  "(within). Only the within view exists for this dataset.**", ""]
    lines += [
        f"**Held-out attack classes:** {', '.join(held) or 'none'}",
        "",
        f"**Within-episode classes (optimistic):** {', '.join(within) or 'none'}",
        "",
        "## Classes",
        "",
        "| " + " | ".join(report.columns) + " |",
        "|" + "|".join(["---"] * len(report.columns)) + "|",
    ]
    lines += ["| " + " | ".join(str(v) for v in r) + " |" for r in report.itertuples(index=False)]
    lines += ["", "## Segments", "",
              "| " + " | ".join(segments.columns) + " |",
              "|" + "|".join(["---"] * len(segments.columns)) + "|"]
    lines += ["| " + " | ".join(str(v) for v in r) + " |" for r in segments.itertuples(index=False)]
    return "\n".join(lines) + "\n"
