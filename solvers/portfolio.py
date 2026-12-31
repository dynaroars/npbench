"""Collect CliqueFox diagnostics and evaluate a one-split algorithm selector."""
import argparse
from collections import defaultdict
import csv
import hashlib
from itertools import combinations
import json
from pathlib import Path
import random
from statistics import mean, median, pstdev
import subprocess

from benchmark import BUILD, ROOT, SUITES, prepare, run

MODES = ('cooperative', 'independent', 'adaptive', 'auto')
STUDY = {'brock400_2': .25, 'frb59-26-3': 1, 'frb100-40': 3}


def graph_path(name):
    path = BUILD / 'graphs' / (name + '.dimacs')
    return path if path.exists() else prepare('clique', name)[2]


def jobs(group):
    trials = []
    budgets = STUDY if group == 'study' else dict.fromkeys(SUITES['clique'][group].split(), .25)
    for graph, seconds in budgets.items():
        for seed in (1, 5, 9):
            for mode in ('independent', 'cooperative', 'adaptive', 'auto'):
                trials.append((graph, seconds, seed, 4, mode))
            if group == 'study':
                trials.append((graph, seconds * 4, seed, 1, 'independent'))
    random.Random(42).shuffle(trials)
    return trials


def paired():
    for split in SUITES['clique'].values():
        for name in split.split():
            graph = prepare('clique', name)
            for seed in (1, 5, 9):
                for solver in ('cliquefox', 'numvc'):
                    mode = 'auto' if solver == 'cliquefox' else None
                    value, _, vertices = run('clique', graph, solver, 1, seed, mode=mode)
                    print(json.dumps(dict(graph=name, mode=solver, seed=seed,
                                          answer=dict(vertices=vertices, value=value))), flush=True)


def collect(group):
    for graph, t, seed, n, mode in jobs(group):
        cmd = [BUILD / 'cliquefox', graph_path(graph), str(t), str(seed),
               '--threads', str(n), '--mode', mode, '--diagnostics']
        proc = subprocess.run(cmd, capture_output=True, text=True, check=True, timeout=t+10)
        logs = [json.loads(line) for line in proc.stderr.splitlines() if line.startswith('{')]
        print(json.dumps(dict(graph=graph, t=t, seed=seed, n=n, mode=mode,
                              logs=logs, answer=json.loads(proc.stdout))), flush=True)


class Edges:
    """Compact membership index for benchmark.verify on dense inputs."""
    def __init__(self, path):
        with path.open() as f:
            self.n = int(next(f).split()[2])
            self.bits = [0] * (self.n + 1)
            for line in f:
                _, u, v = line.split()
                u, v = int(u), int(v)
                self.bits[u] |= 1 << v
                self.bits[v] |= 1 << u

    def __contains__(self, edge):
        u, v = edge
        return self.bits[u] >> v & 1


def inspect_graph(name, trials):
    edges = Edges(graph_path(name))
    n, adj = edges.n, edges.bits
    for trial in trials:
        logs, answer = trial.get('logs', []), trial['answer']
        if ([w['worker'] for w in logs] != list(range(trial.get('n', 0))) or
                answer['value'] != len(answer['vertices']) or
                (logs and answer['value'] != max(len(w['vertices']) for w in logs))):
            raise ValueError(f'inconsistent result on {name}')
        for worker in logs:
            previous = 0
            for sample in worker.get('samples', []):
                vs = sample['current']
                if (not previous < sample['decile'] <= 9 or not vs or
                        len(set(vs)) != len(vs) or min(vs) < 1 or max(vs) > n or
                        sample['phase'] not in ('swap', 'repair')):
                    raise ValueError(f'invalid worker sample on {name}')
                previous = sample['decile']
                if sample['phase'] == 'swap' and any(pair not in edges for pair in combinations(vs, 2)):
                    raise ValueError(f'infeasible swap sample on {name}')
        for row in [answer, *logs]:
            vs = row['vertices']
            if (not vs or min(vs) < 1 or max(vs) > n or
                    any(not (adj[u] >> v & 1) for u, v in combinations(vs, 2))):
                raise ValueError(f'invalid clique on {name}')
    degrees = [a.bit_count() for a in adj[1:]]
    return dict(vertices=n, density=mean(degrees)/(n-1), degree_cv=pstdev(degrees)/mean(degrees))


