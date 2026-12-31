# Log Report

A dependency-free Python CLI for summarizing application logs. It reads one line at a time and outputs counts, without copying message text into the report.

## Try it with Python 3.10+

```sh
python log_report.py sample.log
python log_report.py --json sample.log
python -m unittest -v
```

The sample has four records, including one warning and one error (25%). Pass a path or pipe records on standard input. Use `--fail-on-error` to return exit status 1 when any ERROR, CRITICAL or FATAL record appears. Use `--fail-on-unknown` to catch unrecognized records, including malformed JSON objects. Combine the flags for a strict pipeline. Use `--max-error-percent 5` to fail a CI job when the error rate exceeds 5%, independently of the rounded percentage shown in the report. A rate equal to the threshold passes. The report is still printed before exit. File and argument errors return 2.

```sh
printf '%s\n' '{"level":"INFO"}' 'unclassified' | python log_report.py --json --fail-on-unknown
# Two records, one UNKNOWN, exit status 1
```

## Archived logs

Run `python log_report.py --json --max-error-percent 5 app.log.gz` to inspect a gzip archive directly. The CLI decompresses it as a stream. A damaged archive returns status 2 and produces no partial report.

## Counting rules

- Blank lines are skipped. Each remaining line contributes to the denominator.
- JSON objects use level or severity. Malformed object lines count as UNKNOWN.
- Text uses the first recognized standalone level, ignoring case. WARN becomes WARNING. Text messages mentioning a level may be misclassified.
- Multiline traces are counted line by line. Memory use depends on the longest record, not the total number of records.
