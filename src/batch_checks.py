"""Run box rules and lot rules over a group's six lots, then write batch_report.json.

    python src/batch_checks.py data --out ket-qua/batch_report.json --flags ket-qua/flags.csv
    python src/batch_checks.py data --fixed ket-qua --out ket-qua/batch_report_sau_sua.json

`data` holds lo1 … lo6 from the coach's zip, each with prelabel.json and lidar/<frame>.bin.
With --fixed DIR, a lot whose DIR/lo<n>_fixed.json exists is read from that file instead.

Two kinds of rules, found by name:
  rule_*(box, ctx)        -> list of E codes for one box
  batch_rule_*(lot, ctx)  -> {"flag": bool, "type": "L-…", "evidence": {...}} for a whole lot
`lot` is the list of every box in the lot (all frames). `ctx` gives ctx.points_in(box),
ctx.ground_z(box) and ctx.neighbors(box, r), each read from the frame the box belongs to.
The starter ships three box rules from Day 24 and ONE lot rule (median box base per class).
The other lot rules, and the thresholds, are the group's work: write them from audit_plan.md.
"""

import argparse
import csv
import json
import math
from pathlib import Path
import re
import statistics
import sys

import numpy as np

# Table 4.3: (min, max) of length, width, height in metres
SIZES = {
    "Car": ((3.8, 5.3), (1.7, 2.1), (1.4, 2.1)),
    "Truck": ((2.0, 16.0), (1.5, 2.6), (0.8, 4.1)),
    "Bus": ((10.0, 18.5), (2.5, 3.1), (3.0, 3.5)),
    "Cyclist": ((1.6, 3.5), (0.5, 1.5), (1.4, 2.0)),
    "Pedestrian": ((0.3, 0.9), (0.3, 0.9), (0.9, 1.95)),
}
# Median box base (z - h/2) per class over the VF reference labels, in metres
REF_BASE = {"Car": -1.74, "Truck": -1.65, "Bus": -1.73, "Cyclist": -1.56, "Pedestrian": -1.46}
REF_CAR_SIZE = (4.42, 1.80, 1.55)
LOT_TYPES = ("L-YAW", "L-SIZE", "L-Z", "L-XY", "L-OTHER", "L-NONE")
MAX_RANGE = 50.0


def ang_diff(a, b):
    """Smallest unsigned angle difference in radians, in [0, pi]."""
    d = abs(a - b) % math.tau
    return min(d, math.tau - d)


class LotContext:
    """Point clouds and boxes of one lot. Every method takes a box and uses that box's frame."""

    def __init__(self, lot_dir, boxes):
        self.lot_dir = Path(lot_dir)
        self.by_frame = {}
        for box in boxes:
            self.by_frame.setdefault(box["frame"], []).append(box)
        self._points = {}

    def points(self, frame):
        if frame not in self._points:
            path = self.lot_dir / "lidar" / f"{frame}.bin"
            if not path.is_file() or not path.stat().st_size or path.stat().st_size % 16:
                raise ValueError(f"{path}: thiếu hoặc sai kích thước BIN (float32 x 4)")
            self._points[frame] = np.fromfile(path, dtype="<f4").reshape(-1, 4)
        return self._points[frame]

    def footprint(self, box):
        pts = self.points(box["frame"])
        dx, dy = pts[:, 0] - box["x"], pts[:, 1] - box["y"]
        c, s = math.cos(box["yaw"]), math.sin(box["yaw"])
        return pts, abs(c * dx + s * dy), abs(-s * dx + c * dy)

    def points_in(self, box):
        pts, u, v = self.footprint(box)
        return pts[(u <= box["l"] / 2) & (v <= box["w"] / 2) & (abs(pts[:, 2] - box["z"]) <= box["h"] / 2)]

    def ground_z(self, box):
        """5th percentile of the ring 0–4 m around the footprint, or None when the ring is too sparse."""
        pts, u, v = self.footprint(box)
        l, w = box["l"] / 2, box["w"] / 2
        z = pts[(u <= l + 4) & (v <= w + 4) & ((u > l) | (v > w)), 2]
        if len(z) < 12:
            return None
        ground = float(np.percentile(z, 5))
        if np.count_nonzero((z >= ground - 0.1) & (z <= ground + 0.15)) < 12:
            return None
        return ground

    def neighbors(self, box, radius):
        return [o for o in self.by_frame.get(box["frame"], ()) if o is not box
                and math.hypot(o["x"] - box["x"], o["y"] - box["y"]) <= radius]


