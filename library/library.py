"""ARK library: fills the build-templates and ini-pvp forums and answers !dino / !resource / !item style commands.

The repo and its logs are public, so tribe coordinates (!spot) are only ever kept inside a Discord message,
never in state.json and never printed.
"""
import difflib, json, math, os, re, time, urllib.error

HERE = os.path.dirname(os.path.abspath(__file__))
FORUMS = {'builds': '1587137253967405077', 'ini': '1587137382233407548'}
DINO_CHANNEL = '1587137427133436036'
ITEM_CHANNEL = '1587137468392677518'
COMMAND_CHANNELS = (DINO_CHANNEL, ITEM_CHANNEL)
RATES_URL = 'https://cdn2.arkdedicated.com/asa/smalltribes_dynamicconfig.ini'
WIKI = 'https://ark.wiki.gg/wiki/'
SPOT_HEADER = '📌 **Tribe spots** (kept only in this channel)'
NO_EMBED, SILENT = 4, 4096


def load(name):
    with open(os.path.join(HERE, name), encoding='utf-8') as f:
        return json.load(f)


MAP = load('dragontopia.json')
ITEMS = load('items.json')
POSTS = load('posts.json')
DRAGONS = POSTS['dragons']


# ---------- helpers ----------

def norm(s):
    return re.sub(r'[^a-z0-9]', '', s.lower())


def lookup(query, names):
    """-> (best name or None, other suggestions)"""
    q = norm(query)
    if not q:
        return None, []
    by = {}
    for n in names:
        by.setdefault(norm(n), n)
    for form in (q, q + 's', q[:-1] if q.endswith('s') else q):
        if form in by:
            return by[form], []
    words = [w for w in re.split(r'[^a-z0-9]+', query.lower()) if w]
    hits = sorted((n for n in names if all(w in n.lower() for w in words)), key=lambda n: (len(n), n))
    if len(hits) == 1:
        return hits[0], []
    if hits:
        return None, hits[:8]
    return None, [by[c] for c in difflib.get_close_matches(q, by, n=5, cutoff=0.7)]


def nearest_tower(lat, lon):
    t = min(MAP['towers'], key=lambda t: math.hypot(t[0] - lat, t[1] - lon))
    return t, math.hypot(t[0] - lat, t[1] - lon)


def place(lat, lon):
    t, _ = nearest_tower(lat, lon)
    return f'**{lat:.1f}, {lon:.1f}** · {t[2]} (watchtower {t[0]:.1f}, {t[1]:.1f})'


def hours(secs):
    h, m = divmod(round(secs / 60), 60)
    return f'{h // 24}d {h % 24}h' if h >= 48 else (f'{h}h {m}m' if h else f'{m}m')


def wiki_link(name):
    return '<' + WIKI + name.replace(' ', '_').replace('(', '%28').replace(')', '%29') + '>'


def dododex(name):
    base = re.sub(r'^(Aberrant |X-|Alpha )', '', name)
    return f'<https://www.dododex.com/taming/{norm(base)}>'


def fmt_num(n):
    return f'{int(n):,}' if float(n).is_integer() else f'{n:g}'


def miss(kind, query, others):
    return (f'No {kind} called `{query[:60]}`.' + (' Did you mean: ' + ', '.join(f'`{o}`' for o in others) if others else '')
            + f'\nNo data here? Check <{WIKI}Special:Search>')


# ---------- live official rates ----------

_rates = {'at': 0, 'data': None}


def rates(fetch):
    """The rates file Small Tribes servers load, or None if it can't be read right now."""
    if time.time() - _rates['at'] > 1800:
        _rates['at'] = time.time()
        try:
            _rates['data'] = {k.strip(): float(v) for k, v in re.findall(r'^(\w+)=([\d.]+)\s*$', fetch(RATES_URL), re.M)}
        except Exception as e:
            print(f'[library] rates: {type(e).__name__}')
            _rates['data'] = None
    return _rates['data']


