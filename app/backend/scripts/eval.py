"""Scores the assistant on the evaluation set in eval/.  Run from app/backend:

  uv run python scripts/eval.py --brain scripted                  all 150 items, free, takes a second
  uv run python scripts/eval.py --brain live --sample 40          a stratified sample of the routing set, 40 model calls
  uv run python scripts/eval.py --brain live --set qa --sample 10 more of the free quota, another day

Two sets:
  routing  100 messages, each with the tool that is correct (or "no tool"). The score is the share of correct choices (target 90 percent).
           Where the message names a value that matters (people, day, document, student number), the argument is checked too.
  qa       50 handbook questions, each with the section that must be cited (44), or no section at all (6 questions with no rule).
           The score is the share with a correct citation, and with no invented citation (target 80 percent).
           "retrieval" scores the search alone. "end to end" lets the brain choose the tool first.

A live run keeps every answer of the model in eval/cache, so a re-run costs nothing. It stops at --max-calls (default 45), because the free tier
allows 50 requests a day. The dates in the messages follow the demo clock, which is frozen at Tuesday 15 December 2026.
Nothing in the assistant was tuned to this set.
"""
import argparse
import asyncio
import json
import random
import re
import sys
import time
from collections import defaultdict
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from thales import brains, handbook, tools  # noqa: E402
from thales.config import settings  # noqa: E402

settings.demo_frozen = True
settings.model_daily_cap = 10_000  # this script counts its own calls
EVAL = ROOT / 'eval'
TARGET = {'routing': 0.90, 'qa': 0.80}
USERS = {'student': {'role': 'student', 'name': 'Wai Yan Lynn'}, 'staff': {'role': 'staff', 'name': 'Siriporn K.'}}


def load(name: str) -> list[dict]:
    return [json.loads(line) for line in (EVAL / f'{name}.jsonl').read_text().splitlines() if line.strip()]


def sample(items: list[dict], n: int, key, seed: int = 1) -> list[dict]:
    """A stratified sample: the same share of every group, so a small run still covers every tool."""
    if n >= len(items):
        return items
    groups = defaultdict(list)
    for it in items:
        groups[key(it)].append(it)
    rng = random.Random(seed)
    chosen = []
    for g in sorted(groups):
        rng.shuffle(groups[g])
    # one from each group first, then fill by round robin, so no tool is left out
    order = sorted(groups)
    while len(chosen) < n and any(groups[g] for g in order):
        for g in order:
            if groups[g] and len(chosen) < n:
                chosen.append(groups[g].pop())
    return chosen


class Cache:
    def __init__(self, brain: str):
        slug = re.sub(r'[^a-z0-9]+', '-', settings.openrouter_model.lower()).strip('-')
        self.path = EVAL / 'cache' / f'{brain}-{slug}.jsonl'
        self.rows = {}
        if brain == 'live' and self.path.exists():
            self.rows = {r['key']: r for r in map(json.loads, self.path.read_text().splitlines()) if r.get('key')}

    def get(self, key):
        return self.rows.get(key)

    def put(self, key, decision):
        self.rows[key] = {'key': key, **decision}
        self.path.parent.mkdir(exist_ok=True)
        with self.path.open('a') as f:
            f.write(json.dumps(self.rows[key]) + '\n')


class Runner:
    def __init__(self, brain: str, max_calls: int):
        self.brain = brains.LiveBrain() if brain == 'live' else brains.ScriptedBrain()
        self.name, self.left, self.cache, self.stopped = brain, max_calls, Cache(brain), None
        self.last_call = 0.0

    async def decide(self, key: str, role: str, text: str) -> dict | None:
        """The choice of the brain for one message: {'tool': name or 'none', 'args': {...}}. None if the run had to stop."""
        if (hit := self.cache.get(key)):
            return hit
        if self.name == 'live':
            if self.left <= 0 or self.stopped:
                return None
            wait = 3.3 - (time.monotonic() - self.last_call)  # 20 requests a minute are allowed
            if wait > 0:
                await asyncio.sleep(wait)
            self.last_call = time.monotonic()
            self.left -= 1
        ctx = brains.Context(user=USERS[role], history=[{'sender': 'user', 'body': text, 'data': None}], tools=tools.tools_for(role))
        try:
            d = await self.brain.decide(ctx)
        except brains.BrainUnavailable as e:
            self.stopped = str(e)
            return None
        out = {'tool': d.name, 'args': d.args} if isinstance(d, brains.ToolCall) else {'tool': 'none', 'args': {}}
        if self.name == 'live':
            self.cache.put(key, out)
        return out


