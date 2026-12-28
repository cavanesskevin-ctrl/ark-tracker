"""Turns downloaded source files into the small data files the bot uses. Run by hand, not by the bot.
usage: python build_data.py <folder with wiki/ and asb/ downloads> [-v]"""
import collections, json, math, os, re, sys

SRC = sys.argv[1]
OUT = os.path.dirname(os.path.abspath(__file__))
ISLANDS = {'Big Trees': 'Elder Tree Wilds', 'Electric Island': 'Stormspire Crags', 'Glacier': 'Scarlet Frostlands',
           'Volcano': 'Ashbloom Peaks', 'Elemental Island': 'Elemental Sanctum'}
RES_NAMES = {'GrassAlchemycrystal': 'Grass Alchemy Crystal', 'GlacialAlchemyCrystal': 'Glacier Alchemy Crystal',
             'ElectricAlchemycrystal': 'Electric Alchemy Crystal', 'VolcanicAlchemyCrystal': 'Volcano Alchemy Crystal',
             'ElementAlchemycrystal': 'Element Alchemy Crystal', 'metal': 'Metal', 'metal-rich': 'Rich Metal',
             'crystal': 'Crystal', 'obsidian': 'Obsidian', 'oil': 'Oil', 'silica pearls': 'Silica Pearls',
             'black-pearl': 'Black Pearls', 'sulfur': 'Sulfur', 'gem-red': 'Red Gem', 'Red-Sap': 'Red Sap',
             'gem-blue': 'Blue Gem', 'Blue-Sap': 'Blue Sap', 'gem-green': 'Green Gem', 'FungalWood': 'Fungal Wood',
             'keratin': 'Keratin', 'organic-polymer': 'Organic Polymer'}


def load(name):
    with open(os.path.join(SRC, name), encoding='utf-8-sig') as f:
        return json.load(f)


