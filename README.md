# metacognition-classifier

## How to run

```
python3 src/decode_kl.py data/kl/<export>.csv                       # decode keystroke logs
python3 src/align.py data/kl/<export>.csv --researcher "<name>"      # line up with Zoom transcripts
python3 src/format_md.py                                             # readable Markdown per response
```

Add `--rid R_xxx` (repeatable) to any script to only process some responses.
Tests: `python3 -m unittest discover tests`

## Data layout
```
data/
  kl/                   # input (uploaded from Qualtrics Data & Analysis)
  output/               # output from scripts
  transcripts/          # input (uploaded from Zoom files)
```

## Output layout

```
data/output/
  run_report.md          # whole-run summary: missing / unmatched / duplicate transcripts
  <ResponseId>/
    decoded/             # events.csv, timeline_<rid>_<prompt>.md
    aligned/             # merged_<rid>_pos<k>_<prompt>.md, outside_<rid>.md, slices.jsonl, report.md
    formatted/           # <rid>.md
```