def args_ok(expected: dict, got: dict) -> bool:
    return all(str(got.get(k, '')).strip().lower() == str(v).strip().lower() for k, v in expected.items())


async def score_routing(run: Runner, items: list[dict]) -> dict:
    rows = []
    for it in items:
        d = await run.decide('routing:' + it['id'], it['role'], it['text'])
        if d is None:
            continue
        ok = d['tool'] in it['expect']
        rows.append({**it, 'got': d['tool'], 'got_args': d['args'], 'ok': ok, 'args_ok': (args_ok(it['args'], d['args']) if ok and it.get('args') else None)})
    return {'rows': rows}


async def score_qa(run: Runner, items: list[dict], end_to_end: bool) -> dict:
    rows = []
    for it in items:
        found = handbook.search(it['question'])
        retrieved = found['number'] if found else None
        row = {**it, 'retrieved': retrieved, 'retrieval_ok': retrieved == it['section']}
        if end_to_end:
            d = await run.decide('qa:' + it['id'], 'student', it['question'])
            if d is None:
                continue
            if d['tool'] == 'search_handbook':
                hit = handbook.search(str(d['args'].get('query') or it['question']))
                cited = hit['number'] if hit else None
            else:
                cited = None  # no tool, so no citation
            row.update(tool=d['tool'], cited=cited, e2e_ok=(cited == it['section']))
        rows.append(row)
    return {'rows': rows}


def pct(n: int, d: int) -> str:
    return f'{100 * n / d:.0f} percent ({n} of {d})' if d else 'no data'


