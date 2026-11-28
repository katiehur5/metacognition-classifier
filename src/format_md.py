"""Turn each <root>/<ResponseId>/aligned/slices.jsonl into readable Markdown.

Writes <root>/<ResponseId>/formatted/<ResponseId>.md (does not touch the aligned files).

Run:  python3 src/format_md.py [--root DIR] [--rid R_xxx ...]
"""
import argparse
import glob
import json
import os
import sys
from collections import defaultdict

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import decode_kl as kl  # noqa: E402

DEFAULT_ROOT = os.path.join(HERE, "..", "data", "output")


def load(path):
    with open(path, encoding="utf-8") as fh:
        return [json.loads(line) for line in fh if line.strip()]


def cell(s):
    return s.replace("|", "\\|").replace("\n", " ")


def prompt_table(rs):
    """One Time | Interface activity | Think-aloud table, events de-duplicated across slices."""
    rows = {}
    for r in rs:
        for e in r["events"]:
            rows[(e["rel_ms"], 0, e["desc"])] = (e["rel"], e["desc"], "")
        rows[(r["rel_start_ms"], 1, r["text"])] = (r["rel_start"], "", '"%s"' % r["text"])
    out = ["| Time | Interface activity | Think-aloud |", "|---|---|---|"]
    for k in sorted(rows):
        t, act, talk = rows[k]
        out.append("| %s | %s | %s |" % (t, cell(act), cell(talk)))
    return out + [""]


def format_participant(rid, recs):
    first = recs[0]
    lines = ["# %s" % rid, "",
             "Transcript: `%s` · offset %.1f s · activity shown within −%.0f s / +%.0f s of speech"
             % (first["transcript"], first["offset_ms"] / 1000,
                first["window_before_ms"] / 1000, first["window_after_ms"] / 1000), ""]

    by_prompt = defaultdict(list)
    for r in recs:
        by_prompt[(r["display_pos"], r["prompt_id"])].append(r)

    for (pos, pid), rs in sorted(by_prompt.items()):
        lines += ["## %s · position %d of %d%s" % (pid, pos, rs[0]["n_prompts"], " · SKIPPED" if rs[0]["skipped"] else ""), ""]
        lines += prompt_table(rs)
    return "\n".join(lines)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--root", default=DEFAULT_ROOT, help="output root holding one folder per ResponseId")
    ap.add_argument("--rid", action="append", default=[], help="only format this ResponseId (repeatable)")
    a = ap.parse_args()
    run(a.root, a.rid)


def run(root, rids=()):
    """Format every <root>/<rid>/aligned/slices.jsonl. Returns the paths written."""
    written = []
    for slices in sorted(glob.glob(os.path.join(root, "*", "aligned", "slices.jsonl"))):
        rid = os.path.basename(os.path.dirname(os.path.dirname(slices)))
        if rids and rid not in rids:
            continue
        recs = load(slices)
        if not recs:
            print("skip %s (no in-prompt speech)" % rid)
            continue
        path = os.path.join(kl.rid_dir(root, rid, "formatted"), rid + ".md")
        with open(path, "w", encoding="utf-8") as fh:
            fh.write(format_participant(rid, recs))
        print("wrote", os.path.relpath(path))
        written.append(path)
    return written


if __name__ == "__main__":
    main()