def rates_reply(fetch):
    r = rates(fetch)
    if not r:
        return f'Could not read the official rates right now. File: <{RATES_URL}>'
    show = [('TamingSpeedMultiplier', 'Taming'), ('HarvestAmountMultiplier', 'Harvest'), ('XPMultiplier', 'XP'),
            ('EggHatchSpeedMultiplier', 'Egg hatch'), ('BabyMatureSpeedMultiplier', 'Baby growth'),
            ('BabyImprintAmountMultiplier', 'Imprint amount'), ('MatingIntervalMultiplier', 'Mating wait (lower = faster)'),
            ('BabyCuddleIntervalMultiplier', 'Cuddle wait (lower = faster)')]
    return ('📈 **Official Small Tribes rates right now**\n'
            + '\n'.join(f'• {label}: **{r[k]:g}x**' for k, label in show if k in r) + f'\nSource: <{RATES_URL}>')


# ---------- commands ----------

def breed_lines(d, fetch):
    b = d.get('breed_s')
    if not b:
        return ['🥚 Breeding times: no ASA data in our source, use the Dododex link']
    r = rates(fetch)
    hatch, grow, wait = (r or {}).get('EggHatchSpeedMultiplier'), (r or {}).get('BabyMatureSpeedMultiplier'), \
        (r or {}).get('MatingIntervalMultiplier')
    if not (hatch and grow and wait):
        hatch = grow = wait = 1
    out = ['🥚 **Breeding** ' + (f'at today\'s Small Tribes rates ({hatch:g}x hatch, {grow:g}x growth)' if r
                                else 'at 1x (could not read live rates)')]
    if b.get('incubationTime'):
        out.append(f'• Egg: {hours(b["incubationTime"] / hatch)}, keep it {b["eggTempMin"]:g} to {b["eggTempMax"]:g} °C')
    elif b.get('gestationTime'):
        out.append(f'• Gestation: {hours(b["gestationTime"] / hatch)}')
    if b.get('maturationTime'):
        m = b['maturationTime'] / grow
        out.append(f'• Baby stage (hand feed): {hours(m / 10)} · full grown: {hours(m)}')
    if b.get('matingCooldownMin'):
        out.append(f'• Mate again after {hours(b["matingCooldownMin"] * wait)} to {hours(b["matingCooldownMax"] * wait)}')
    return out


def dino_reply(query, fetch, breed_only=False):
    query = re.sub(r'\s+\d+$', '', query.strip())  # "!dino umbra 150" works too, the level only matters on Dododex
    alias = {'giga': 'Giganotosaurus', 'anky': 'Ankylosaurus', 'argy': 'Argentavis', 'theri': 'Therizinosaur', 'trike': 'Triceratops',
             'ptera': 'Pteranodon', 'bronto': 'Brontosaurus', 'stego': 'Stegosaurus', 'carcha': 'Carcharodontosaurus',
             'rhynio': 'Rhyniognatha', 'managarm': 'Managarmr', 'rex': 'X-Rex', 'yuty': 'X-Yutyrannus'}
    query = alias.get(norm(query), query)
    name, others = lookup(query, MAP['dinos'])
    if not name:
        return miss('Dragontopia creature', query, others) + '\nTaming numbers for anything else: <https://www.dododex.com>'
    d = MAP['dinos'][name]
    out = [f'🦖 **{name}**' + ''.join(f' · {d[k]}' for k in ('diet', 'temper') if d.get(k))]
    if not breed_only:
        if name in DRAGONS:
            out.append(f'**How to tame:** {DRAGONS[name]["tame"]}')
            if DRAGONS[name].get('pvp'):
                out.append(f'**PvP:** {DRAGONS[name]["pvp"]}')
        fav = [d[k] for k in ('food', 'kibble') if d.get(k)]
        if fav:
            out.append('**Favourite food (wiki):** ' + ', '.join(fav))
        if d.get('at'):
            out.append(f'📍 **Where on Dragontopia:** {", ".join(d["isl"])}')
            out += [f'• {place(*p)}' for p in d['at'][:4]]
        else:
            out.append('📍 No wild spawn on the Dragontopia map data')
    out += breed_lines(d, fetch)
    out.append(f'🧮 Food, tranqs and tame time for your level: {dododex(name)}')
    if d.get('wiki'):
        out.append(f'📖 {wiki_link(d["wiki"])}')
    return '\n'.join(out)


