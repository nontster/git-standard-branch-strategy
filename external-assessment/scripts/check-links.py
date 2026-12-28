"""Check relative links, anchors and line-number links in external-assessment/*.md.

Usage: python3 external-assessment/scripts/check-links.py  (expects "errors: 0")
"""
import re, os, sys, glob
base = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

def slug(h):
    h = h.strip().lower()
    h = re.sub(r"[^\w\- \u0E00-\u0E7F]", "", h)
    return h.replace(" ", "-")

def anchors(path):
    a = set()
    counts = {}
    in_code = False
    for line in open(path, encoding="utf-8"):
        if line.startswith("```"):
            in_code = not in_code
        if in_code:
            continue
        m = re.match(r"^#{1,6}\s+(.*)", line)
        if m:
            s = slug(m.group(1))
            n = counts.get(s, 0)
            a.add(s if n == 0 else f"{s}-{n}")
            counts[s] = n + 1
        for i in re.findall(r'<a id="([^"]+)"', line):
            a.add(i)
    return a

errors = 0
for f in sorted(glob.glob(base + "/**/*.md", recursive=True)):
    text = open(f, encoding="utf-8").read()
    for target in re.findall(r"\]\(([^)\s]+)\)", text):
        if target.startswith("http"):
            continue
        path, _, frag = target.partition("#")
        tp = os.path.normpath(os.path.join(os.path.dirname(f), path)) if path else f
        if not os.path.exists(tp):
            print("MISSING FILE", os.path.relpath(f, base), target); errors += 1; continue
        if frag:
            m = re.match(r"L(\d+)(?:-L(\d+))?$", frag)
            if m:
                n = sum(1 for _ in open(tp, encoding="utf-8"))
                hi = int(m.group(2) or m.group(1))
                if hi > n:
                    print("BAD LINE", os.path.relpath(f, base), target, n); errors += 1
            elif frag not in anchors(tp):
                print("BAD ANCHOR", os.path.relpath(f, base), target); errors += 1
print("errors:", errors)
sys.exit(1 if errors else 0)