def save(name, data):
    path = os.path.join(OUT, name)
    with open(path, 'w', encoding='utf-8', newline='\n') as f:
        json.dump(data, f, ensure_ascii=False, separators=(',', ':'), sort_keys=True)
    print(name, os.path.getsize(path) // 1024, 'KB')


def dist(a, b):
    return math.hypot(a[0] - b[0], a[1] - b[1])


def spread(points, n, gap):
    """Best points first, skipping any that sit next to one already picked."""
    out = []
    for p in points:
        if all(dist(p, q) >= gap for q in out):
            out.append(p)
            if len(out) == n:
                break
    return out


# ----- map data -----
towers = []
for m in load('wiki/Data_Maps_Exploration_Dragontopia.json')['markers']['watchtower']:
    isl, number = re.match(r'Watchtower: (.+?) #(\d+)', m['name']).groups()
    towers.append([m['lat'], m['lon'], ISLANDS[isl], int(number)])


def island(lat, lon):
    return min(towers, key=lambda t: dist(t, (lat, lon)))[2]


resources = {}
for key, marks in load('wiki/Data_Maps_Resources_Dragontopia_ASA.json')['markers'].items():
    pts = []
    for m in marks:  # x is longitude, y is latitude
        n = re.match(r'(\d+)', m.get('name', ''))
        pts.append([m['y'], m['x'], int(n[1]) if n else 1])
    resources[RES_NAMES[key]] = spread(sorted(pts, key=lambda p: -p[2]), 12, 2)

caves = collections.defaultdict(list)
for m in load('wiki/Data_Maps_Dragontopia_Caves_ASA.json')['markers']['cave-entrance']:
    caves[m['name']].append([m['lat'], m['lon']])

areas = collections.defaultdict(list)
for g in load('wiki/Data_Spawn_Map_Dragontopia.json'):
    if 'Clay' in g['n']:
        continue  # Stone Army group, not the normal wild spawns
    names = collections.Counter()
    for e in g['e']:
        for s in e['s']:
            names[s['n']] = max(names[s['n']], e['c'] * s['c'])
    for s in g['s']:
        for box in s['l']:  # longitude comes first in this file; a few entries are single points, not boxes
            lon1, lat1, lon2, lat2 = box if len(box) == 4 else (box[0] - .5, box[1] - .5, box[0] + .5, box[1] + .5)
            for n, chance in names.items():
                areas[n].append([round((lat1 + lat2) / 2, 1), round((lon1 + lon2) / 2, 1),
                                 (s['f'] or 0) * chance * (lat2 - lat1) * (lon2 - lon1)])

# The coordinate order is checked against where separate guides say these dragons live
for n, isl in {'Qilin': 'Elder Tree Wilds', 'Silvanor': 'Elder Tree Wilds', 'Vitryon': 'Stormspire Crags',
               'Nanuqo': 'Scarlet Frostlands', 'Pyraxus': 'Ashbloom Peaks'}.items():
    tot = sum(a[2] for a in areas[n])
    ok = sum(a[2] for a in areas[n] if island(a[0], a[1]) == isl) / tot
    bad = sum(a[2] for a in areas[n] if island(a[1], a[0]) == isl) / tot
    print(f'{n}: {ok:.0%} on {isl} (other coordinate order: {bad:.0%})')
    assert ok > .5 and ok >= bad, n

# ----- wiki pages -----
pages = {**load('wiki/pages.json'), **load('wiki/pages2.json')}


def clean(v):
    v = re.sub(r'<!--.*?-->|<ref.*?</ref>', '', v, flags=re.S)
    v = re.sub(r'<br\s*/?>', ', ', v)
    for _ in range(3):
        v = re.sub(r'\{\{(?:ItemLink|Icon|Link)\|(?:[^{}|=]*=[^{}|]*\|)*([^{}|]+)[^{}]*\}\}', r'\1', v, flags=re.I)
    v = re.sub(r'\[\[(?:[^\]|]*\|)?([^\]]*)\]\]', r'\1', v)
    v = re.sub(r"\{\{[^{}]*\}\}|<[^>]+>|'''?", '', v)
    return re.sub(r'\s+', ' ', v).strip(' ,')


def infobox(text, kinds):
    text = re.sub(r'<!--.*?-->', '', text, flags=re.S)
    m = re.search(r'\{\{\s*infobox (' + kinds + r')\s*(?=[|\n}])', text, re.I)
    if not m:
        return None, {}
    depth, i, parts, cur = 1, m.end(), [], ''
    while i < len(text) and depth:
        two = text[i:i + 2]
        if two in ('{{', '[['):
            depth, cur, i = depth + 1, cur + two, i + 2
        elif two in ('}}', ']]'):
            depth, i = depth - 1, i + 2
            if depth:
                cur += two
        elif text[i] == '|' and depth == 1:
            parts.append(cur)
            cur, i = '', i + 1
        else:
            cur, i = cur + text[i], i + 1
    parts.append(cur)
    f = {}
    for p in parts:
        k, eq, v = p.partition('=')
        if eq:
            f[k.strip().lower()] = clean(v)
    return m[1].lower(), f


def num(v):
    return float(v.replace(',', '')) if re.fullmatch(r'[\d,]+(?:\.\d+)?', v or '') else None


items = {}
for title, text in pages.items():
    kind, f = infobox(text, 'item|weapon|structure|armor|resource|consumable|artifact')
    if not kind or 'mobile' in f.get('game', '').lower():
        continue
    it = {}
    ing = [[num(f.get(f'quantity{i}')), f[f'ingredient{i}']] for i in range(1, 16) if f.get(f'ingredient{i}')]
    if ing:
        it['ing'] = ing
    made = [f[k] for k in ['craftedin'] + [f'craftedin{i}' for i in range(2, 9)] if f.get(k)]
    if made:
        it['at'] = made[:4]
    for src, dst in (('requiredlevel', 'lvl'), ('engrampoints', 'ep'), ('craftingnr', 'makes'), ('weight', 'wt'),
                     ('health', 'hp'), ('stacksize', 'stack')):
        if num(f.get(src)) is not None:
            it[dst] = num(f[src])
    for src, dst in (('type', 'type'), ('dlc', 'dlc'), ('ammoused', 'ammo'), ('fuel', 'fuel')):
        if f.get(src) and len(f[src]) < 150:
            it[dst] = f[src]
    if 'skin' in it.get('type', '').lower() and 'ing' not in it:
        continue
    items[title] = it

dinos = {}
asb = collections.defaultdict(list)
for s in load('asb/asa.json')['species']:
    if s.get('name') and s.get('breeding') and not s.get('variants'):  # variants are mission/minion versions
        asb[s['name']].append(s['breeding'])
for n in sorted(set(areas) | {'Drathorak'}):
    if n.startswith(('Alpha ', 'Stone ')):
        continue
    d = {}
    pts = sorted(areas.get(n, []), key=lambda p: -p[2])
    if pts:
        tot = collections.Counter()
        for p in pts:
            tot[island(p[0], p[1])] += p[2]
        whole = sum(tot.values())
        d['isl'] = [i for i, w in tot.most_common() if w > 0.05 * whole] or [island(*pts[0][:2])]
        d['at'] = [p[:2] for p in spread(pts, 5, 5)]
    base = n if n in pages else re.sub(r'^(Aberrant |X-)', '', n)
    _, f = infobox(pages.get(base, ''), 'creature|boss')
    for src, dst in (('diet', 'diet'), ('temperament', 'temper'), ('kibble', 'kibble'), ('favoritefood', 'food'),
                     ('tameable', 'tame'), ('rideable', 'ride'), ('breedable', 'breed'), ('torporimmune', 'noko'),
                     ('nonviolenttame', 'passive'), ('knockouttame', 'ko')):
        if f.get(src) and len(f[src]) < 90:
            d[dst] = f[src]
    if base in pages:
        d['wiki'] = base
    if asb.get(n):
        d['breed_s'] = {k: v for k, v in asb[n][0].items() if k in (
            'gestationTime', 'incubationTime', 'eggTempMin', 'eggTempMax', 'maturationTime',
            'matingCooldownMin', 'matingCooldownMax')}
    dinos[n] = d

save('dragontopia.json', {'towers': towers, 'resources': resources, 'caves': caves, 'dinos': dinos})
save('items.json', items)
print(len(items), 'items,', sum('ing' in i for i in items.values()), 'with recipes;', len(dinos), 'creatures,',
      sum('breed_s' in d for d in dinos.values()), 'with ASA breeding data,', sum('wiki' in d for d in dinos.values()),
      'with wiki facts')
if '-v' in sys.argv:
    for n in ('Umbra', 'Qilin', 'Rex', 'X-Rex', 'Aberrant Spino', 'Zuffin', 'Argentavis', 'Drathorak'):
        print(n, dinos.get(n))
    for n in ('Heavy Auto Turret', 'Tek Generator', 'Alchemy Cannon', 'Advanced Rifle Bullet', 'Drake Claw', 'C4 Charge',
              'Stone Sky Platform', 'Sky Platform Generator', 'Tek Bunker', 'Gold Ingot', 'Gunpowder'):
        print(n, items.get(n))
    print('no quantity:', [n for n, i in items.items() if any(q is None for q, _ in i.get('ing', []))][:40])
    print({k: v[:2] for k, v in resources.items()})