RES_ALIAS = {'pearls': 'Silica Pearls', 'pearl': 'Silica Pearls', 'poly': 'Organic Polymer', 'polymer': 'Organic Polymer',
             'elementcrystal': 'Element Alchemy Crystal', 'sap': 'Red Sap', 'blackpearl': 'Black Pearls', 'metalrich': 'Rich Metal',
             'gem': 'Red Gem', 'gems': 'Red Gem', 'obby': 'Obsidian', 'volcanicalchemycrystal': 'Volcano Alchemy Crystal',
             'glacialalchemycrystal': 'Glacier Alchemy Crystal', 'icealchemycrystal': 'Glacier Alchemy Crystal'}


def resource_reply(query):
    if not query:
        return '⛏️ **Resources I know on Dragontopia:** ' + ', '.join(sorted(MAP['resources'])) + '\nUse `!resource metal`'
    if norm(query) in ('gold', 'goldore'):
        return ('⛏️ **Gold Ore**: found on the drifting Golden Isles, so there are no fixed coordinates.\n'
                f'📖 {wiki_link("Gold Ore")}')
    name = RES_ALIAS.get(norm(query))
    others = []
    if not name:
        name, others = lookup(query, MAP['resources'])
    if not name:
        return miss('Dragontopia resource', query, others)
    out = [f'⛏️ **{name}** on Dragontopia (lat, lon), biggest spots first']
    out += [f'{i}. {place(p[0], p[1])} · {p[2]} nodes' for i, p in enumerate(MAP['resources'][name][:8], 1)]
    if any(nearest_tower(p[0], p[1])[0][2] == 'Elemental Sanctum' for p in MAP['resources'][name][:8]):
        out.append('⚠️ Elemental Sanctum spots are only safe to reach while the Ele biome is open')
    out.append(f'Live map: {wiki_link("Resource Map/Dragontopia")}')
    return '\n'.join(out)


def coords(text):
    m = re.search(r'(\d{1,3}(?:\.\d+)?)\s*[, ]\s*(\d{1,3}(?:\.\d+)?)', text)
    if m and float(m[1]) <= 100 and float(m[2]) <= 100:
        return float(m[1]), float(m[2]), m
    return None


def near_reply(text):
    c = coords(text)
    if not c:
        return 'Usage: `!near 49.8 50.2` (lat, then lon)'
    lat, lon, _ = c
    out = [f'🧭 **Around {lat:g}, {lon:g}**']
    t, dist = nearest_tower(lat, lon)
    out.append(f'• Watchtower: {t[0]:.1f}, {t[1]:.1f} · {t[2]} ({dist:.1f} away)')
    cave = min(((math.hypot(p[0] - lat, p[1] - lon), n, p) for n, ps in MAP['caves'].items() for p in ps))
    out.append(f'• Cave: {cave[1]} at {cave[2][0]:.1f}, {cave[2][1]:.1f} ({cave[0]:.1f} away)')
    near = sorted((min((math.hypot(p[0] - lat, p[1] - lon), p) for p in ps), n) for n, ps in MAP['resources'].items())
    out += [f'• {n}: {p[0]:.1f}, {p[1]:.1f} ({d:.1f} away)' for (d, p), n in near[:7]]
    out.append('Distances are in map coordinates. Only the bigger node groups are listed.')
    return '\n'.join(out)


def cave_reply(query):
    if not query:
        return ('🕳️ **Dragontopia caves**: ' + ', '.join(sorted(MAP['caves'])) + '\nUse `!cave alchemy mines`. '
                'Whether you can build in a cave, and its damage bonus, is not in the data: check in game.')
    name, others = lookup(query, MAP['caves'])
    if not name:
        return miss('Dragontopia cave', query, others)
    ps = MAP['caves'][name]
    return (f'🕳️ **{name}** · {len(ps)} entrance{"s" if len(ps) != 1 else ""} on the map (lat, lon)\n'
            + '\n'.join(f'• {place(*p)}' for p in ps[:10]) + (f'\n…and {len(ps) - 10} more' if len(ps) > 10 else '')
            + f'\n📖 {wiki_link("Explorer Map/Dragontopia")}')


