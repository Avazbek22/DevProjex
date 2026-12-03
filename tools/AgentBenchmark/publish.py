"""Published tables of Docs/Benchmarks, generated from the recorded sessions.

Usage:
  python publish.py export [--work DIR]   recorded sessions and verdicts of the published runs -> Docs/Benchmarks/data
  python publish.py render [--check]      data -> tables, task list and charts under Docs/Benchmarks

export needs the work folder with the sessions and the prepared clones; it makes no model call.
render needs only the repository. --check writes nothing and fails when a published file differs
from what the data gives.
"""
import argparse
import csv
import io
import json
import re
import sys
from pathlib import Path

import benchlib

DOCS = benchlib.REPOSITORY_ROOT / 'Docs' / 'Benchmarks'
DATA = DOCS / 'data'
SESSION_FIELDS = ('run', 'task', 'repo', 'kind', 'side', 'tool_calls', 'tool_errors', 'context_tokens',
                  'first_request_tokens', 'tool_output_chars', 'cost_usd', 'seconds', 'turn_limit',
                  'files_found', 'files_required', 'tests_found', 'tests_required', 'known_wrong', 'invented_paths')
CRITERIA = ('correctness', 'completeness', 'trust', 'actionability', 'preference')
JUDGE_FIELDS = ('run', 'task', 'first', 'second') + CRITERIA


def load_runs_file():
    return json.loads((DATA / 'runs.json').read_text(encoding='utf-8'))['runs']


def csv_text(fields, rows):
    buffer = io.StringIO()
    writer = csv.DictWriter(buffer, fieldnames=fields, lineterminator='\n')
    writer.writeheader()
    writer.writerows(rows)
    return buffer.getvalue()


def read_csv(name):
    with (DATA / name).open(encoding='utf-8', newline='') as source:
        return list(csv.DictReader(source))


# ---------------------------------------------------------------- export

def check_arm(results, side):
    """The arm record must be the build that runs.json gives for the side; a reused arm name would mislabel a column."""
    record = json.loads((results / 'arms' / f"{side['arm']}.json").read_text(encoding='utf-8'))
    if 'commit' in side and not (record.get('commit') or '').startswith(side['commit']):
        raise benchlib.BenchmarkError(f"{side['arm']} ran {record.get('commit')}, not {side['commit']}")
    if 'repomix' in side and record.get('repomix') != side['repomix']:
        raise benchlib.BenchmarkError(f"{side['arm']} ran Repomix {record.get('repomix')}, not {side['repomix']}")
    if 'builtin' in side and record.get('builtin') != side['builtin']:
        raise benchlib.BenchmarkError(f"{side['arm']} is not the built-in tools arm")


def session_row(run, side, task, summary, root):
    score = benchlib.score_session(summary, task, root)
    first = score['first_request_context_tokens']
    return dict(
        run=run['id'], task=task['id'], repo=task['repo'], kind=task['kind'], side=side['id'],
        tool_calls=score['calls'], tool_errors=score['tool_errors'], context_tokens=score['context'],
        first_request_tokens=first[0] if first else '', tool_output_chars=score['tool_output_chars'],
        cost_usd=f"{score['cost']:.4f}", seconds=f"{score['duration_ms'] / 1000:.3f}",
        turn_limit=int(summary.get('error') == 'error_max_turns'),
        files_found=score['files'], files_required=score['files_needed'],
        tests_found=score['tests'], tests_required=score['tests_needed'],
        known_wrong=score['known_wrong'], invented_paths=score['invented'])


def judge_rows(run, pair, results, task_ids):
    document = json.loads((results / 'judge' / f"{pair['file']}.json").read_text(encoding='utf-8'))
    arms = {side['id']: side['arm'] for side in run['sides']}
    if (document['ours'], document['theirs']) != (arms[pair['first']], arms[pair['second']]):
        raise benchlib.BenchmarkError(f"{pair['file']} compares other arms than runs.json says")
    verdicts = {'ours': pair['first'], 'theirs': pair['second'], 'tie': 'tie', 'disagree': 'order-dependent'}
    return [dict(run=run['id'], task=row['task'], first=pair['first'], second=pair['second'],
                 **{criterion: verdicts[row[criterion]] for criterion in CRITERIA})
            for row in document['results'] if row['task'] in task_ids]


