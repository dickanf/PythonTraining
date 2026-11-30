"""Prepare a weekly lesson with a configured local agent command."""

import argparse
from datetime import date
from html import escape
import json
from pathlib import Path
import subprocess

ROOT = Path(__file__).resolve().parent
MARKER = '<!-- automated lessons -->'


def prepare(root, first_class, today, agent):
    days_since_first_class = (today - first_class).days
    if days_since_first_class < 0:
        return False
    session = first_class.fromordinal(today.toordinal() - days_since_first_class % 7).isoformat()
    index = root / 'index.html'
    homepage = index.read_text(encoding='utf-8')
    target = f'training_material/class-{session}.html'
    if f'href="{target}"' in homepage:
        return False
    if homepage.count(MARKER) != 1:
        raise ValueError('The homepage must contain exactly one automated lessons marker.')

    context = {
        'class_date': session,
        'audience': 'Beginning Python students',
        'previous_topics': (
            'Number guessing game, reading records from JSON, sorting a leaderboard with '
            'operator.itemgetter, and appending, sorting, and saving new leaderboard results'
        ),
        'homepage': homepage,
    }
    plan = agent('planner', 'Propose one follow-up topic and learning objectives. Avoid repeating listed lessons.', context)
    draft = json.loads(agent(
        'writer',
        'Write a beginner worksheet with a worked Python example and practice exercise. '
        'Return a JSON object with nonempty string fields title, summary, and body. '
        'Use plain text, with blank lines between passages and indentation preserved in Python examples.',
        dict(context, plan=plan),
    ))
    if not isinstance(draft, dict):
        raise ValueError('The lesson draft must be a JSON object.')
    for field in ('title', 'summary', 'body'):
        if not isinstance(draft.get(field), str) or not draft[field].strip():
            raise ValueError(f'The lesson draft needs a nonempty {field}.')
    verdict = agent(
        'reviewer',
        'Check level, accuracy, example, and exercise. Return exactly APPROVED if ready, or explain corrections.',
        dict(context, plan=plan, draft=draft),
    )
    if verdict.strip() != 'APPROVED':
        raise ValueError(f'Lesson review rejected the draft: {verdict}')

    title, summary, body = (escape(draft[field].strip()) for field in ('title', 'summary', 'body'))
    lesson = (
        '<!doctype html>\n<html lang="en"><meta charset="utf-8">\n'
        '<meta name="viewport" content="width=device-width, initial-scale=1">\n'
        f'<title>{title} | Python Programming 123</title>\n'
        '<link rel="stylesheet" href="../styles.css">\n'
        '<main class="wrap worksheet"><a href="../#materials">Training materials</a>\n'
        f'<h1>{title}</h1><p>{summary}</p>\n'
        f'<div style="white-space: pre-wrap">{body}</div></main></html>\n'
    )
    card = f'<article class="card"><h3>{title}</h3><p>{summary}</p><a href="{target}">Open lesson</a></article>'
    (root / target).write_text(lesson, encoding='utf-8')
    staged = index.with_suffix('.html.tmp')
    staged.write_text(homepage.replace(MARKER, f'{MARKER}\n{card}'), encoding='utf-8')
    staged.replace(index)
    return True


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--first-class', required=True, type=date.fromisoformat)
    parser.add_argument('command', nargs=argparse.REMAINDER, help='Local agent executable and arguments after --')
    args = parser.parse_args()
    command = args.command[1:] if args.command[:1] == ['--'] else args.command
    if not command:
        parser.error('Supply a local agent command after --.')

    def agent(role, instruction, context):
        request = json.dumps(dict(role=role, instruction=instruction, context=context))
        result = subprocess.run(
            command, input=request, capture_output=True, encoding='utf-8',
            cwd=ROOT, check=True, timeout=600,
        )
        return result.stdout

    try:
        changed = prepare(ROOT, args.first_class, date.today(), agent)
    except (OSError, ValueError, subprocess.SubprocessError) as error:
        parser.exit(1, f'Lesson preparation failed: {error}\n')
    print('Lesson added to the local site.' if changed else 'No lesson due.')


if __name__ == '__main__':
    main()