def select_modes(features, scores, modes, dev, test):
    # A leaf minimizes total lost vertices. Prefer a constant on equal scores.
    if set(dev) & set(test):
        raise ValueError("development and evaluation overlap")

    def total(graphs, mode):
        return sum(scores[g][mode] for g in graphs)

    def best(graphs):
        return max(modes, key=lambda mode: total(graphs, mode))

    fixed = best(dev)
    training = total(dev, fixed)
    choice = dict.fromkeys(test, fixed)
    rule = fixed
    for feature in features[dev[0]]:
        ordered = sorted(dev, key=lambda g: features[g][feature])
        for i in range(4, len(dev)-3):
            a, b = ordered[:i], ordered[i:]
            lo, hi = features[a[-1]][feature], features[b[0]][feature]
            if lo == hi:
                continue
            left, right = best(a), best(b)
            score = total(a, left) + total(b, right)
            if score > training:
                training = score
                cut = (lo + hi)/2
                rule = f'{feature} <= {cut:.6g} ? {left} : {right}'
                choice = {g: left if features[g][feature] <= cut else right for g in test}
    return fixed, rule, choice


def compare(features, scores, modes):
    dev, test = [SUITES['clique'][part].split() for part in ('dev', 'eval')]
    fixed, rule, choice = select_modes(features, scores, modes, dev, test)
    print('Development winner', fixed, 'rule', rule)
    for g in test:
        print(g, scores[g], choice[g])
    print('Held-out totals', {m: sum(scores[g][m] for g in test) for m in modes},
          'selected', sum(scores[g][choice[g]] for g in test),
          'oracle', sum(max(scores[g].values()) for g in test))


def summarize(directory):
    by_graph = defaultdict(list)
    for group in ('dev', 'eval', 'study'):
        with (directory / (group+'.jsonl')).open() as stream:
            rows = [json.loads(line) for line in stream]
        if sorted((r['graph'], r['t'], r['seed'], r['n'], r['mode']) for r in rows) != sorted(jobs(group)):
            raise ValueError(f'incomplete or duplicate trials in {group}')
        for r in rows:
            r['group'] = group
            by_graph[r['graph']].append(r)
    with (directory / 'paired.jsonl').open() as stream:
        for r in map(json.loads, stream):
            r['group'] = 'paired'
            by_graph[r['graph']].append(r)
    features = {g: inspect_graph(g, rows) for g, rows in by_graph.items()}
    scores = {}
    for g, rows in by_graph.items():
        regular = [r for r in rows if r['group'] in ('dev', 'eval')]
        if regular:
            scores[g] = {m: median(r['answer']['value'] for r in regular if r['mode'] == m)
                         for m in MODES}
    compare(features, scores, MODES)
    solvers = ('cliquefox', 'numvc')
    current = {}
    for g in scores:
        rows = [r for r in by_graph[g] if r['group'] == 'paired']
        if sorted((r['mode'], r['seed']) for r in rows) != [(m, s) for m in solvers for s in (1, 5, 9)]:
            raise ValueError(f'incomplete paired trials on {g}')
        current[g] = {m: median(r['answer']['value'] for r in rows if r['mode'] == m)
                      for m in solvers}
    compare(features, current, solvers)
    archive = defaultdict(lambda: defaultdict(list))
    hashes = {}
    with (ROOT / 'reports/clique-trials.csv').open() as stream:
        for r in csv.DictReader(stream):
            g = r['graph']
            if g not in hashes:
                hashes[g] = hashlib.sha256(graph_path(g).read_bytes()).hexdigest()
            if hashes[g] != r['sha256']:
                raise ValueError(f'archive graph mismatch for {g}')
            archive[g][r['solver']].append(int(r['value']))
    compare(features, {g: {m: median(v) for m, v in d.items()} for g, d in archive.items()},
            ('clique', 'numvc'))
    for g in STUDY:
        rows = [r for r in by_graph[g] if r['group'] == 'study']
        target = max(r['answer']['value'] for r in rows)
        for r in rows:
            logs = r['logs']
            sets = [set(w['vertices']) for w in logs]
            overlap = [len(a & b)/len(a | b) for a, b in combinations(sets, 2)]
            events = [e for w in logs for e in w['events']]
            def first(value):
                return min((e['elapsed_s'] for e in events if e['value'] >= value), default=None)
            value = r['answer']['value']
            hit = first(value)
            print(g, r['mode'], r['n'], r['seed'], value, 'target', target, first(target),
                  'since_gain_s', round(r['t']-hit, 4) if hit is not None else None,
                  'imports', sum(e['kind']=='import' for e in events),
                  'jaccard', round(mean(overlap), 3) if overlap else None)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('action', choices=['dev', 'eval', 'study', 'paired', 'summarize'])
    parser.add_argument('directory', nargs='?', type=Path, default=Path.cwd())
    args = parser.parse_args()
    if args.action == 'summarize':
        summarize(args.directory)
    elif args.action == "paired":
        paired()
    else:
        collect(args.action)
