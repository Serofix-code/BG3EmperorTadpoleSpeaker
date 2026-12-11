"""Scan every BG3 dialog (.lsj) for checks and sets on tadpole related flags and tags.

Usage:
  python scan_dialogs.py <dialogs dir> <names.tsv> <out dir>

<dialogs dir>  folder with the .lsj dialogs extracted from Gustav.pak
               (Divine.exe -a extract-package -x "/Story/Dialogs/.*\\.lsj$" --use-regex)
<names.tsv>    uuid<TAB>name<TAB>kind for every flag and tag, made with
               StoryDump names <folder with Flags/Tags .lsf files>
<out dir>      gets dialog_checks_all.tsv (one line per check or set)
               and dialog_checks_summary.tsv (one line per flag)
"""
import collections
import glob
import json
import os
import re
import sys

INTEREST = re.compile(r"(?i)tadpole|illithid|ceremorph|daisy|absolute|thrall")


def val(x):
    return x.get("value") if isinstance(x, dict) else x


def load_names(path):
    names = {}
    for line in open(path, encoding="utf-8", errors="ignore"):
        p = line.rstrip("\n").split("\t")
        if len(p) >= 2:
            names[p[0]] = p[1]
    return names


def flags(node, key, names):
    blk = node.get(key)
    if not blk:
        return
    for grp in blk[0].get("flaggroup", []):
        typ = val(grp.get("type"))
        for fl in grp.get("flag", []):
            uuid = val(fl.get("UUID"))
            param = val(fl.get("paramval")) if "paramval" in fl else None
            yield typ, names.get(uuid, uuid), val(fl.get("value")), param


def main(dialog_dir, names_path, out_dir):
    names = load_names(names_path)
    rows = []
    for path in glob.glob(os.path.join(dialog_dir, "**", "*.lsj"), recursive=True):
        try:
            nodes = json.load(open(path, encoding="utf-8-sig"))["save"]["regions"]["dialog"]["nodes"][0]["node"]
        except Exception:
            continue
        rel = os.path.relpath(path, dialog_dir).replace("\\", "/")
        for n in nodes:
            for kind in ("checkflags", "setflags"):
                for typ, name, value, param in flags(n, kind, names):
                    if INTEREST.search(name or ""):
                        rows.append((rel, val(n.get("UUID")), val(n.get("constructor")), kind, typ, name, value, param))

    os.makedirs(out_dir, exist_ok=True)
    with open(os.path.join(out_dir, "dialog_checks_all.tsv"), "w", encoding="utf-8", newline="\n") as f:
        f.write("dialog\tnode\tconstructor\tkind\ttype\tname\tvalue\tparam\n")
        for r in rows:
            f.write("\t".join("" if x is None else str(x) for x in r) + "\n")

    agg = collections.defaultdict(lambda: [set(), 0, collections.Counter(), collections.Counter()])
    for rel, _, _, kind, typ, name, value, param in rows:
        a = agg[(kind, name)]
        a[0].add(rel)
        a[1] += 1
        a[2][typ] += 1
        a[3][param] += 1
    with open(os.path.join(out_dir, "dialog_checks_summary.tsv"), "w", encoding="utf-8", newline="\n") as f:
        f.write("kind\tname\tdialogs\tnodes\ttypes\tparams\n")
        for (kind, name), a in sorted(agg.items(), key=lambda kv: (kv[0][0], -len(kv[1][0]))):
            f.write(f"{kind}\t{name}\t{len(a[0])}\t{a[1]}\t{dict(a[2])}\t{dict(a[3])}\n")
    print(f"{len(rows)} rows written to {out_dir}")


if __name__ == "__main__":
    if len(sys.argv) != 4:
        print(__doc__)
        sys.exit(1)
    main(*sys.argv[1:])