def base(box):
    return box["z"] - box["h"] / 2


# ---- Box rules (Day 24). Each returns a list of E codes. ----

def rule_base(box, ctx):
    ground = ctx.ground_z(box)
    return ["E2"] if ground is not None and abs(base(box) - ground) > 0.3 else []


def rule_size(box, ctx):
    bounds = [(low * 0.85, high * 1.15) for low, high in SIZES[box["label"]]]
    return ["E3"] if any(not low <= box[k] <= high for k, (low, high) in zip("lwh", bounds)) else []


def rule_points(box, ctx):
    # Few points are a reason to look for E6, but a real object far away or occluded also has few.
    return ["E6"] if len(ctx.points_in(box)) < 5 else []


# ---- Lot rules. Each returns {"flag", "type", "evidence"}. ----

def batch_rule_base(lot, ctx):
    """Detect whole-lot elevation offset (L-Z) via ground_z relative base and REF_BASE fallback."""
    evidence, flag = {}, False
    for cls, ref in REF_BASE.items():
        group = [b for b in lot if b["label"] == cls]
        if len(group) < 10:
            continue
        key = cls.lower()
        values = [base(b) for b in group]
        median = round(statistics.median(values), 3)
        dz_vals, e2_count = [], 0
        for b in group:
            g = ctx.ground_z(b)
            if g is not None:
                dz = base(b) - g
                dz_vals.append(dz)
                if abs(dz) > 0.3:
                    e2_count += 1
        e2_rate = round(e2_count / len(group), 3)
        evidence[f"median_base_{key}"] = median
        evidence[f"n_{key}"] = len(group)
        evidence[f"n_ground_{key}"] = len(dz_vals)
        evidence[f"e2_rate_{key}"] = e2_rate
        expected_offset = 0.0 if cls in ("Car", "Truck", "Bus") else round(ref - (-1.74), 3)
        if len(dz_vals) >= 10:
            med_dz = round(statistics.median(dz_vals), 3)
            evidence[f"median_dz_ground_{key}"] = med_dz
            if abs(med_dz - expected_offset) > 0.30 and e2_rate >= 0.55 and abs(median - ref) > 0.25:
                flag = True
                evidence[f"ref_{key}"] = ref
                evidence[f"dz_est_{key}"] = round(expected_offset - med_dz, 3)
        elif abs(median - ref) > 0.30:
            flag = True
            evidence[f"ref_{key}"] = ref
            evidence[f"dz_est_{key}"] = round(ref - median, 3)
    return {"flag": flag, "type": "L-Z" if flag else "L-NONE", "evidence": evidence}


def batch_rule_size(lot, ctx):
    """Detect whole-lot dimension scaling (L-SIZE) against Table 4.3 and Car reference size."""
    evidence, flag = {}, False
    for cls, bounds in SIZES.items():
        group = [b for b in lot if b["label"] == cls]
        if len(group) < 12:
            continue
        key = cls.lower()
        med_l, med_w, med_h = (round(statistics.median(b[k] for b in group), 3) for k in "lwh")
        inside = sum(all(lo <= b[k] <= hi for k, (lo, hi) in zip("lwh", bounds)) for b in group)
        in_rate = round(inside / len(group), 3)
        e3_rate = round(sum(bool(rule_size(b, ctx)) for b in group) / len(group), 3)
        evidence[f"median_l_{key}"] = med_l
        evidence[f"median_w_{key}"] = med_w
        evidence[f"median_h_{key}"] = med_h
        evidence[f"in_table_4_3_{key}"] = in_rate
        evidence[f"e3_rate_{key}"] = e3_rate
        out_dims = sum(not lo <= m <= hi for m, (lo, hi) in zip((med_l, med_w, med_h), bounds))
        bad_ratios = 0
        if cls == "Car":
            ratios = [m / ref for m, ref in zip((med_l, med_w, med_h), REF_CAR_SIZE)]
            evidence["scale_est_l_car"] = round(REF_CAR_SIZE[0] / med_l, 3)
            evidence["scale_est_w_car"] = round(REF_CAR_SIZE[1] / med_w, 3)
            evidence["scale_est_h_car"] = round(REF_CAR_SIZE[2] / med_h, 3)
            bad_ratios = sum(not 0.85 <= r <= 1.15 for r in ratios)
        if e3_rate > 0.30 or in_rate < 0.25 or out_dims >= 2 or bad_ratios >= 2:
            flag = True
    return {"flag": flag, "type": "L-SIZE" if flag else "L-NONE", "evidence": evidence}


