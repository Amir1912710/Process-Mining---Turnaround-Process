"""Extract the declarations and inscriptions of an OCPN Studio model (.ocpn) into readable files.

For every model given it writes, into <out_dir>/<model folder>/<model stem>/:
  functions.rhai        all declared functions (Rhai code, as executed by CPNsim)
  model_reference.md    metadata, colour sets, variables, functions, every net with its
                        places, transitions (guard, time, code segment), arcs (inscription,
                        delay, qualifier), monitors and simulation settings
  declarations.json     the same declarations in machine-readable form (no layout data)

Usage: python extract_ocpn_declarations.py <out_dir> <model.ocpn> [<model.ocpn> ...]
"""
import hashlib, json, sys
from pathlib import Path


def one_line(s):
    return ' '.join(str(s or '').split()).replace('|', '\\|')


def md_code(s):
    s = one_line(s)
    return f'`{s}`' if s else ''


def extract(model, out_root, label):
    raw = Path(model).read_bytes()
    d = json.loads(raw.decode('utf-8'))
    out = Path(out_root) / label
    out.mkdir(parents=True, exist_ok=True)
    meta = d.get('metadata', {})
    sha = hashlib.sha256(raw).hexdigest()

    fns = d.get('functions', [])
    rhai = [f'// Functions declared in {Path(model).name}', f'// SHA-256 of model file: {sha}',
            f'// {len(fns)} functions. Language: Rhai (executed by CPNsim).', '']
    for f in fns:
        rhai += [f'// ---- {f["name"]} ----', f['code'].rstrip(), '']
    (out / 'functions.rhai').write_text('\n'.join(rhai), encoding='utf-8')

    L = [f'# {d.get("ocpnName", Path(model).stem)}', '',
         f'Source file: `{Path(model).name}`  ', f'SHA-256: `{sha}`', '']
    if meta:
        L += ['## Metadata', '']
        for k, v in meta.items():
            L.append(f'- **{k}**: {one_line(v if not isinstance(v, (list, dict)) else json.dumps(v, ensure_ascii=False))}')
        L.append('')
    L += ['## Simulation settings', '', f'- epoch: `{d.get("simulationEpoch")}`']
    for k, v in (d.get('simulationSettings') or {}).items():
        L.append(f'- {k}: `{v}`')
    L += ['', f'## Colour sets ({len(d.get("colorSets", []))})', '', '| Name | Timed | Definition |', '|---|---|---|']
    for c in d.get('colorSets', []):
        L.append(f'| {c["name"]} | {c.get("timed", "")} | {md_code(c.get("definition"))} |')
    L += ['', f'## Variables ({len(d.get("variables", []))})', '', '| Variable | Colour set |', '|---|---|']
    for v in d.get('variables', []):
        L.append(f'| {v["name"]} | {v.get("colorSet", "")} |')
    if d.get('priorities'):
        L += ['', '## Priorities', '']
        for p in d['priorities']:
            L.append(f'- {one_line(json.dumps(p, ensure_ascii=False))}')
    L += ['', f'## Functions ({len(fns)})', '', 'Full code is in `functions.rhai`.', '']
    for f in fns:
        L += [f'### `{f["name"]}`', '', '```rust', f['code'].rstrip(), '```', '']

    nets = []
    for n in d.get('petriNets', []):
        pid = {p['id']: one_line(p['name']) for p in n.get('places', [])}
        tid = {t['id']: one_line(t['name']) for t in n.get('transitions', [])}
        name = lambda i: pid.get(i) or tid.get(i) or i
        L += [f'## Net: {n["name"]}', '',
              f'{len(n.get("places", []))} places, {len(n.get("transitions", []))} transitions, {len(n.get("arcs", []))} arcs.', '',
              '### Places', '', '| Id | Name | Colour set | Port | Initial marking |', '|---|---|---|---|---|']
        for p in n.get('places', []):
            im = one_line(p.get('initialMarking'))
            L.append(f'| {p["id"]} | {one_line(p["name"])} | {p.get("colorSet", "")} | {p.get("portType", "") or ""} | {md_code(im[:300] + (" ..." if len(im) > 300 else ""))} |')
        L += ['', '### Transitions', '', '| Id | Name | Guard | Time | Priority | Code segment | Subpage |', '|---|---|---|---|---|---|---|']
        for t in n.get('transitions', []):
            sub = t.get('subPageId') or t.get('subpage') or ''
            L.append(f'| {t["id"]} | {one_line(t["name"])} | {md_code(t.get("guard"))} | {md_code(t.get("time"))} | {t.get("priority", "")} | {md_code(t.get("codeSegment"))} | {sub} |')
        L += ['', '### Arcs', '', '| Id | From | To | Inscription | Delay | Qualifier |', '|---|---|---|---|---|---|']
        for a in n.get('arcs', []):
            L.append(f'| {a["id"]} | {name(a["source"])} | {name(a["target"])} | {md_code(a.get("inscription"))} | {md_code(a.get("delay"))} | {a.get("qualifier", "") or ""} |')
        L.append('')
        strip = lambda o: {k: v for k, v in o.items() if k not in ('position', 'size', 'marking', 'labelOffset', 'bendpoints', 'style')}
        nets.append(dict(id=n['id'], name=n['name'], places=[strip(p) for p in n.get('places', [])],
                         transitions=[strip(t) for t in n.get('transitions', [])], arcs=[strip(a) for a in n.get('arcs', [])]))
    L += [f'## Monitors ({len(d.get("monitors", []))})', '', '| Name | Type | Enabled | Places | Transitions | Config |', '|---|---|---|---|---|---|']
    for m in d.get('monitors', []):
        L.append(f'| {m["name"]} | {m.get("type", "")} | {m.get("enabled", "")} | {", ".join(m.get("placeIds", []))} | {", ".join(m.get("transitionIds", []))} | {md_code(json.dumps(m.get("config", {})))} |')
    (out / 'model_reference.md').write_text('\n'.join(L) + '\n', encoding='utf-8')
    (out / 'declarations.json').write_text(json.dumps(dict(
        source=Path(model).name, sha256=sha, metadata=meta, simulationEpoch=d.get('simulationEpoch'),
        simulationSettings=d.get('simulationSettings'), colorSets=d.get('colorSets'), variables=d.get('variables'),
        priorities=d.get('priorities'), functions=fns, monitors=d.get('monitors'), nets=nets), indent=1, ensure_ascii=False), encoding='utf-8')
    return {f['name']: f['code'] for f in fns}


def main(out, models):
    out = Path(out); out.mkdir(parents=True, exist_ok=True)
    # label = parent folder / file stem, so equally named models from different studies stay apart
    labels = [f'{Path(m).parent.name}/{Path(m).stem}' for m in models]
    all_fns = {lab: extract(m, out, lab) for m, lab in zip(models, labels)}
    # comparison of function code across the extracted models
    names = sorted({n for f in all_fns.values() for n in f})
    stems = list(all_fns)
    L = ['# Function comparison across models', '', 'Legend: `=` same code as the first model, `≠` different code, `–` not declared.', '',
         '| Function | ' + ' | '.join(stems) + ' |', '|---|' + '---|' * len(stems)]
    ref = all_fns[stems[0]]
    for n in names:
        cells = []
        for s in stems:
            c = all_fns[s].get(n)
            cells.append('–' if c is None else ('=' if c == ref.get(n) else '≠'))
        L.append(f'| `{n}` | ' + ' | '.join(cells) + ' |')
    (out / 'FUNCTION_COMPARISON.md').write_text('\n'.join(L) + '\n', encoding='utf-8')
    print(f'extracted {len(models)} models, {len(names)} distinct functions')


if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2:])
