#!/usr/bin/env python3
"""Find the step a YouTube long failed at, against the same channel's earlier longs. Local, no network, no packages.

  python3 -I flopcheck.py longs.csv --channel "My channel"             # newest long
  python3 -I flopcheck.py longs.csv --channel "My channel" --id Ep9    # one long, judged only on longs before it
  python3 -I flopcheck.py longs.csv --channel "My channel" --backtest  # every long + what moved with reach

CSV columns: channel,id,published,title,impressions,ctr,avg_pct_viewed,at_30s,views,subs (blank = not read).
Read every long at the same age (48 hours). It explains; it does not predict views.
"""
import argparse, csv, math, statistics as st

NUM = ('impressions', 'ctr', 'avg_pct_viewed', 'at_30s', 'views', 'subs')
MIN_PEERS = 3


def load(path, channel):
    with open(path, encoding='utf-8-sig') as f:
        table = list(csv.DictReader(f))
    rows = []
    for r in table:
        if channel and r['channel'] != channel:
            continue
        for k in NUM:
            v = (r.get(k) or '').replace(',', '').replace('%', '').strip()
            r[k] = float(v) if v else None
        rows.append(r)
    if len({r['channel'] for r in rows}) > 1:
        raise SystemExit('several channels in the file: pick one with --channel')
    return sorted(rows, key=lambda r: r['published'])


def wilson(pct, n):
    """95% range for a percentage seen on n people."""
    p, z = pct / 100, 1.96
    d = 1 + z * z / n
    m, h = (p + z * z / (2 * n)) / d, z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return 100 * (m - h), 100 * (m + h)


def med(rows, k):
    v = [r[k] for r in rows if r[k] is not None]
    return st.median(v) if len(v) >= MIN_PEERS else None


def low(pct, n, base):
    """'low', 'ok' or 'unclear' (under the usual, but inside the noise)."""
    if pct is None or base is None or not n:
        return 'not read'
    if pct >= base * .9:
        return 'ok'
    return 'low' if wilson(pct, n)[1] < base else 'unclear'


def check(v, peers):
    reach, ctr, p30, avp = (med(peers, k) for k in ('impressions', 'ctr', 'at_30s', 'avg_pct_viewed'))
    if reach is None or v['impressions'] is None:
        return 'NOT ENOUGH DATA', f'needs {MIN_PEERS} earlier longs with impressions', []
    r = v['impressions'] / reach
    c = low(v['ctr'], v['impressions'], ctr)
    o = low(v['at_30s'], v['views'], p30)
    # average % viewed is not a share of people; a 25% relative fall on 100+ views counts
    a = 'not read' if v['avg_pct_viewed'] is None or avp is None else 'ok' if v['avg_pct_viewed'] >= avp * .75 else 'low' if (v['views'] or 0) >= 100 else 'unclear'
    f = lambda x, s='%': '?' if x is None else f'{x:,.1f}{s}'
    ev = [f"reach    {v['impressions']:,.0f} impressions, {r:.1f}x the usual {reach:,.0f}",
          f"click    {f(v['ctr'])} (usual {f(ctr)}): {c}",
          f"opening  {f(v['at_30s'])} at 0:30 (usual {f(p30)}): {o}",
          f"middle   {f(v['avg_pct_viewed'])} viewed (usual {f(avp)}): {a}"]
    if c == 'low':
        return 'CLICK', 'people saw it and did not click: change the title or thumbnail', ev
    if r < .7:
        why = 'the click rate held' if c == 'ok' else 'the click rate is too noisy to blame'
        return 'REACH', f'YouTube found few people to show it to and {why}: change the topic or who it is for', ev
    if o == 'low':
        wide = ' (reach was 2x or more the usual, and a wider crowd leaves sooner: keep the topic)' if r >= 2 else ''
        return 'OPENING', 'they clicked and left before 0:30: change the opening' + wide, ev
    if a == 'low':
        return 'MIDDLE', 'they stayed past the opening and left later: look at the biggest drop on the curve', ev
    if 'unclear' in (c, o, a):
        return 'UNCLEAR', 'something is under the usual but within the noise: change nothing because of it', ev
    return 'NO FAILURE', 'no step that was read is clearly below your usual', ev


def rank(x):
    s = sorted(x)
    return [s.index(i) + (s.count(i) - 1) / 2 for i in x]


def spearman(rows, a, b):
    p = [(r[a], r[b]) for r in rows if r[a] is not None and r[b] is not None]
    if len(p) < 5:
        return None, len(p)
    x, y = rank([i[0] for i in p]), rank([i[1] for i in p])
    return (st.correlation(x, y) if len(set(x)) > 1 and len(set(y)) > 1 else None), len(p)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('csv'); ap.add_argument('--channel'); ap.add_argument('--id'); ap.add_argument('--backtest', action='store_true')
    a = ap.parse_args()
    rows = load(a.csv, a.channel)
    if not rows:
        raise SystemExit('no longs found')
    if a.backtest:
        for i, v in enumerate(rows):
            s, why, _ = check(v, rows[:i])
            print(f"{v['id']:6}{(v['views'] or 0):>7,.0f} views  {s:16}{why}")
        print('\nMoves with impressions (-1 to 1; under about 0.6 means little with this few longs):')
        for k, n in (('ctr', 'click rate'), ('at_30s', 'still watching at 0:30'), ('avg_pct_viewed', 'average % viewed')):
            c, m = spearman(rows, k, 'impressions')
            print(f"  {n:24}{'too few' if c is None else format(c, '+.2f')}  ({m} longs)")
        return
    i = next((i for i, r in enumerate(rows) if r['id'] == a.id), None) if a.id else len(rows) - 1
    if i is None:
        raise SystemExit(f'no long with id {a.id}')
    v = rows[i]
    s, why, ev = check(v, rows[:i])
    best = max((r for r in rows if r['impressions'] is not None), key=lambda r: r['impressions'], default=None)
    print(f"{v['id']}: {v['title']}\nFIRST FAILURE: {s}\n{why}\n")
    print('\n'.join('  ' + e for e in ev))
    if best and best is not v and v['impressions'] is not None:
        print(f"  best     {best['id']} had {best['impressions']:,.0f} impressions at the same age; this one had {100 * v['impressions'] / best['impressions']:.0f}% of that")


if __name__ == '__main__':
    main()