def _xy_shift_score(cached, dx, dy):
    if not cached:
        return 0.0
    total = 0.0
    for b, pts, c, s in cached:
        if len(pts) == 0:
            continue
        px = pts[:, 0] - (b["x"] + dx)
        py = pts[:, 1] - (b["y"] + dy)
        u = np.abs(c * px + s * py)
        v = np.abs(-s * px + c * py)
        total += math.log1p(int(np.count_nonzero((u <= b["l"] / 2) & (v <= b["w"] / 2))))
    return total / len(cached)


def batch_rule_xy(lot, ctx):
    """Detect whole-lot horizontal translation (L-XY) via inside centroids and LiDAR containment gain."""
    evidence = {}
    for cls in SIZES:
        group = [b for b in lot if b["label"] == cls]
        if len(group) < 5:
            continue
        key = cls.lower()
        dxs, dys, dus, dvs = [], [], [], []
        for b in group:
            pts_in = ctx.points_in(b)
            if len(pts_in) >= 10:
                dx = float(np.mean(pts_in[:, 0]) - b["x"])
                dy = float(np.mean(pts_in[:, 1]) - b["y"])
                c, s = math.cos(b["yaw"]), math.sin(b["yaw"])
                dxs.append(dx)
                dys.append(dy)
                dus.append(c * dx + s * dy)
                dvs.append(-s * dx + c * dy)
        if len(dxs) >= 5:
            med_dx = round(statistics.median(dxs), 3)
            med_dy = round(statistics.median(dys), 3)
            evidence[f"median_dx_{key}"] = med_dx
            evidence[f"median_dy_{key}"] = med_dy
            evidence[f"median_dxy_{key}"] = round(math.hypot(med_dx, med_dy), 3)
            evidence[f"median_du_{key}"] = round(statistics.median(dus), 3)
            evidence[f"median_dv_{key}"] = round(statistics.median(dvs), 3)

    cached = []
    for b in lot:
        pts = ctx.points(b["frame"])
        g = ctx.ground_z(b)
        z_floor = (g if g is not None else base(b)) + 0.20
        mask = ((np.abs(pts[:, 0] - b["x"]) <= b["l"] / 2 + 2.0)
                & (np.abs(pts[:, 1] - b["y"]) <= b["w"] / 2 + 2.0)
                & (pts[:, 2] >= z_floor) & (pts[:, 2] <= b["z"] + b["h"] / 2 + 0.5))
        cached.append((b, pts[mask], math.cos(b["yaw"]), math.sin(b["yaw"])))

    base_score = _xy_shift_score(cached, 0.0, 0.0)
    best_score, best_dx, best_dy = base_score, 0.0, 0.0
    for dx in np.linspace(-1.0, 1.0, 11):
        for dy in np.linspace(-1.0, 1.0, 11):
            sc = _xy_shift_score(cached, float(dx), float(dy))
            if sc > best_score:
                best_score, best_dx, best_dy = sc, float(dx), float(dy)
    cx, cy = best_dx, best_dy
    for dx in np.linspace(cx - 0.16, cx + 0.16, 5):
        for dy in np.linspace(cy - 0.16, cy + 0.16, 5):
            sc = _xy_shift_score(cached, float(dx), float(dy))
            if sc > best_score:
                best_score, best_dx, best_dy = sc, float(dx), float(dy)

    best_hypot = round(math.hypot(best_dx, best_dy), 3)
    log_gain = round(best_score - base_score, 3)
    evidence["best_fix_dx"] = round(best_dx, 2)
    evidence["best_fix_dy"] = round(best_dy, 2)
    evidence["best_fix_hypot"] = best_hypot
    evidence["xy_log_gain"] = log_gain
    flag = bool(cached) and best_hypot >= 0.30 and log_gain >= 0.25
    return {"flag": flag, "type": "L-XY" if flag else "L-NONE", "evidence": evidence}


