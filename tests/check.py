#!/usr/bin/env python3
"""Repository checks: skill front matter, the density script on the example shot list, script syntax."""
import json, pathlib, py_compile, re, subprocess, sys, tempfile
ROOT = pathlib.Path(__file__).resolve().parent.parent
fail = []
skills = sorted(p for p in (ROOT / 'skills').iterdir() if p.is_dir())
if len(skills) != 5: fail.append(f'expected 5 skills, found {len(skills)}')
for s in skills:
    text = (s / 'SKILL.md').read_text(encoding='utf-8')
    m = re.match(r'---\nname: (.+)\ndescription: (.+)\n---\n', text)
    if not m: fail.append(f'{s.name}: front matter missing or malformed'); continue
    if m.group(1) != s.name: fail.append(f'{s.name}: name "{m.group(1)}" does not match its folder')
    if not 30 <= len(m.group(2)) <= 1024: fail.append(f'{s.name}: description length {len(m.group(2))}')
listed = json.loads((ROOT / '.claude-plugin/marketplace.json').read_text(encoding='utf-8'))['plugins'][0]['skills']
if sorted(listed) != [f'./skills/{s.name}' for s in skills]: fail.append('marketplace.json skill list is out of date')
v1 = json.loads((ROOT / '.claude-plugin/plugin.json').read_text(encoding='utf-8'))['version']
v2 = json.loads((ROOT / '.claude-plugin/marketplace.json').read_text(encoding='utf-8'))['metadata']['version']
if v1 != v2: fail.append(f'version mismatch: plugin.json {v1}, marketplace.json {v2}')
if f'## {v1}' not in (ROOT / 'CHANGELOG.md').read_text(encoding='utf-8'): fail.append(f'CHANGELOG.md has no entry for {v1}')
for py in (ROOT / 'skills').rglob('*.py'):
    try: py_compile.compile(str(py), doraise=True)
    except py_compile.PyCompileError as e: fail.append(f'{py.name}: {e.msg}')
d = ROOT / 'skills/video-info-density'
with tempfile.TemporaryDirectory() as out:
    r = subprocess.run([sys.executable, str(d / 'scripts/measure_density.py'), str(d / 'examples/shots.example.json'),
                        '--terms', str(d / 'examples/terms.example.txt'), '--out', out], capture_output=True, text=True)
    if r.returncode: fail.append('measure_density.py failed: ' + r.stderr[-300:])
    else:
        got = json.load(open(pathlib.Path(out) / 'density.json', encoding='utf-8'))['tight']
        if got != [5, 6]: fail.append(f'density example: expected tight shots [5, 6], got {got}')
print('\n'.join(fail) if fail else 'all checks passed'); sys.exit(1 if fail else 0)