def item_reply(query):
    m = re.search(r'\s+x?(\d{1,5})$', query)
    qty = int(m[1]) if m else 1
    query = query[:m.start()] if m else query
    alias = {'c4': 'C4 Charge', 'arb': 'Advanced Rifle Bullet', 'heavy': 'Heavy Auto Turret', 'heavies': 'Heavy Auto Turret',
             'heavyturret': 'Heavy Auto Turret', 'tekgen': 'Tek Generator', 'gp': 'Gunpowder', 'poly': 'Polymer',
             'cp': 'Cementing Paste', 'paste': 'Cementing Paste', 'fab': 'Fabricator', 'rpg': 'Rocket Launcher', 'tekturret': 'Tek Turret'}
    query = alias.get(norm(query), query)
    name, others = lookup(query, ITEMS)
    if not name:
        return miss('item', query, others)
    it = ITEMS[name]
    out = [f'🧰 **{name}**' + (f' · {it["type"]}' if it.get('type') else '') + (f' · {it["dlc"]}' if it.get('dlc') else '')]
    if it.get('ing'):
        makes = it.get('makes') or 1
        crafts = math.ceil(max(qty, 1) / makes)
        out.append(f'**Materials for {fmt_num(crafts * makes)}:**')
        out += [f'• {fmt_num(q * crafts) if q is not None else "?"} × {n}' for q, n in it['ing']]
        if it.get('at'):
            out.append('**Made in:** ' + ', '.join(it['at']))
        need = ([f'level {it["lvl"]:g}'] if it.get('lvl') else []) + ([f'{it["ep"]:g} engram points'] if it.get('ep') else [])
        if need:
            out.append('**Unlock:** ' + ', '.join(need))
    else:
        out.append('No recipe on the wiki page (found, dropped or not filled in yet).')
    for k, label in (('ammo', 'Ammo'), ('fuel', 'Fuel')):
        if it.get(k):
            out.append(f'**{label}:** {it[k]}')
    if it.get('wt') is not None:
        out.append(f'**Weight:** {it["wt"]:g}' + (f' · stacks to {it["stack"]:g}' if it.get('stack') else ''))
    known = [n for n in MAP['resources'] if norm(n) == norm(name)]
    if known:
        out.append(f'📍 Where to farm it: `!resource {known[0].lower()}`')
    out.append(f'📖 {wiki_link(name)} · wiki numbers, some come from the older game: check in game before a big craft')
    return '\n'.join(out)


HELP = ('**Dragontopia finder**\n'
        '`!dino umbra` where it spawns, how to tame it, breeding times, Dododex link\n'
        '`!breed argentavis` just the breeding times at today\'s official rates · `!rates` those rates\n'
        '`!resource metal` best farm spots · `!resource` everything I know\n'
        '`!near 49.8 50.2` closest watchtower, cave and resources to a spot\n'
        '`!cave alchemy mines` entrances · `!cave` all caves\n'
        '`!item heavy turret 10` materials for 10, where it is made, level\n'
        '`!spot add rathole 49.8 50.2 two entrances` save a tribe spot · `!spot list` · `!spot remove rathole`')


# ---------- tribe spots: stored in a pinned Discord message only ----------

