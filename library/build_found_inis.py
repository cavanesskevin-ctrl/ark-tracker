"""Turns the INIs collected from Discord into found_inis.json. Run by hand: python build_found_inis.py <raw.json> [-v]
The repo is public: no server names, user names or message links may ever go in here."""
import collections, json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
RAW = json.load(open(sys.argv[1], encoding='utf-8'))

# Left out: removes grass/trees/rocks, shows or hides parts of the world, or lets you see through walls
BLOCKED = re.compile(r'^(?:r\.)*(grass\.?enable|foliage\.?enable|loddistancescale|foliage\.(loddistancescale|maxtrianglestorender|densityscale|cull\w*|min\w*)|(r\.)?setnearclipplane|'
                     r'show.*|wp\.runtime\.(?!hlod).*|(r\.)?(staticmesh|instancedstatic)\w*|(r\.)?streaming\.?poolsize\w*|slate\..*|csv\..*)$', re.I)
RISKY = {'r.postprocessing.disablematerials': 'turns off screen effects', 'r.water.singlelayer': 'hides the water surface',
         'fx.enableniagaraspriterendering': 'hides some fire and smoke', 'r.shading.furnacetest': 'flattens all lighting',
         'r.skyatmosphere': 'removes the sky', 'ark.maxactivedestroyedmeshgeocollectioncount': ''}


def key_set(pairs):
    """Command plus whether it is off, on or negative, so 'gamma 3' and 'gamma 4' count as the same thing."""
    out = set()
    for k, v in pairs:
        try:
            v = (float(v) > 0) - (float(v) < 0)
        except ValueError:
            v = v.lower()
        out.add((k.lower(), v))
    return out


def alike(a, b):
    return len(a & b) / len(a | b)


def ours():
    import importlib.util
    text = open(os.path.join(HERE, 'build_posts.py'), encoding='utf-8').read()
    for m in re.finditer(r"^     '((?:\w+[\w.]* ?[\w.]* ?[-\d.]*)(?: \| [^'|]+)+)'\)", text, re.M):
        yield key_set([c.rsplit(' ', 1) for c in m[1].split(' | ') if ' ' in c])


known = list(ours())
assert len(known) >= 12, len(known)
clean = []
for u in RAW:
    pairs, cut = [], False
    for k, v in u['p']:
        if k.lower() == 'stat':
            continue
        if BLOCKED.match(k):
            cut = True
            continue
        pairs.append((k, v))
    if len(pairs) >= 4:
        clean.append({**u, 'p': pairs, 'cut': cut, 's': key_set(pairs)})

# most shared first; servers and recent dates count extra
clean.sort(key=lambda u: -(u['c'] + 3 * u['g'] + (4 if u['last'] >= '2026-06' else 2 if u['last'] >= '2026' else 0)))
groups = []
for u in clean:
    g = next((g for g in groups if alike(g['s'], u['s']) >= 0.65), None)
    if g:
        g['seen'] += u['c']
        g['last'] = max(g['last'], u['last'])
        g['variants'] += 1
    else:
        groups.append({**u, 'seen': u['c'], 'variants': 1})
had = [g for g in groups if any(alike(g['s'], k) >= 0.8 for k in known)]
groups = [g for g in groups if g not in had]


def describe(g):
    d = {k.lower(): v for k, v in g['p']}
    on = lambda k: d.get(k, '').startswith('0') and float(d[k] or 0) == 0
    n, tags, what = len(d), [], []
    see = sum((on('r.fog') or on('r.volumetricfog'), on('grass.sizescale') or on('grass.densityscale'), on('r.shadowquality'),
               'gamma' in d or 'r.skylightintensitymultiplier' in d))
    try:
        low = float(d.get('r.screenpercentage', 100)) < 100
    except ValueError:
        low = False
    fps = low or on('sg.texturequality') or on('r.dynamicglobalilluminationmethod')
    if see >= 3:
        tags.append('Max Visibility')
        off = [n for n, ks in (('fog', ('r.fog', 'r.volumetricfog')), ('grass', ('grass.sizescale', 'grass.densityscale')),
                               ('shadows', ('r.shadowquality',))) if any(on(k) for k in ks)]
        what.append('clears ' + (' and '.join([', '.join(off[:-1]), off[-1]]) if len(off) > 1 else off[0]))
    if fps:
        tags.append('Max FPS')
        what.append(f'renders at {d["r.screenpercentage"]}% resolution, so it looks blurry' if low else 'cuts lighting or textures for frames')
    if n <= 9:
        tags.append('Light')
        what.append('short and simple')
    risk = [t for k, t in RISKY.items() if t and (on(k) or (k in ('r.postprocessing.disablematerials', 'r.shading.furnacetest') and k in d and not on(k)))]
    if risk:
        tags.append('Check rules')
    return tags or ['Light'], what or ['mixed graphics changes'], risk


def line(g):
    return ' | '.join(f'{k} {v}' for k, v in g['p'])


main = [g for g in groups if (g['seen'] >= 3 and g['last'] >= '2025') or (g['seen'] >= 2 and g['last'] >= '2026-06')]
main = [g for g in main if len(line(g)) <= 1500]
rest = [g for g in groups if g not in main]
out = {'main': [], 'archive': {}}
for i, g in enumerate(main, 1):
    tags, what, risk = describe(g)
    out['main'].append({'n': i, 'cmd': line(g), 'count': len(g['p']), 'seen': g['seen'], 'last': g['last'][:7], 'tags': tags,
                        'what': what, 'risk': risk, 'cut': g['cut']})
for g in sorted(rest, key=lambda g: g['last'], reverse=True):
    out['archive'].setdefault(g['last'][:4], []).append({'cmd': line(g), 'last': g['last'][:7], 'risk': describe(g)[2], 'cut': g['cut']})
with open(os.path.join(HERE, 'found_inis.json'), 'w', encoding='utf-8', newline='\n') as f:
    json.dump(out, f, ensure_ascii=False, indent=1)
print(f'{len(RAW)} raw, {len(clean)} after cleaning, {len(groups) + len(had)} groups, {len(had)} we already had, '
      f'{len(main)} own posts, archive', {y: len(v) for y, v in out['archive'].items()})
if '-v' in sys.argv:
    for m in out['main']:
        print(m['n'], f"{m['count']}cmd seen{m['seen']} {m['last']}", m['tags'], m['what'], m['risk'], 'cut' if m['cut'] else '', '|', m['cmd'][:110])
    print(collections.Counter(k.lower() for g in groups for k, v in g['p'] if BLOCKED.match(k)))
    print('longest', max(len(line(g)) for g in groups))
