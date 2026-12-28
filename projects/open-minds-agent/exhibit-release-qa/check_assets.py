"""Compare explicitly mapped stage assets to an immutable approved Git revision."""
import argparse
import hashlib
import json
from pathlib import Path, PurePosixPath
import re
import subprocess


def relative(value):
    if not isinstance(value, str) or not value or '\\' in value:
        raise ValueError('Paths must be nonempty POSIX relative strings')
    p = PurePosixPath(value)
    if p.is_absolute() or '..' in p.parts or ':' in value or p.as_posix() != value or value == '.':
        raise ValueError(f'Unsafe or noncanonical path: {value!r}')
    return p


def compare(repo, revision, stage, pairs):
    if not re.fullmatch(r'[0-9a-f]{40}', revision):
        raise ValueError('Provide an immutable 40-character commit SHA')
    subprocess.run(['git', '-C', str(repo), 'cat-file', '-e', revision + '^{commit}'], check=True, capture_output=True)
    if not pairs or not isinstance(pairs, list):
        raise ValueError('At least one mapping is required')
    root = Path(stage).resolve(strict=True)
    rows, seen = [], set()
    for pair in pairs:
        source, target = relative(pair['approved']), relative(pair['staged'])
        if target in seen:
            raise ValueError(f'Duplicate stage path: {target}')
        seen.add(target)
        destination = (root / target).resolve()
        if not destination.is_relative_to(root):
            raise ValueError(f'Stage target escapes root: {target}')
        result = subprocess.run(['git', '-C', str(repo), 'cat-file', 'blob', f'{revision}:{source}'], capture_output=True)
        if result.returncode:
            status = 'missing-approved-blob'
        elif not destination.is_file():
            status = 'missing-staged-file'
        else:
            status = 'match' if hashlib.sha256(result.stdout).digest() == hashlib.sha256(destination.read_bytes()).digest() else 'mismatch'
        rows.append({'approved': str(source), 'staged': str(target), 'status': status})
    return {'matched': sum(row['status'] == 'match' for row in rows), 'total': len(rows), 'assets': rows}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('approved_repo', type=Path)
    parser.add_argument('approved_commit')
    parser.add_argument('stage_root', type=Path)
    parser.add_argument('mapping_json', type=Path)
    args = parser.parse_args()
    try:
        report = compare(args.approved_repo, args.approved_commit, args.stage_root, json.loads(args.mapping_json.read_text()))
    except (ValueError, OSError, KeyError, TypeError, subprocess.CalledProcessError) as exc:
        parser.exit(2, f'Invalid inputs: {exc}\n')
    print(json.dumps(report, indent=2))
    return int(report['matched'] != report['total'])


if __name__ == '__main__':
    raise SystemExit(main())