def spot_command(state, text, api):
    """Returns the reply. Never print or store the spot itself anywhere else."""
    lib = state.setdefault('library', {})
    parts = text.split(None, 1)
    what = parts[0].lower() if parts else 'list'
    rest = parts[1].strip() if len(parts) > 1 else ''
    msg, lines = None, []
    if lib.get('spots'):
        try:
            msg = api('GET', f'/channels/{ITEM_CHANNEL}/messages/{lib["spots"]}')
            lines = msg['content'].split('\n')[1:]
        except urllib.error.HTTPError as e:
            if e.code != 404:
                raise
            lib.pop('spots')  # someone deleted the list
    if what == 'list':
        return (SPOT_HEADER + '\n' + '\n'.join(lines)) if lines else 'No spots saved yet. `!spot add rathole 49.8 50.2 two entrances`'
    key = lambda line: norm(re.match(r'• \*\*(.*?)\*\*', line)[1]) if line.startswith('• **') else ''
    if what == 'add':
        c = coords(rest)
        name = rest[:c[2].start()].strip(' ,:-') if c else ''
        if not name:
            return 'Usage: `!spot add rathole 49.8 50.2 two entrances` (name, lat, lon, note)'
        name = re.sub(r'[*`\n]', '', name)[:40]
        note = re.sub(r'[*`\n]', ' ', rest[c[2].end():]).strip(' ,:-')[:100]
        if not norm(name):
            return 'Give the spot a name with letters or numbers.'
        if any(key(x) == norm(name) for x in lines):
            return f'There is already a spot called **{name}**. Remove it first or use another name.'
        lines.append(f'• **{name}** {c[0]:g}, {c[1]:g}' + (f' · {note}' if note else ''))
        done = f'📌 Saved **{name}**.'
    elif what in ('remove', 'delete'):
        left = [x for x in lines if key(x) != norm(rest)]
        if not rest or len(left) == len(lines):
            return 'No spot with that name. `!spot list` shows them.'
        lines, done = left, '🗑️ Removed.'
    else:
        return 'Use `!spot add`, `!spot list` or `!spot remove`.'
    content = '\n'.join([SPOT_HEADER] + lines)
    if len(content) > 2000:
        return 'The spot list is full (Discord allows 2000 characters). Remove an old one first.'
    body = {'content': content, 'allowed_mentions': {'parse': []}}
    if msg:
        api('PATCH', f'/channels/{ITEM_CHANNEL}/messages/{msg["id"]}', body)
    else:
        lib['spots'] = api('POST', f'/channels/{ITEM_CHANNEL}/messages', body)['id']
        try:
            api('PUT', f'/channels/{ITEM_CHANNEL}/messages/pins/{lib["spots"]}')
        except urllib.error.HTTPError as e:
            print(f'[library] could not pin the spot list: HTTP {e.code}')
    return done


def reply_to(state, text, api, fetch):
    """The answer to a library command, or None if it isn't one."""
    parts = text.strip().split(None, 1)
    if not parts or not parts[0].startswith('!'):
        return None
    cmd, rest = parts[0].lower(), parts[1].strip() if len(parts) > 1 else ''
    if cmd in ('!dino', '!tame', '!ko'):
        return dino_reply(rest, fetch) if rest else 'Usage: `!dino umbra`'
    if cmd == '!breed':
        return dino_reply(rest, fetch, breed_only=True) if rest else 'Usage: `!breed argentavis`'
    if cmd == '!rates':
        return rates_reply(fetch)
    if cmd in ('!resource', '!res', '!farm'):
        return resource_reply(rest)
    if cmd in ('!item', '!craft'):
        return item_reply(rest) if rest else 'Usage: `!item heavy turret 10`'
    if cmd in ('!near', '!map'):
        return near_reply(rest)
    if cmd in ('!cave', '!caves'):
        return cave_reply(rest)
    if cmd in ('!spot', '!spots'):
        return spot_command(state, rest, api)
    if cmd == '!help':
        return HELP
    return None


def read_channels(state, api, fetch):
    lib = state.setdefault('library', {})
    seen = lib.setdefault('seen', {})
    for ch in COMMAND_CHANNELS:
        path = f'/channels/{ch}/messages'
        if ch not in seen:  # first run: don't answer old messages
            msgs = api('GET', path + '?limit=1')
            seen[ch] = msgs[0]['id'] if msgs else '1'
            continue
        for m in sorted(api('GET', f'{path}?after={seen[ch]}&limit=50'), key=lambda m: int(m['id'])):
            seen[ch] = m['id']
            if m.get('webhook_id') or m.get('author', {}).get('bot'):
                continue
            answer = reply_to(state, m.get('content', ''), api, fetch)
            if answer:
                api('POST', path, {'content': answer[:2000], 'flags': NO_EMBED, 'allowed_mentions': {'parse': []}})