def export(work):
    from keyscore import corpus_roots
    sessions, verdicts = [], []
    for run in load_runs_file():
        for name in run['taskFiles']:
            tasks_data = benchlib.load_tasks(benchlib.TOOL_DIR / 'tasks' / name)
            results = benchlib.results_dir(work, tasks_data['series'])
            task_ids = [task['id'] for task in tasks_data['tasks']]
            roots = corpus_roots(work, tasks_data, task_ids, False)
            for side in run['sides']:
                check_arm(results, side)
                for task in tasks_data['tasks']:
                    runs = benchlib.load_runs(results, task['id'], side['arm'])
                    if len(runs) != 1:
                        raise benchlib.BenchmarkError(f"{task['id']} {side['arm']}: {len(runs)} sessions, expected 1")
                    sessions.append(session_row(run, side, task, runs[0], roots[task['repo']]))
            for pair in run['judge']:
                verdicts += judge_rows(run, pair, results, task_ids)
    write(DATA / 'sessions.csv', csv_text(SESSION_FIELDS, sessions))
    write(DATA / 'judge.csv', csv_text(JUDGE_FIELDS, verdicts))
    print(f'{len(sessions)} sessions, {len(verdicts)} judged pairs')


# ---------------------------------------------------------------- data for the pages

PAGE_SIDES = ('devprojex', 'repomix', 'builtin')
TASK_TYPES = (
    ('Everything a change touches', ('change impact', 'dependency impact')),
    ('Where to add a feature', ('feature orientation', 'where to change')),
    ('Review of a change', ('uncommitted change review', 'commit review')),
    ('Cause of a bug', ('bug localization',)),
    ('Dependencies of one folder', ('one-folder contract',)),
)
TYPE_OF_KIND = {kind: name for name, kinds in TASK_TYPES for kind in kinds}
NUMBERS = ('tool_calls', 'tool_errors', 'context_tokens', 'tool_output_chars', 'turn_limit', 'files_found',
           'files_required', 'tests_found', 'tests_required', 'known_wrong', 'invented_paths')


class Data:
    def __init__(self):
        self.runs = {run['id']: run for run in load_runs_file()}
        self.labels = {side['id']: side['label'] for run in self.runs.values() for side in run['sides']}
        self.tasks, self.repos = [], {}
        for name in ('fourteen.json', 'rich-fluentvalidation.json'):
            tasks_data = benchlib.load_tasks(benchlib.TOOL_DIR / 'tasks' / name)
            self.repos.update(tasks_data['repos'])
            self.tasks += tasks_data['tasks']
        self.sessions = {}
        for row in read_csv('sessions.csv'):
            row.update({name: int(row[name]) for name in NUMBERS})
            row.update(cost_usd=float(row['cost_usd']), seconds=float(row['seconds']))
            self.sessions[row['run'], row['side'], row['task']] = row
        self.verdicts = read_csv('judge.csv')

    def sides(self, run):
        return [side['id'] for side in self.runs[run]['sides']]

    def total(self, run, side, field, tasks=None):
        return sum(self.sessions[run, side, task['id']][field] for task in tasks or self.tasks)

    def of_type(self, kinds):
        return [task for task in self.tasks if task['kind'] in kinds]

    def base_repo(self, task):
        """A task on a prepared stand belongs to the repository the stand was built from."""
        return self.repos[task['repo']].get('fixture', {}).get('base', task['repo'])

    def wins(self, run, other, field='context_tokens'):
        return sum(self.sessions[run, 'devprojex', task['id']][field] < self.sessions[run, other, task['id']][field]
                   for task in self.tasks)


def millions(value, digits=1):
    return f'{value / 1e6:.{digits}f}M'


def fewer(ours, theirs):
    return f'{(1 - ours / theirs) * 100:.1f}%'