def batch_rule_yaw(lot, ctx):
    """Detect whole-lot heading errors (L-YAW): flipped Cyclists vs nearby Cars, or 90-deg Car spans."""
    evidence, flag = {}, False
    cyc_pairs, cyc_aligned, cyc_opp, cyc_angs = 0, 0, 0, []
    span_us, span_vs = [], []
    for b in lot:
        if b["label"] == "Cyclist":
            cars = [o for o in ctx.neighbors(b, 8.0) if o["label"] == "Car"]
            if cars:
                nearest = min(cars, key=lambda o: math.hypot(o["x"] - b["x"], o["y"] - b["y"]))
                deg = math.degrees(ang_diff(b["yaw"], nearest["yaw"]))
                cyc_pairs += 1
                cyc_angs.append(deg)
                if deg < 45.0:
                    cyc_aligned += 1
                elif deg > 135.0:
                    cyc_opp += 1
        elif b["label"] == "Car" and len(ctx.points_in(b)) >= 20:
            pts, u, v = ctx.footprint(b)
            g = ctx.ground_z(b)
            z_floor = (g if g is not None else base(b)) + 0.25
            r = max(b["l"], b["w"]) / 2
            dx = pts[:, 0] - b["x"]
            dy = pts[:, 1] - b["y"]
            c, s = math.cos(b["yaw"]), math.sin(b["yaw"])
            su = c * dx + s * dy
            sv = -s * dx + c * dy
            mask = (u <= r) & (v <= r) & (pts[:, 2] >= z_floor) & (pts[:, 2] <= b["z"] + b["h"] / 2 + 0.3)
            if int(np.count_nonzero(mask)) >= 20:
                span_us.append(float(np.percentile(su[mask], 90) - np.percentile(su[mask], 10)))
                span_vs.append(float(np.percentile(sv[mask], 90) - np.percentile(sv[mask], 10)))
    if cyc_pairs > 0:
        collinear = cyc_aligned + cyc_opp
        col_rate = round(cyc_opp / collinear, 3) if collinear > 0 else 0.0
        mean_ang = round(sum(cyc_angs) / len(cyc_angs), 1)
        evidence["cyc_pairs"] = cyc_pairs
        evidence["cyc_aligned"] = cyc_aligned
        evidence["cyc_opp"] = cyc_opp
        evidence["cyc_opp_car_rate"] = round(cyc_opp / cyc_pairs, 3)
        evidence["cyc_opp_collinear_rate"] = col_rate
        evidence["cyc_mean_ang_deg"] = mean_ang
        if cyc_pairs >= 5 and collinear >= 5 and col_rate >= 0.65 and mean_ang > 105.0:
            flag = True
    if span_us:
        med_su = round(statistics.median(span_us), 3)
        med_sv = round(statistics.median(span_vs), 3)
        evidence["n_car_span"] = len(span_us)
        evidence["car_median_span_u"] = med_su
        evidence["car_median_span_v"] = med_sv
        if len(span_us) >= 5 and med_sv > med_su and med_sv > 2.2:
            flag = True
    return {"flag": flag, "type": "L-YAW" if flag else "L-NONE", "evidence": evidence}


def batch_rule_ghost(lot, ctx):
    """Detect systematic ghost/empty boxes (L-OTHER) when E6 rate dominates a class."""
    evidence, flag = {}, False
    for cls in SIZES:
        group = [b for b in lot if b["label"] == cls]
        if len(group) < 10:
            continue
        key = cls.lower()
        e2_rate = round(sum(bool(rule_base(b, ctx)) for b in group) / len(group), 3)
        e3_rate = round(sum(bool(rule_size(b, ctx)) for b in group) / len(group), 3)
        e6_rate = round(sum(bool(rule_points(b, ctx)) for b in group) / len(group), 3)
        evidence[f"e2_rate_{key}"] = e2_rate
        evidence[f"e3_rate_{key}"] = e3_rate
        evidence[f"e6_rate_{key}"] = e6_rate
        if e6_rate >= 0.55:
            flag = True
    return {"flag": flag, "type": "L-OTHER" if flag else "L-NONE", "evidence": evidence}


def read_lot(path):
    """Boxes of one lot file. box_id is p<n>, the box's position in its frame, as prelabel.py push and to-csv use."""
    doc = json.loads(Path(path).read_text(encoding="utf-8"))
    boxes = []
    for frame, items in sorted(doc["frames"].items()):
        if re.fullmatch(r"s\d{2}f\d{2}", frame) is None:
            raise ValueError(f"{path}: tên frame không đúng dạng sSSfII: {frame}")
        for n, raw in enumerate(items, 1):
            box = {k: float(raw[src]) for k, src in
                   (("x", "x"), ("y", "y"), ("z", "z"), ("l", "length"), ("w", "width"), ("h", "height"))}
            box["yaw"] = float(raw["yaw"]) % math.tau
            if not all(map(math.isfinite, box.values())) or min(box["l"], box["w"], box["h"]) <= 0:
                raise ValueError(f"{path} frame {frame} hộp {n}: số không hữu hạn hoặc kích thước <= 0")
            if raw["label"] not in SIZES:
                raise ValueError(f"{path} frame {frame} hộp {n}: lớp lạ {raw['label']!r}")
            if math.hypot(box["x"], box["y"]) > MAX_RANGE:
                continue
            boxes.append(dict(box, frame=frame, label=raw["label"], score=raw.get("score"),
                              box_id=f"p{n}"))
    return boxes


