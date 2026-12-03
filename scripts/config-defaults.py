#!/usr/bin/env python3
"""Print dotted YAML key paths (and their default values) from a freshly generated server config.

Use it to verify tuning advice against the REAL defaults of a new Paper/Purpur version
before writing them into docs. Stdlib only (indent-based walk, no PyYAML needed).

  config-defaults.py config/paper-world-defaults.yml                 # all leaf paths
  config-defaults.py spigot.yml hopper-transfer nerf-spawner-mobs     # only keys matching these names
  config-defaults.py config/paper-world-defaults.yml misc.redstone-implementation   # or full dotted paths
"""
import sys


def walk(path, wanted):
    stack, hits = [], 0
    for line in open(path, encoding="utf-8"):
        s = line.rstrip("\n")
        if not s.strip() or s.lstrip().startswith(("#", "- ")) or ":" not in s:
            continue
        ind = len(s) - len(s.lstrip())
        key, _, val = s.strip().partition(":")
        while stack and stack[-1][0] >= ind:
            stack.pop()
        stack.append((ind, key))
        val = val.strip()
        full = ".".join(k for _, k in stack)
        if wanted and key not in wanted and full not in wanted:
            continue
        if wanted or val:
            hits += 1
            print(full, "=", val or "<section>")
    if wanted and not hits:
        sys.exit(f"no key matched {sorted(wanted)} in {path}")


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print(__doc__)
        sys.exit(2)
    walk(sys.argv[1], set(sys.argv[2:]))