def change(ours, theirs):
    return f'{(ours / theirs - 1) * 100:+.0f}%'.replace('-', '−')


def table(header, rows, numeric_from=1, numeric_to=None):
    numeric = range(numeric_from, len(header) if numeric_to is None else numeric_to)
    align = ['---:' if index in numeric else '---' for index in range(len(header))]
    lines = ['| ' + ' | '.join(header) + ' |', '|' + '|'.join(align) + '|']
    return '\n'.join(lines + ['| ' + ' | '.join(str(cell) for cell in row) + ' |' for row in rows])


def best_bold(values, texts, best):
    """Bold the best value of a row; nothing is bold when every side has the same value."""
    if len(set(values)) == 1:
        return texts
    target = best(values)
    return [f'**{text}**' if value == target else text for value, text in zip(values, texts)]


# ---------------------------------------------------------------- tables

def summary(data):
    runs = list(data.runs)
    tokens = {(run, side): data.total(run, side, 'context_tokens') for run in runs for side in data.sides(run)}
    shares = [fewer(tokens[run, 'devprojex'], tokens[run, 'repomix']) for run in runs]
    last = runs[-1]
    calls = {side: data.total(last, side, 'tool_calls') for side in ('devprojex', 'builtin')}
    files = {side: data.total(last, side, 'files_found') for side in ('devprojex', 'builtin')}
    wins = sum(data.wins(run, 'repomix') for run in runs)
    return (f"An AI coding agent used **{shares[0]} and {shares[1]} fewer context tokens** with DevProjex than with "
            f"Repomix in two blind runs of {len(data.tasks)} code-understanding tasks. One of the runs also measured "
            f"Claude Code's own `Read`, `Grep` and `Glob` tools. Compared with them, the agent with DevProjex used "
            f"{fewer(tokens[last, 'devprojex'], tokens[last, 'builtin'])} fewer context tokens, made "
            f"{(1 - calls['devprojex'] / calls['builtin']) * 100:.0f}% fewer tool calls, and found {files['devprojex']} of the "
            f"{data.total(last, 'devprojex', 'files_required')} required files against {files['builtin']}. Task by task, the agent "
            f"used fewer tokens with DevProjex than with Repomix in {wins} of {len(runs) * len(data.tasks)} sessions.")


def headline_table(data):
    rows = []
    for run in data.runs:
        tokens = {side: data.total(run, side, 'context_tokens') for side in data.sides(run) if side in PAGE_SIDES}
        cells = [f'**{millions(tokens[side])}**' if side == 'devprojex' else millions(tokens[side])
                 if side in tokens else 'not measured' for side in PAGE_SIDES]
        rows.append([f"Run {run[-1]}"] + cells + [fewer(tokens['devprojex'], tokens['repomix']) + ' fewer'])
    return table([f'Context tokens, {len(data.tasks)} tasks'] + [data.labels[side] for side in PAGE_SIDES] + ['DevProjex against Repomix'], rows)


def metrics_table(data, run, sides):
    def line(label, field, show=lambda value: f'{value:,}', best=min):
        values = [data.total(run, side, field) for side in sides]
        return [label] + best_bold(values, [show(value) for value in values], best)

    files = data.total(run, sides[0], 'files_required')
    tests = data.total(run, sides[0], 'tests_required')
    rows = [
        line('Context tokens', 'context_tokens'),
        line('Tool calls', 'tool_calls'),
        line(f'Required files found, of {files}', 'files_found', best=max),
        line(f'Required tests found, of {tests}', 'tests_found', best=max),
        line('Sessions that ran out of turns', 'turn_limit'),
        line(f'Cost of the {len(data.tasks)} sessions', 'cost_usd', show=lambda value: f'${value:.2f}'),
        line('Total session time', 'seconds', show=lambda value: f'{int(value):,} s'),
        line('Tool output, characters', 'tool_output_chars'),
        line('Tool errors', 'tool_errors'),
        line('Unrelated files in the answers', 'known_wrong'),
        line('Paths in the answers that do not exist', 'invented_paths'),
    ]
    return table([f'{len(data.tasks)} sessions per side, run {run[-1]}'] + [data.labels[side] for side in sides], rows)