def find_lots(data_dir, fixed_dir=None):
    lots = {}
    for lot_dir in sorted(Path(data_dir).glob("lo*"), key=lambda p: (len(p.name), p.name)):
        if re.fullmatch(r"lo\d+", lot_dir.name) and (lot_dir / "prelabel.json").is_file():
            fixed = Path(fixed_dir) / f"{lot_dir.name}_fixed.json" if fixed_dir else None
            lots[lot_dir.name] = (lot_dir, fixed if fixed and fixed.is_file() else lot_dir / "prelabel.json")
    if not lots:
        raise ValueError(f"{data_dir}: không thấy lo<n>/prelabel.json")
    return lots


def class_table(name, boxes):
    rows = []
    for cls in SIZES:
        group = [b for b in boxes if b["label"] == cls]
        if not group:
            continue
        med = {k: statistics.median(b[k] for b in group) for k in "lwh"}
        inside = sum(all(low <= b[k] <= high for k, (low, high) in zip("lwh", SIZES[cls])) for b in group)
        rows.append((name, cls, len(group), *(round(med[k], 2) for k in "lwh"),
                     round(inside / len(group), 2), round(statistics.median(base(b) for b in group), 2)))
    return rows


def run(lots):
    box_rules = [(n, f) for n, f in globals().items() if n.startswith("rule_") and callable(f)]
    lot_rules = [(n, f) for n, f in globals().items() if n.startswith("batch_rule_") and callable(f)]
    report, flags, table = [], [], []
    for name, (lot_dir, path) in lots.items():
        boxes = read_lot(path)
        ctx = LotContext(lot_dir, boxes)
        for box in boxes:
            for rule_name, rule in box_rules:
                flags.extend((name, box["frame"], box["box_id"], box["label"], code, rule_name)
                             for code in rule(box, ctx))
        entries = []
        for rule_name, rule in lot_rules:
            result = rule(boxes, ctx)
            if result.get("type") not in LOT_TYPES or not isinstance(result.get("evidence", {}), dict):
                raise ValueError(f"{rule_name} trả type ngoài {LOT_TYPES} hoặc evidence không phải dict")
            if result.get("flag"):
                entries.append({"lot": name, "flag": True, "type": result["type"],
                                "evidence": result.get("evidence", {}), "rule": rule_name})
        report.extend(entries or [{"lot": name, "flag": False, "type": "L-NONE", "evidence": {}}])
        table.extend(class_table(name, boxes))
    return report, flags, table


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("data", type=Path, help="thư mục chứa lo1 … lo6")
    parser.add_argument("--fixed", type=Path, help="thư mục có lo<n>_fixed.json để dùng thay prelabel.json")
    parser.add_argument("--out", type=Path, default=Path("batch_report.json"))
    parser.add_argument("--flags", type=Path, help="ghi cờ từng box ra CSV")
    args = parser.parse_args()
    try:
        report, flags, table = run(find_lots(args.data, args.fixed))
    except (OSError, ValueError, KeyError) as exc:
        parser.exit(2, f"{exc}\n")
    args.out.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    if args.flags:
        with args.flags.open("w", newline="", encoding="utf-8") as handle:
            writer = csv.writer(handle)
            writer.writerow(("lot", "frame", "box_id", "class", "code", "rule"))
            writer.writerows(flags)
    print("lot | class | n | l | w | h | trong_bang_4_3 | base | E2% | E3% | E6%")
    flag_counts = {}
    for lot_name, _, _, cls, code, _ in flags:
        flag_counts[(lot_name, cls, code)] = flag_counts.get((lot_name, cls, code), 0) + 1
    for row in table:
        lot_name, cls, n = row[0], row[1], row[2]
        rates = [f"{round(100 * flag_counts.get((lot_name, cls, code), 0) / n)}%" for code in ("E2", "E3", "E6")]
        print(" | ".join(map(str, (*row, *rates))))
    flagged = [f"{e['lot']}:{e['type']}" for e in report if e["flag"]]
    print(f"{len(flags)} cờ box, lô có cờ: {', '.join(flagged) or 'không'} -> {args.out}", file=sys.stderr)


if __name__ == "__main__":
    main()
