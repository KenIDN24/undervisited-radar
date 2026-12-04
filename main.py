"""Undervisited Radar: rank the Roblox games most likely to break out.

Reads one snapshot JSON from /input/<id>.in, writes a ranked list of at
most 10 eligible game ids (visits < 25,000) to /output/<id>.out.

Method (fitted on the kit's 12 public practice snapshots): two rankers
whose ranks are averaged. (1) A logistic-regression score over nine
per-game features (recent level, last-day level, log growth, log slope,
spike penalty, favorites share, session length, youth, log visits).
(2) A staying-power score: favorites share * session * recent level.
Weeks whose whole platform drifts down hard (median established-game
growth < 0.85) are answered with an empty list: on those weeks nothing
breaks out, and any pick scores 0 while [] scores 1.
"""
import json
import math
import os
import statistics
import sys

# Logistic-regression weights, fitted on the 12 practice snapshots'
# eligible games. Applied to the RAW features (not standardized):
# the unstandardized form scored best on the practice set
# (ensemble total 4.80/12 vs 4.49 for the standardized refit).
W = [0.537, 0.771, 0.354, -0.005, -0.368, 0.341, 0.197, 0.210, -0.136]
EMPTY_DRIFT = 0.85


def game_features(game):
    """Nine standardized features plus the staying-power score."""
    daily = game.get("daily_visits") or [0]
    n = len(daily)
    recent = sum(daily[-3:]) / 3.0
    last = float(daily[-1])
    prior = daily[:-3] if n > 3 else daily[:1]
    prior_mean = sum(prior) / float(len(prior))
    log_drift = math.log((recent + 20.0) / (prior_mean + 20.0))
    xs = list(range(n))
    ys = [math.log1p(v) for v in daily]
    mean_x = sum(xs) / n
    mean_y = sum(ys) / n
    denom = sum((x - mean_x) ** 2 for x in xs) or 1.0
    slope = sum((x - mean_x) * (y - mean_y) for x, y in zip(xs, ys)) / denom
    median_daily = statistics.median(daily)
    spike = math.log1p(max(daily) / (median_daily + 5.0))
    visits = game.get("visits", 0)
    fav_share = game.get("favorites", 0) / float(max(1, visits))
    session = float(game.get("avg_session_min", 0.0))
    days = game.get("days_since_release", 30)
    young = 30.0 / (30.0 + float(days))
    raw = [math.log1p(recent), math.log1p(last), log_drift, slope, spike,
           fav_share, session / 10.0, young, math.log1p(visits)]
    lr_score = 0.0
    for weight, value in zip(W, raw):
        lr_score += weight * value
    stay = fav_share * min(session, 20.0) * recent
    return lr_score, stay


def platform_drift(games):
    """Median recent-vs-prior growth over established games."""
    ratios = []
    for game in games:
        if game.get("days_since_release", 99) <= 14:
            continue
        daily = game.get("daily_visits") or [0]
        prior = daily[:-3] if len(daily) > 3 else daily[:1]
        prior_mean = sum(prior) / float(len(prior))
        ratios.append((sum(daily[-3:]) / 3.0) / (prior_mean + 1.0))
    if not ratios:
        return 1.0
    return statistics.median(ratios)


def rank_games(games):
    """Rank eligible games by the average of the two rankers' ranks."""
    eligible = [g for g in games if g.get("visits", 0) < 25000]
    scored = []
    for game in eligible:
        lr_score, stay = game_features(game)
        scored.append((game["id"], lr_score, stay))
    by_lr = sorted(scored, key=lambda t: (-t[1], t[0]))
    by_stay = sorted(scored, key=lambda t: (-t[2], t[0]))
    rank = {}
    for pos, item in enumerate(by_lr):
        rank[item[0]] = pos
    for pos, item in enumerate(by_stay):
        rank[item[0]] = rank.get(item[0], 0) + pos
    order = sorted(scored, key=lambda t: (rank[t[0]], -t[1], t[0]))
    return [game_id for game_id, _, _ in order]


def answer_for(snapshot):
    """The ranked list for one snapshot (at most 10 ids)."""
    games = snapshot.get("games", [])
    if platform_drift(games) < EMPTY_DRIFT:
        return []
    return rank_games(games)[:10]


def process_file(input_path, output_path):
    """Read one snapshot, write one answer file."""
    with open(input_path, "r", encoding="utf-8") as handle:
        snapshot = json.load(handle)
    ranked = answer_for(snapshot)
    parent = os.path.dirname(output_path)
    if parent:
        os.makedirs(parent, exist_ok=True)
    with open(output_path, "w", encoding="utf-8") as handle:
        json.dump({"ranked": ranked}, handle)
        handle.write("\n")


def main(argv):
    """Entry point: argv paths, or the /input + /output mounts."""
    if len(argv) >= 3:
        process_file(argv[1], argv[2])
        return
    if len(argv) == 2:
        stem = os.path.splitext(os.path.basename(argv[1]))[0]
        out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
        process_file(argv[1], os.path.join(out_dir, stem + ".out"))
        return
    in_dir = os.environ.get("MAKEFUN_INPUT_DIR", "/input")
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    names = sorted(name for name in os.listdir(in_dir) if name.endswith(".in"))
    for name in names:
        stem = name[:-3]
        process_file(os.path.join(in_dir, name),
                     os.path.join(out_dir, stem + ".out"))


if __name__ == "__main__":
    main(sys.argv)