def task_type_table(data, runs, other):
    rows = []
    for name, kinds in TASK_TYPES:
        tasks = data.of_type(kinds)
        ours = sum(data.total(run, 'devprojex', 'context_tokens', tasks) for run in runs)
        theirs = sum(data.total(run, other, 'context_tokens', tasks) for run in runs)
        needed = sum(data.total(run, 'devprojex', 'files_required', tasks) for run in runs)
        found = [sum(data.total(run, side, 'files_found', tasks) for run in runs) for side in ('devprojex', other)]
        rows.append([name, ', '.join(task['id'] for task in tasks), millions(ours, 2), millions(theirs, 2),
                     change(ours, theirs), f'{found[0]} of {needed}', f'{found[1]} of {needed}'])
    label = data.labels[other]
    return table(['Task type', 'Tasks', 'DevProjex, tokens', f'{label}, tokens', 'Difference',
                  'DevProjex, files found', f'{label}, files found'], rows, numeric_from=2)


def judge_table(data, criterion='preference', pairs=None):
    rows = []
    for run, run_data in data.runs.items():
        for pair in run_data['judge']:
            if pairs and pair['second'] not in pairs:
                continue
            verdicts = [row[criterion] for row in data.verdicts
                        if (row['run'], row['first'], row['second']) == (run, pair['first'], pair['second'])]
            rows.append([f"Against {data.labels[pair['second']]}, run {run[-1]}", verdicts.count(pair['first']),
                         verdicts.count(pair['second']), verdicts.count('tie'), verdicts.count('order-dependent')])
    return rows


def judge_preference_table(data):
    return table([f'Blind judge, {len(data.tasks)} pairs of answers', 'Prefers DevProjex', 'Prefers the other side', 'Tie',
                  'Changes with the order'], judge_table(data, pairs=PAGE_SIDES))


def judge_criteria_table(data):
    rows = []
    for criterion in CRITERIA:
        for row in judge_table(data, criterion, PAGE_SIDES):
            rows.append([criterion.capitalize()] + row)
    return table(['Criterion', 'Pair', 'DevProjex', 'Other side', 'Tie', 'Changes with the order'], rows, numeric_from=2)


def per_task_table(data, run):
    sides = [side for side in data.sides(run) if side in PAGE_SIDES]
    rows = []
    for task in data.tasks:
        cells = [data.sessions[run, side, task['id']] for side in sides]
        rows.append([f"{task['id']} {data.base_repo(task)}", TYPE_OF_KIND[task['kind']]]
                    + [f"{millions(cell['context_tokens'], 2)}, {cell['tool_calls']} calls" for cell in cells]
                    + [' / '.join(str(cell['files_found']) for cell in cells) + f" of {cells[0]['files_required']}"])
    return table(['Task', 'Type'] + [data.labels[side] for side in sides] + ['Required files found, in the same order'], rows, numeric_from=2)


def previous_release_table(data):
    rows, sides = [], ('devprojex', 'devprojex-5.2')
    for run in data.runs:
        ours, old = (data.total(run, side, 'context_tokens') for side in sides)
        files = [data.total(run, side, 'files_found') for side in sides]
        rows.append([run[-1], f'{ours:,}', f'{old:,}', fewer(ours, old) + ' fewer', files[0], files[1]])
    needed = data.total(next(iter(data.runs)), 'devprojex', 'files_required')
    return table(['Run', 'DevProjex, tokens', 'DevProjex 5.2, tokens', 'Difference', f'DevProjex, files found of {needed}',
                  f'DevProjex 5.2, files found of {needed}'], rows)


def repositories_table(data):
    rows = []
    for name, repo in data.repos.items():
        if 'fixture' in repo:
            continue
        tasks = [task['id'] for task in data.tasks if data.base_repo(task) == name]
        owner = repo['url'].removeprefix('https://github.com/').removesuffix('.git')
        rows.append([f"[{owner}]({repo['url'].removesuffix('.git')})", repo['language'], f"`{repo['tag']}`",
                     repo['files'], ', '.join(tasks)])
    return table(['Repository', 'Language', 'Version', 'Tracked files', 'Tasks'], rows, numeric_from=3, numeric_to=4)