# ---------- filling the forums and guide messages ----------

def forum_tags(state, forum, api):
    """Make sure every tag exists on the forum (added to what is there, nothing removed). -> {name: id}"""
    lib = state.setdefault('library', {})
    wanted = POSTS['tags'][forum]
    have = lib.setdefault('tags', {}).get(forum, {})
    if set(wanted) <= set(have):
        return have
    path = f'/channels/{FORUMS[forum]}'
    tags = api('GET', path).get('available_tags', [])
    new = [{'name': n} for n in wanted if n not in {t['name'] for t in tags}]
    if new:
        tags = api('PATCH', path, {'available_tags': tags + new})['available_tags']
    lib['tags'][forum] = {t['name']: t['id'] for t in tags}
    return lib['tags'][forum]


_existing = {}
_thread_text = {}


def existing_threads(forum, api):
    """Titles already in the forum, so a lost state file can never cause duplicates."""
    if forum not in _existing:
        cid = FORUMS[forum]
        guild = api('GET', f'/channels/{cid}')['guild_id']
        found = [t for t in api('GET', f'/guilds/{guild}/threads/active')['threads'] if t.get('parent_id') == cid]
        found += api('GET', f'/channels/{cid}/threads/archived/public?limit=100')['threads']
        _existing[forum] = {t['name']: t['id'] for t in found}
    return _existing[forum]


_wait = {'until': 0}


def post_next(state, api, now=None):
    """Posts at most one missing entry per call. Returns its key, or None when everything is up."""
    now = now or time.time()
    if now < _wait['until']:
        return None
    done = state.setdefault('library', {}).setdefault('posts', {})
    try:
        for p in POSTS['forum']:
            if p['key'] in done:
                continue
            tags = forum_tags(state, p['forum'], api)
            tid = existing_threads(p['forum'], api).get(p['title'])
            if not tid:
                t = api('POST', f'/channels/{FORUMS[p["forum"]]}/threads', {
                    'name': p['title'], 'auto_archive_duration': 10080, 'applied_tags': [tags[x] for x in p['tags']],
                    'message': {'content': p['text'], 'allowed_mentions': {'parse': []},
                                'flags': SILENT | (0 if p.get('embed') else NO_EMBED)}})
                tid = t['id']
                _existing[p['forum']][p['title']] = tid
            done[p['key']] = tid
            for emoji in p.get('react', []):
                api('PUT', f'/channels/{tid}/messages/{tid}/reactions/{emoji}/@me')
            if p.get('pin'):
                api('PATCH', f'/channels/{tid}', {'flags': 2})
            return p['key']
        for p in POSTS['messages']:
            if p['key'] in done:
                continue
            if p.get('thread'):
                cid = done[p['thread']]
                if cid not in _thread_text:  # already there after a lost state file?
                    _thread_text[cid] = {x['content'].split('\n')[0]: x['id'] for x in api('GET', f'/channels/{cid}/messages?limit=100')}
                there = _thread_text[cid].get(p['text'].split('\n')[0])
                if there:
                    done[p['key']] = there
                    return p['key']
            else:
                cid = {'dino': DINO_CHANNEL, 'item': ITEM_CHANNEL}[p['channel']]
            m = api('POST', f'/channels/{cid}/messages', {'content': p['text'], 'flags': SILENT | NO_EMBED,
                                                          'allowed_mentions': {'parse': []}})
            done[p['key']] = m['id']
            if p.get('pin'):
                api('PUT', f'/channels/{cid}/messages/pins/{m["id"]}')
            return p['key']
    except urllib.error.HTTPError as e:
        if e.code != 429:
            raise
        try:
            wait = float(json.loads(e.read())['retry_after'])
        except Exception:
            wait = 60
        _wait['until'] = now + wait + 1
        print(f'[library] Discord asked to slow down, waiting {wait:.0f}s')
    return None