def report(name: str, routing: dict | None, qa: dict | None, run: Runner, sampled: dict) -> str:
    L = [f'# Evaluation, {name} brain', '',
         f'Date: {date.today().isoformat()}. Model: {settings.openrouter_model if name == "live" else "none, fixed rules"}. Demo clock: Tuesday 15 December 2026.', '']
    if sampled:
        L += ['Sample: ' + ', '.join(f'{k} {v} of {t}' for k, (v, t) in sampled.items()) + '. The sample has the same share of every tool.', '']
    if run.stopped:
        L += [f'The run stopped early: {run.stopped}', '']
    if routing and routing['rows']:
        r = routing['rows']
        ok = sum(x['ok'] for x in r)
        L += ['## Routing', '', f'Correct choice of tool: **{pct(ok, len(r))}**. Target {int(TARGET["routing"] * 100)} percent: ' + ('reached.' if ok / len(r) >= TARGET['routing'] else 'not reached.')]
        a = [x for x in r if x['args_ok'] is not None]
        if a:
            L += [f'Correct arguments, where the tool was right and the message names a value: {pct(sum(x["args_ok"] for x in a), len(a))}.']
        L += ['', '| Correct tool | Messages | Correct |', '|---|---|---|']
        by = defaultdict(lambda: [0, 0])
        for x in r:
            by[x['expect'][0]][0] += 1
            by[x['expect'][0]][1] += x['ok']
        L += [f'| {k} | {v[0]} | {v[1]} |' for k, v in sorted(by.items())]
        miss = [x for x in r if not x['ok'] or x['args_ok'] is False]
        if miss:
            L += ['', 'Misses:', '', '| Id | Message | Expected | Got |', '|---|---|---|---|']
            L += [f'| {x["id"]} | {x["text"]} | {" or ".join(x["expect"])}{" " + json.dumps(x["args"]) if x["args_ok"] is False else ""} | {x["got"]} {json.dumps(x["got_args"]) if x["args_ok"] is False else ""} |' for x in miss]
        L += ['']
    if qa and qa['rows']:
        r = qa['rows']
        ret = sum(x['retrieval_ok'] for x in r)
        L += ['## Handbook questions', '', f'Retrieval alone (the search finds the right section, or none when there is no rule): **{pct(ret, len(r))}**.']
        if 'e2e_ok' in r[0]:
            e = sum(x['e2e_ok'] for x in r)
            L += [f'End to end (the brain picks the search, and the cited section is right): **{pct(e, len(r))}**. Target {int(TARGET["qa"] * 100)} percent: ' + ('reached.' if e / len(r) >= TARGET['qa'] else 'not reached.')]
        noanswer = [x for x in r if x['section'] is None]
        if noanswer:
            L += [f'Questions with no rule where nothing was invented: {pct(sum(x["retrieved"] is None for x in noanswer), len(noanswer))}.']
        miss = [x for x in r if not x['retrieval_ok'] or x.get('e2e_ok') is False]
        if miss:
            L += ['', 'Misses:', '', '| Id | Question | Expected section | Search found |' + (' Brain chose | Cited |' if 'e2e_ok' in r[0] else ''), '|---|---|---|---|' + ('---|---|' if 'e2e_ok' in r[0] else '')]
            L += [f'| {x["id"]} | {x["question"]} | {x["section"] or "none"} | {x["retrieved"] or "none"} |' + (f' {x["tool"]} | {x["cited"] or "none"} |' if 'e2e_ok' in x else '') for x in miss]
        L += ['']
    L += ['## How to read this', '',
          'The messages were written before the scores were known, and the assistant was not changed to fit them. The checker is automatic: it compares the choice of the brain with the label. '
          'The labels were written by the developer with Claude Code and have not been confirmed by a second person yet. A second rater has not scored the set.']
    return '\n'.join(L) + '\n'


async def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--brain', choices=['scripted', 'live'], default='scripted')
    ap.add_argument('--set', choices=['routing', 'qa', 'both'], default='both')
    ap.add_argument('--sample', type=int, default=0, help='score only this many items of each chosen set (stratified)')
    ap.add_argument('--max-calls', type=int, default=45, help='live model calls that this run may spend')
    ap.add_argument('--seed', type=int, default=1)
    args = ap.parse_args()
    if args.brain == 'live' and not settings.openrouter_api_key:
        sys.exit('Set THALES_OPENROUTER_API_KEY in app/backend/.env first.')
    run = Runner(args.brain, args.max_calls)
    sampled, routing, qa = {}, None, None
    if args.set in ('routing', 'both'):
        items = load('routing')
        use = sample(items, args.sample, lambda i: i['expect'][0], args.seed) if args.sample else items
        if args.sample:
            sampled['routing'] = (len(use), len(items))
        routing = await score_routing(run, use)
    if args.set in ('qa', 'both'):
        items = load('qa')
        use = sample(items, args.sample, lambda i: i['section'] or 'none', args.seed) if args.sample else items
        if args.sample:
            sampled['qa'] = (len(use), len(items))
        qa = await score_qa(run, use, end_to_end=True)
    text = report(args.brain, routing, qa, run, sampled)
    out = EVAL / 'results' / f'{date.today().isoformat()}-{args.brain}-{f"sample{args.sample}" if args.sample else "full"}.md'
    out.write_text(text)
    (out.with_suffix('.json')).write_text(json.dumps({'routing': routing, 'qa': qa}, indent=1, ensure_ascii=False))
    print(text)
    print(f'Written to {out.relative_to(ROOT)}')
    if args.brain == 'live':
        print(f'Live calls left in this run: {run.left}. Cached answers: {len(run.cache.rows)}.')


if __name__ == '__main__':
    asyncio.run(main())