def counted(number, noun):
    return f'{number} required {noun}' + ('' if number == 1 else 's')


def task_list(data):
    blocks = []
    for task in data.tasks:
        key = task['key']
        stand = data.repos[task['repo']].get('fixture', {}).get('kind')
        where = data.base_repo(task) + {'uncommitted-edits': ', with uncommitted edits', 'commit': ', with one new commit',
                                        None: ''}[stand]
        files = len(set(key['core']) | set(key['supporting']))
        blocks.append('\n'.join([
            f"### {task['id']}: {TYPE_OF_KIND[task['kind']]} ({where})", '',
            '> ' + task['text'].strip().replace('\n', '\n> '), '',
            f"Key: {counted(files, 'file')}, {counted(len(key['tests']), 'test')}."]))
    return '\n\n'.join(blocks)


def picture(name, description):
    return '\n'.join([
        '<picture>',
        f'  <source media="(prefers-color-scheme: dark)" srcset="charts/{name}-dark.svg">',
        f'  <img src="charts/{name}-light.svg" width="880" alt="{description}">',
        '</picture>'])


def blocks(data):
    return {
        'chart-three-sides': picture('three-sides', sides_chart(data, None)),
        'chart-per-task': picture('per-task', tasks_chart(data, None)),
        'summary': summary(data),
        'headline': headline_table(data),
        'run-2': metrics_table(data, 'run-2', list(PAGE_SIDES)),
        'run-1': metrics_table(data, 'run-1', ['devprojex', 'repomix']),
        'task-types-repomix': task_type_table(data, list(data.runs), 'repomix'),
        'task-types-builtin': task_type_table(data, ['run-2'], 'builtin'),
        'judge': judge_preference_table(data),
        'judge-criteria': judge_criteria_table(data),
        'per-task-run-1': per_task_table(data, 'run-1'),
        'per-task-run-2': per_task_table(data, 'run-2'),
        'previous-release': previous_release_table(data),
        'repositories': repositories_table(data),
        'tasks': task_list(data),
    }


# ---------------------------------------------------------------- charts

FONT = "-apple-system, BlinkMacSystemFont, 'Segoe UI', 'Noto Sans', Helvetica, Arial, sans-serif"
THEMES = {
    'light': dict(text='#1f2328', muted='#59636e', grid='#e4e7eb', axis='#c8ced6', accent='#2a78d6',
                  other='#8c959f', surface='#ffffff'),
    'dark': dict(text='#f0f6fc', muted='#9198a1', grid='#21262d', axis='#3d444d', accent='#4493f8',
                 other='#6e7681', surface='#0d1117'),
}


def number(value):
    return f'{value:.1f}'.rstrip('0').rstrip('.')


def svg(width, height, title, description, body):
    return '\n'.join([
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" width="{width}" height="{height}" '
        f'role="img" font-family="{FONT}" font-size="13">',
        f'<title>{title}</title>', f'<desc>{description}</desc>', *body, '</svg>', ''])


def text(x, y, content, fill, anchor='start', weight=None, size=None):
    extra = (f' font-weight="{weight}"' if weight else '') + (f' font-size="{size}"' if size else '')
    return f'<text x="{number(x)}" y="{number(y)}" fill="{fill}" text-anchor="{anchor}"{extra}>{content}</text>'


def bar(x, y, length, height, fill):
    """A bar that is square at the baseline and rounded at its data end."""
    radius = min(4, length / 2)
    return (f'<path d="M{number(x)} {number(y)}h{number(length - radius)}a{number(radius)} {number(radius)} 0 0 1 '
            f'{number(radius)} {number(radius)}v{number(height - 2 * radius)}a{number(radius)} {number(radius)} 0 0 1 '
            f'{number(-radius)} {number(radius)}h{number(radius - length)}z" fill="{fill}"/>')


