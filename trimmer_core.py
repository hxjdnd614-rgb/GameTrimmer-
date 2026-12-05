import os
import shutil
from collections import defaultdict


def walk(src):
    for root, _, files in os.walk(src):
        for f in files:
            full = os.path.join(root, f)
            yield full, os.path.relpath(full, src)


def matches(rel, words):
    r = rel.lower()
    return any(w.lower() in r for w in words)


def human(n):
    for u in ("B", "KB", "MB", "GB"):
        if n < 1024:
            return "%.1f%s" % (n, u)
        n /= 1024
    return "%.1fTB" % n


def split_words(text):
    return [w for w in text.replace(",", " ").split() if w]


def list_files(src):
    top = defaultdict(lambda: [0, 0])
    ext = defaultdict(lambda: [0, 0])
    for full, rel in walk(src):
        s = os.path.getsize(full)
        t = rel.split(os.sep)[0]
        e = os.path.splitext(rel)[1].lower() or "(none)"
        top[t][0] += 1
        top[t][1] += s
        ext[e][0] += 1
        ext[e][1] += s
    out = ["== TOP LEVEL =="]
    for k, (c, s) in sorted(top.items(), key=lambda x: -x[1][1]):
        out.append("%s  |  %d files  %s" % (k, c, human(s)))
    out.append("")
    out.append("== EXTENSIONS ==")
    for k, (c, s) in sorted(ext.items(), key=lambda x: -x[1][1]):
        out.append("%s  |  %d files  %s" % (k, c, human(s)))
    return "\n".join(out)


def trim(src, out, keep, drop, always, dry=True):
    kept = dropped = ksize = dsize = 0
    log = []
    for full, rel in walk(src):
        size = os.path.getsize(full)
        if matches(rel, drop):
            k = False
        else:
            k = matches(rel, always) or matches(rel, keep)
        if k:
            kept += 1
            ksize += size
            log.append("KEEP  " + rel)
            if not dry:
                dst = os.path.join(out, rel)
                os.makedirs(os.path.dirname(dst), exist_ok=True)
                shutil.copy2(full, dst)
        else:
            dropped += 1
            dsize += size
            log.append("DROP  " + rel)
    if not dry:
        os.makedirs(out, exist_ok=True)
        with open(os.path.join(out, "_trim_report.txt"), "w", encoding="utf-8") as f:
            f.write("\n".join(log))
    head = "DRY RUN (nothing copied)\n" if dry else "DONE\n"
    return "%sKept: %d files (%s)\nDropped: %d files (%s)" % (
        head, kept, human(ksize), dropped, human(dsize))
