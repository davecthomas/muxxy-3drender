"""Read the Muxxy source tree and write data/modules.json: every module, its package, its line count and what it imports.
Run: python3 tools/extract_modules.py ../meta-harness"""
import ast, json, pathlib, subprocess, sys
root = pathlib.Path(sys.argv[1]).resolve()
src = root / "src/meta_harness"
mods = {}
for p in sorted(src.rglob("*.py")):
    r = p.relative_to(src)
    if p.name == "__init__.py" or "migrations" in r.parts or "__pycache__" in r.parts: continue
    parts = r.with_suffix("").parts
    mods[".".join(parts)] = {"name": parts[-1], "package": parts[0] if len(parts) > 1 else "core", "lines": len(p.read_text().splitlines()), "path": p}
for k, m in mods.items():
    out = set()
    pkg = k.split(".")[:-1]
    for n in ast.walk(ast.parse(m["path"].read_text())):
        names = []
        if isinstance(n, ast.Import): names = [a.name for a in n.names]
        elif isinstance(n, ast.ImportFrom):
            if n.level:
                up = pkg[: len(pkg) - n.level + 1]; b = ".".join(up + ([n.module] if n.module else []))
            else: b = n.module or ""
            names = [b] + [f"{b}.{a.name}".lstrip(".") for a in n.names]
        for x in names:
            x = x.removeprefix("meta_harness.")
            if x in mods and x != k: out.add(x)
    m["imports"] = sorted(out)
for m in mods.values(): del m["path"]
commit = subprocess.run(["git", "-C", root, "rev-parse", "--short", "HEAD"], capture_output=True, text=True).stdout.strip()
json.dump({"commit": commit, "modules": mods}, open("data/modules.json", "w"), indent=1)
print(commit, len(mods), "modules", sum(len(m["imports"]) for m in mods.values()), "imports", max(m["lines"] for m in mods.values()), "max lines")