def sides_chart(data, theme):
    """The chart of the three sides; with theme None, only its description."""
    colors, run = THEMES[theme or 'light'], 'run-2'
    files = data.total(run, 'devprojex', 'files_required')
    panels = (('Context tokens', 'lower is better', 'context_tokens', millions, None),
              (f'Required files found, of {files}', 'higher is better', 'files_found', str, files),
              ('Tool calls', 'lower is better', 'tool_calls', str, None))
    label_width, panel_width, bar_width, top, pitch, bar_height = 196, 228, 160, 60, 34, 18
    body, summary = [], []
    for row, side in enumerate(PAGE_SIDES):
        ours = side == 'devprojex'
        body.append(text(0, top + row * pitch + 13.5, data.labels[side].replace("'", '&#8217;'),
                         colors['text'] if ours else colors['muted'], weight=600 if ours else None))
    for index, (title, hint, field, show, scale) in enumerate(panels):
        x = label_width + index * panel_width
        values = [data.total(run, side, field) for side in PAGE_SIDES]
        body.append(text(x, 20, title, colors['text'], weight=600))
        body.append(text(x, 38, hint, colors['muted'], size=12))
        for row, (side, value) in enumerate(zip(PAGE_SIDES, values)):
            ours, y = side == 'devprojex', top + row * pitch
            length = value / (scale or max(values)) * bar_width
            body.append(bar(x, y, length, bar_height, colors['accent'] if ours else colors['other']))
            body.append(text(x + length + 8, y + 13.5, show(value), colors['text'] if ours else colors['muted'],
                             weight=600 if ours else None))
        body.append(f'<path d="M{x} {top - 8}V{top + 2 * pitch + bar_height + 8}" stroke="{colors["axis"]}"/>')
        summary.append(f'{title}: ' + ', '.join(f'{data.labels[side]} {show(value)}' for side, value in zip(PAGE_SIDES, values)))
    height = top + 2 * pitch + bar_height + 12
    description = f'Run {run[-1]}, {len(data.tasks)} tasks. ' + '. '.join(summary).replace("'", '’') + '.'
    if theme is None:
        return description
    return svg(880, height, f'DevProjex, Repomix and Claude Code’s own tools on {len(data.tasks)} tasks', description, body)


def tasks_chart(data, theme):
    """One dot per session for DevProjex and Repomix; with theme None, only the description."""
    colors = THEMES[theme or 'light']
    label_width, panel_width, gap, top, pitch, heading, spacing = 170, 330, 30, 72, 18, 22, 6
    largest = max(row['context_tokens'] for (run, side, _), row in data.sessions.items() if side in ('devprojex', 'repomix'))
    limit = (int(largest / 200_000) + 1) * 200_000
    plot = panel_width - 12
    layout, y = [], top
    for name, kinds in TASK_TYPES:
        layout.append((y + 14, name, None))
        y += heading
        for task in data.of_type(kinds):
            layout.append((y + pitch / 2, None, task))
            y += pitch
        y += spacing
    bottom = y - spacing + 4
    body = [f'<circle cx="{label_width + 5}" cy="14" r="5" fill="{colors["accent"]}"/>',
            text(label_width + 16, 18.5, 'DevProjex', colors['text']),
            f'<circle cx="{label_width + 105}" cy="14" r="4.5" fill="{colors["other"]}"/>',
            text(label_width + 116, 18.5, 'Repomix', colors['text'])]
    for center, name, task in layout:
        if name:
            body.append(text(0, center, name, colors['muted'], weight=600, size=12))
        else:
            body.append(f'<text x="0" y="{number(center + 4.5)}" fill="{colors["text"]}">{task["id"]}'
                        f'<tspan fill="{colors["muted"]}" dx="6">{data.base_repo(task)}</tspan></text>')
    summary = []
    for index, run in enumerate(data.runs):
        x = label_width + index * (panel_width + gap)
        wins = data.wins(run, 'repomix')
        summary.append(f'Run {run[-1]}: fewer context tokens with DevProjex than with Repomix in {wins} of {len(data.tasks)} tasks')
        body.append(f'<text x="{x}" y="50" fill="{colors["text"]}" font-weight="600">Run {run[-1]}'
                    f'<tspan fill="{colors["muted"]}" font-weight="400" dx="8" font-size="12">'
                    f'fewer tokens with DevProjex in {wins} of {len(data.tasks)} tasks</tspan></text>')
        for tick in range(0, limit + 1, 500_000):
            tick_x = x + tick / limit * plot
            body.append(f'<path d="M{number(tick_x)} {top - 4}V{bottom}" stroke="{colors["axis" if tick == 0 else "grid"]}"/>')
            body.append(text(tick_x, bottom + 16, '0' if tick == 0 else millions(tick), colors['muted'], anchor='middle', size=12))
        body.append(text(x + plot / 2, bottom + 36, 'context tokens of one session', colors['muted'], anchor='middle', size=12))
        for center, name, task in layout:
            if name:
                continue
            ours, theirs = (x + data.sessions[run, side, task['id']]['context_tokens'] / limit * plot
                            for side in ('devprojex', 'repomix'))
            body.append(f'<path d="M{number(ours)} {number(center)}H{number(theirs)}" stroke="{colors["axis"]}" stroke-width="2"/>')
            body.append(f'<circle cx="{number(theirs)}" cy="{number(center)}" r="4.5" fill="{colors["other"]}"/>')
            body.append(f'<circle cx="{number(ours)}" cy="{number(center)}" r="5" fill="{colors["accent"]}" '
                        f'stroke="{colors["surface"]}" stroke-width="2"/>')
    description = (f'Context tokens of each of the {len(data.tasks)} tasks with DevProjex and with Repomix. '
                   + '. '.join(summary) + '.')
    if theme is None:
        return description
    return svg(880, bottom + 46, 'Context tokens per task with DevProjex and with Repomix', description, body)


