"""CLI version: python game_trimmer.py SRC OUT --keep career player coach [--drop ..] [--always ..] [--dry] [--list]"""
import argparse, sys, os
import trimmer_core as core

p = argparse.ArgumentParser()
p.add_argument("src"); p.add_argument("out", nargs="?")
p.add_argument("--keep", nargs="*", default=[])
p.add_argument("--drop", nargs="*", default=[])
p.add_argument("--always", nargs="*", default=[])
p.add_argument("--dry", action="store_true")
p.add_argument("--list", action="store_true")
a = p.parse_args()
if not os.path.isdir(a.src):
    sys.exit("source folder not found")
if a.list:
    print(core.list_files(a.src))
elif not a.out:
    sys.exit("need OUT folder")
else:
    print(core.trim(a.src, a.out, a.keep, a.drop, a.always, a.dry))
