"""Repeat the portfolio comparison on the full local clique collection."""
import argparse
from collections import defaultdict
from concurrent.futures import ProcessPoolExecutor
import csv
import hashlib
from itertools import combinations
import json
import os
import random
import re
from statistics import median, mean
import subprocess

from benchmark import BUILD, ROOT, SUITES, run
from portfolio import Edges, graph_path, inspect_graph, select_modes

OUT = BUILD / 'followup'
SOLVERS = ('cliquefox', 'numvc')
SEEDS = range(101, 106)
REPEAT = range(301, 312)
WORK = dict.fromkeys(('brock400_2 brock800_1 C1000.9 C2000.9 gen400_p0.9_65 '
                      'san1000 MANN_a45 p_hat1500-2 keller5 frb50-23-1').split(), .5)
WORK.update({'frb59-26-3': 1, 'frb100-40': 3})
GROUPS = range(201, 237, 4)
MODES = ('independent', 'cooperative', 'adaptive')


def graphs():
    root = ROOT / 'instances/clique'
    return sorted({p.name.split('.clq')[0]
                   for directory in ('DIMACS_cliques', 'Additional_cliques', 'benchmarks')
                   for p in (root / directory).glob('*.clq*')})


def paired(name, cpus, seeds):
    path = graph_path(name)
    edges = Edges(path)
    digest = hashlib.sha256(path.read_bytes()).hexdigest()
    rows = []
    for seed in seeds:
        order = list(SOLVERS)
        random.Random(name + str(seed)).shuffle(order)
        for solver in order:
            mode = 'auto' if solver == 'cliquefox' else None
            value, elapsed, vertices = run('clique', (edges.n, edges, path), solver, 1, seed, mode=mode)
            rows.append(dict(graph=name, seed=seed, solver=solver, cpus=cpus, sha256=digest,
                             elapsed=elapsed, answer=dict(value=value, vertices=vertices)))
    return rows


def collect(job):
    group, name, cpus = job
    os.sched_setaffinity(0, cpus)
    path = OUT / group / (name + '.jsonl')
    if path.exists():
        return
    rows = (workers(name, cpus) if group == 'workers' else
            paired(name, cpus, REPEAT if group == 'repeat' else SEEDS))
    tmp = path.with_suffix('.tmp')
    tmp.write_text(''.join(json.dumps(r)+'\n' for r in rows))
    tmp.replace(path)
    print(name, flush=True)


def lane(jobs):
    for job in jobs:
        collect(job)


def launch(group, pools):
    if group == 'repeat':
        with (OUT / 'selection.csv').open() as f:
            names = [r['graph'] for r in csv.DictReader(f)
                     if r['holdout'] and r['cliquefox'] != r['numvc']]
    else:
        names = graphs() if group == 'paired' else list(WORK)
    random.Random(42).shuffle(names)
    (OUT / group).mkdir(parents=True, exist_ok=True)
    with ProcessPoolExecutor(len(pools)) as pool:
        list(pool.map(lane, [[(group, name, cpus) for name in names[i::len(pools)]]
                             for i, cpus in enumerate(pools)]))
    if group == 'repeat':
        repeated = []
        for g in names:
            digest = hashlib.sha256(graph_path(g).read_bytes()).hexdigest()
            rows = read_trials('repeat', g, digest)
            features = inspect_graph(g, rows)
            repeated.append(dict(graph=g, **medians(rows),
                                 archived='cliquefox' if features['vertices'] <= 425 else 'numvc'))
        write_csv(OUT / 'repeat.csv', sorted(repeated, key=lambda r: r['graph']))


def medians(rows):
    return {m: median(r['answer']['value'] for r in rows if r['solver'] == m) for m in SOLVERS}


def workers(name, cpus):
    path = graph_path(name)
    digest = hashlib.sha256(path.read_bytes()).hexdigest()
    binary = BUILD / 'cliquefox'
    rows = []
    for seed in GROUPS:
        order = list(MODES)
        random.Random(name + str(seed)).shuffle(order)
        for mode in order:
            cmd = [binary, path, str(WORK[name]), str(seed), '--threads', '4',
                   '--mode', mode, '--diagnostics']
            proc = subprocess.run(cmd, capture_output=True, text=True, check=True, timeout=10)
            logs = [json.loads(line) for line in proc.stderr.splitlines() if line.startswith('{')]
            rows.append(dict(graph=name, seed=seed, mode=mode, cpus=cpus, sha256=digest,
                             n=4, logs=logs, answer=json.loads(proc.stdout)))
    return rows


