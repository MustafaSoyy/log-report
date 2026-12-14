# Log Report

A dependency-free Python CLI for summarizing application logs. It reads one line at a time and outputs counts, without copying message text into the report.

## Try it with Python 3.10+

```sh
python log_report.py sample.log
python log_report.py --json sample.log
python -m unittest -v
```

The sample has four records, including one warning and one error (25%). Pass a path or pipe records on standard input. Use `--fail-on-error` to return exit status 1 when any ERROR, CRITICAL or FATAL record appears. File and argument errors return 2.

## Counting rules

- Blank lines are skipped. Each remaining line contributes to the denominator.
- JSON objects use level or severity. Malformed object lines count as UNKNOWN.
- Text uses the first recognized standalone level, ignoring case. WARN becomes WARNING. Text messages mentioning a level may be misclassified.
- Multiline traces are counted line by line. Memory use depends on the longest record, not the total number of records.