# ---------------------------------------------------------------- render

MARKER = re.compile(r'(<!-- generated:([\w-]+) -->\n).*?(<!-- /generated:\2 -->)', re.S)
PAGES = ('README.md', 'Tasks.md')


def fill_page(page, generated, used=None):
    """The page with the content of every generated block replaced; hand-written text stays as it is."""
    def fill(match):
        name = match.group(2)
        if name not in generated:
            raise benchlib.BenchmarkError(f'unknown generated block {name}')
        if used is not None:
            used.add(name)
        return match.group(1) + generated[name] + '\n' + match.group(3)

    return MARKER.sub(fill, page)


def outputs():
    """Every generated file as path -> text: the two pages with their tables replaced, and the charts."""
    data = Data()
    generated, used, result = blocks(data), set(), {}
    for name in PAGES:
        result[DOCS / name] = fill_page((DOCS / name).read_text(encoding='utf-8'), generated, used)
    unused = sorted(set(generated) - used)
    if unused:
        raise benchlib.BenchmarkError('no page holds the generated blocks: ' + ', '.join(unused))
    for theme in THEMES:
        result[DOCS / 'charts' / f'three-sides-{theme}.svg'] = sides_chart(data, theme)
        result[DOCS / 'charts' / f'per-task-{theme}.svg'] = tasks_chart(data, theme)
    return result


def stale_files():
    return [str(path.relative_to(benchlib.REPOSITORY_ROOT)) for path, content in outputs().items()
            if not path.is_file() or path.read_text(encoding='utf-8') != content]


def render(check):
    if check:
        stale = stale_files()
        for path in stale:
            print(f'differs from the data: {path}', file=sys.stderr)
        return 1 if stale else 0
    for path, content in outputs().items():
        write(path, content)
    return 0


def write(path, text):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding='utf-8', newline='\n')


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('command', choices=('export', 'render'))
    parser.add_argument('--work')
    parser.add_argument('--check', action='store_true')
    args = parser.parse_args()
    try:
        if args.command == 'export':
            export(benchlib.work_root(args.work))
            return 0
        return render(args.check)
    except benchlib.BenchmarkError as error:
        print(f'error: {error}', file=sys.stderr)
        return 1


if __name__ == '__main__':
    sys.exit(main())
