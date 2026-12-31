"""Summarize application logs without exporting raw messages."""
import argparse
import gzip
import zlib
import json
import re
import sys
from collections import Counter
from decimal import Decimal, InvalidOperation
from pathlib import Path

LEVEL = re.compile(r'\b(DEBUG|INFO|NOTICE|WARN(?:ING)?|ERROR|CRITICAL|FATAL)\b', re.I)


def summarize(lines):
    counts = Counter()
    total = 0
    for index, line in enumerate(lines):
        if index == 0:
            line = line.removeprefix('\ufeff')
        if not line.strip():
            continue
        total += 1
        if line.lstrip().startswith('{'):
            try:
                item = json.loads(line)
                value = item.get('level') or item.get('severity')
            except (ValueError, RecursionError):
                value = None
            match = LEVEL.fullmatch(str(value).strip())
        else:
            match = LEVEL.search(line)
        level = match[1].upper() if match else 'UNKNOWN'
        counts['WARNING' if level == 'WARN' else level] += 1
    errors = sum(counts[key] for key in ('ERROR', 'CRITICAL', 'FATAL'))
    return dict(records=total, levels=dict(sorted(counts.items())), errors=errors,
                error_percent=round(100 * errors / total, 2) if total else 0)


def percent(value):
    try:
        threshold = Decimal(value)
    except InvalidOperation:
        raise argparse.ArgumentTypeError('expected a percentage from 0 to 100') from None
    if not threshold.is_finite() or not 0 <= threshold <= 100:
        raise argparse.ArgumentTypeError('expected a percentage from 0 to 100')
    return threshold


def exceeds_error_limit(errors, records, threshold):
    if not errors:
        return False
    if threshold < 1 and threshold.adjusted() < -len(str(records)):
        return True
    numerator, denominator = threshold.as_integer_ratio()
    return 100 * errors * denominator > numerator * records


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('file', nargs='?', default='-', help='UTF-8 file, gzip archive (.gz) or - for stdin')
    parser.add_argument('--json', action='store_true')
    parser.add_argument('--fail-on-error', action='store_true')
    parser.add_argument('--fail-on-unknown', action='store_true',
                        help='exit 1 if any record lacks a recognized level')
    parser.add_argument('--max-error-percent', type=percent,
                        help='exit 1 when the exact error rate exceeds this percentage')
    args = parser.parse_args()
    try:
        if args.file == '-':
            data = summarize(sys.stdin)
        else:
            path = Path(args.file)
            opener = gzip.open if path.suffix.lower() == '.gz' else open
            with opener(path, 'rt', encoding='utf-8-sig', errors='replace') as stream:
                data = summarize(stream)
    except (OSError, EOFError, zlib.error) as exc:
        parser.error(str(exc))
    if args.json:
        print(json.dumps(data, indent=2))
    else:
        print(f"{data['records']} records | {data['errors']} error(s) ({data['error_percent']:.2f}%)")
        for level, count in data['levels'].items():
            print(f'{level:10} {count:7}')
    over_limit = (args.max_error_percent is not None and data['records'] > 0 and
                  exceeds_error_limit(data['errors'], data['records'], args.max_error_percent))
    return int(over_limit or (args.fail_on_error and data['errors'] > 0) or
               (args.fail_on_unknown and 'UNKNOWN' in data['levels']))


if __name__ == '__main__':
    sys.exit(main())