def read_trials(group, name, digest):
    with (OUT / group / (name + '.jsonl')).open() as f:
        rows = list(map(json.loads, f))
    if group == 'workers':
        key, methods, seeds = 'mode', MODES, GROUPS
    else:
        key, methods, seeds = 'solver', SOLVERS, REPEAT if group == 'repeat' else SEEDS
    if (any(r['graph'] != name or r['sha256'] != digest for r in rows) or
            sorted((r[key], r['seed']) for r in rows) != sorted((m, s) for m in methods for s in seeds)):
        raise ValueError(f'wrong graph or incomplete trials for {group} {name}')
    return rows


def overlap(groups):
    sets = list(map(set, groups))
    return mean(len(a & b)/len(a | b) for a, b in combinations(sets, 2))


def diagnostics(row):
    name, logs = row['graph'], row['logs']
    budget = WORK[name]
    samples = defaultdict(list)
    for w in logs:
        for s in w['samples']:
            if abs(s['elapsed_s']/budget - s['decile']/10) <= .02:
                samples[s['decile']].append(s['current'])
    aligned = [overlap(v) for v in samples.values() if len(v) == 4]
    if not aligned:
        raise ValueError(f'no aligned samples on {name}')
    events = [e for w in logs for e in w['events']]
    value = row['answer']['value']
    return dict(graph=name, seed=row['seed'], mode=row['mode'], seconds=budget, value=value,
                first_best_s=min(e['elapsed_s'] for e in events if e['value'] == value),
                imports=sum(e['kind']=='import' for e in events), samples=len(aligned),
                current=round(mean(aligned), 6),
                final=round(overlap(w['vertices'] for w in logs), 6))


def inspect(name):
    digest = hashlib.sha256(graph_path(name).read_bytes()).hexdigest()
    paired_rows = read_trials('paired', name, digest)
    worker_rows = read_trials('workers', name, digest) if name in WORK else []
    features = inspect_graph(name, paired_rows + worker_rows)
    scores = medians(paired_rows)
    return digest, features, scores, list(map(diagnostics, worker_rows))


def write_csv(path, rows):
    with path.open('w', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator='\n')
        writer.writeheader()
        writer.writerows(rows)


def summarize():
    names = graphs()
    with ProcessPoolExecutor(4) as pool:
        results = dict(zip(names, pool.map(inspect, names)))
    if len({r[0] for r in results.values()}) != len(names):
        raise ValueError('duplicate normalized graph')
    features = {g: results[g][1] for g in names}
    scores = {g: results[g][2] for g in names}
    dev = sorted(' '.join(SUITES['clique'].values()).split())
    test = sorted(set(names)-set(dev))
    fixed, rule, choice = select_modes(features, scores, SOLVERS, dev, test)
    print('Original 28 graphs', fixed, rule)
    families = defaultdict(list)
    for g in names:
        families[re.split('[0-9]', g, maxsplit=1)[0].rstrip('_-')].append(g)
    rows = []
    for family, held in families.items():
        training = sorted(set(names)-set(held))
        constant, split, predictions = select_modes(features, scores, SOLVERS, training, held)
        print(family, len(held), constant, split)
        for g in held:
            rows.append(dict(graph=g, family=family, sha256=results[g][0], **features[g], **scores[g],
                             archived='cliquefox' if features[g]['vertices'] <= 425 else 'numvc',
                             holdout=choice.get(g, ''), family_fixed=constant, family_tree=predictions[g]))
    write_csv(OUT / 'selection.csv', rows)
    write_csv(OUT / 'workers.csv', [r for g in WORK for r in results[g][3]])
    for subset in ([r for r in rows if r['holdout']], rows):
        print(len(subset), 'graphs', {s: sum(r[s] for r in subset) for s in SOLVERS},
              'best possible', sum(max(r[s] for s in SOLVERS) for r in subset))
        for key in ['archived', 'holdout', 'family_fixed', 'family_tree']:
            if all(r[key] for r in subset):
                print(key, sum(r[r[key]] for r in subset))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('group', choices=('paired', 'workers', 'repeat', 'summarize'))
    parser.add_argument('--cpus', help='comma-separated CPU IDs, grouped by four for workers')
    args = parser.parse_args()
    if args.group == 'summarize':
        summarize()
    else:
        width = 4 if args.group == 'workers' else 1
        cpus = (list(map(int, args.cpus.split(','))) if args.cpus
                else sorted(os.sched_getaffinity(0))[:width])
        if len(cpus) < width or len(cpus) % width or len(set(cpus)) != len(cpus) or not set(cpus) <= os.sched_getaffinity(0):
            parser.error(f'expected distinct allowed CPUs in groups of {width}')
        launch(args.group, [cpus[i:i+width] for i in range(0, len(cpus), width)])
