"""Offline checks with a fake Discord: python library/test_library.py"""
import io, json, os, re, sys, urllib.error

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from library import library as L

RATES = 'TamingSpeedMultiplier=4.5\nEggHatchSpeedMultiplier=4.0\nBabyMatureSpeedMultiplier=4.0\nMatingIntervalMultiplier=0.5\n'
fetch = lambda url: RATES


class Fake:
    def __init__(self):
        self.n, self.threads, self.msgs, self.tags, self.calls, self.fail = 1000, {}, {}, {}, [], []

    def __call__(self, method, path, body=None):
        self.calls.append((method, path))
        if self.fail:
            code, data = self.fail.pop()
            raise urllib.error.HTTPError(path, code, 'x', {}, io.BytesIO(data))
        self.n += 1
        nid = str(self.n)
        if path.endswith('/threads/active'):
            return {'threads': [{'id': i, 'name': t['name'], 'parent_id': t['parent']} for i, t in self.threads.items()]}
        if '/threads/archived' in path:
            return {'threads': []}
        m = re.fullmatch(r'/channels/(\d+)/threads', path)
        if m:
            assert 1 <= len(body['name']) <= 100 and len(body['applied_tags']) <= 5, body['name']
            assert 0 < len(body['message']['content']) <= 2000, (body['name'], len(body['message']['content']))
            known = {t['id'] for t in self.tags[m[1]]}
            assert set(body['applied_tags']) <= known
            self.threads[nid] = {'name': body['name'], 'parent': m[1]}
            return {'id': nid}
        m = re.fullmatch(r'/channels/(\d+)/messages(?:/(\d+))?(\?.*)?', path)
        if m:
            if method == 'POST':
                assert 0 < len(body['content']) <= 2000, len(body['content'])
                self.msgs[nid] = {'id': nid, 'channel': m[1], 'content': body['content'], 'author': {'bot': True}}
                return self.msgs[nid]
            if m[2]:
                if m[2] not in self.msgs:
                    raise urllib.error.HTTPError(path, 404, 'gone', {}, io.BytesIO(b''))
                if method == 'PATCH':
                    self.msgs[m[2]]['content'] = body['content']
                return self.msgs[m[2]]
            after = re.search(r'after=(\d+)', path)
            got = [x for x in self.msgs.values() if x['channel'] == m[1] and (not after or int(x['id']) > int(after[1]))]
            return sorted(got, key=lambda x: -int(x['id']))[:1 if re.search(r'limit=1(?!\d)', path) and not after else 50]
        m = re.fullmatch(r'/channels/(\d+)', path)
        if m and method == 'GET':
            return {'guild_id': '1', 'available_tags': self.tags.get(m[1], [])}
        if m and body and 'available_tags' in body:
            assert len(body['available_tags']) <= 20 and all(len(t['name']) <= 20 for t in body['available_tags'])
            self.tags[m[1]] = [{**t, 'id': t.get('id') or f'{m[1]}{i}'} for i, t in enumerate(body['available_tags'])]
            return {'available_tags': self.tags[m[1]]}
        return None

    def say(self, ch, text):
        self.n += 1
        self.msgs[str(self.n)] = {'id': str(self.n), 'channel': ch, 'content': text, 'author': {'username': 'someone'}}


# every post goes up once, and a lost state file does not cause duplicates
api, st = Fake(), {}
posted = []
while (k := L.post_next(st, api, now=1e9)):
    posted.append(k)
total = len(L.POSTS['forum']) + len(L.POSTS['messages'])
assert len(posted) == len(set(posted)) == total, (len(posted), total)
titles = [t['name'] for t in api.threads.values()]
assert len(titles) == len(set(titles)) == len(L.POSTS['forum'])
in_threads = lambda: sum(m['channel'] in api.threads for m in api.msgs.values())
before = in_threads()
assert before == sum('thread' in p for p in L.POSTS['messages']) > 0
L._existing.clear(); L._thread_text.clear()
st2 = {}
while L.post_next(st2, api, now=1e9):
    pass
assert len(api.threads) == len(L.POSTS['forum']), 'duplicates after losing state'
assert in_threads() == before, 'archive messages duplicated after losing state'
assert not re.search(r'grass\.enable|setnearclipplane|foliage\.loddistance|discord(\.gg|\.com|app)', json.dumps(L.POSTS), re.I)
print('posting ok:', total, 'entries')

# rate limit: wait, then carry on
L._existing.clear(); api, st = Fake(), {}
api.fail = [(429, b'{"retry_after": 30}')]
assert L.post_next(st, api, now=1000) is None and L.post_next(st, api, now=1010) is None and not api.threads
assert L.post_next(st, api, now=1040)
print('rate limit ok')

# every creature, item, resource and cave gives a valid answer
R = lambda t, s=None, a=None: L.reply_to(s if s is not None else {}, t, a or Fake(), fetch)
for cmd, names in (('!dino', L.MAP['dinos']), ('!resource', L.MAP['resources']), ('!cave', L.MAP['caves']), ('!item', L.ITEMS)):
    longest = 0
    for n in names:
        a = R(f'{cmd} {n}')
        assert a and len(a) <= 2000 and 'None' not in a, (cmd, n, a)
        longest = max(longest, len(a))
    print(cmd, len(names), 'answers, longest', longest)
assert '23h 9m' in R('!breed umbra') and '1h 15m' in R('!breed umbra')  # 333333 s / 4 and 17999 s / 4
assert '2,000 × Electronics' in R('!item heavy turret 10') and '4,000 × Metal Ingot' in R('!item heavies 10')
assert '5 × Metal Ingot' in R('!item arb 10')  # one craft makes two bullets
assert 'Elder Tree Wilds' in R('!dino qilin 150') and 'dododex.com/taming/qilin' in R('!dino qilin 150')
assert 'no ASA data' in R('!dino Vitryon') and 'No Dragontopia creature' in R('!dino zzzz')
assert R('hello') is None and R('!salt 1') is None and R('!add 1234') is None  # tracker commands stay private

# spots live only in the Discord message
api, st = Fake(), {}
S = lambda t: L.reply_to(st, t, api, fetch)
assert 'Saved' in S('!spot add rat hole 49.8 50.2 two entrances') and 'Saved' in S('!spot add base 10, 20')
assert 'already' in S('!spot add Base 1 2') and 'rat hole** 49.8, 50.2 · two entrances' in S('!spot list')
assert '49.8' not in json.dumps(st) and 'rat' not in json.dumps(st)
assert 'Removed' in S('!spot remove rat hole') and 'rat hole' not in S('!spot list') and 'base' in S('!spot list')
assert 'Usage' in S('!spot add nowhere') and 'No spot' in S('!spot remove nothing')
api.msgs.clear()
assert 'No spots' in S('!spot list')
print('spots ok')

# reading the channels: old messages ignored, new ones answered once, bots ignored
api, st = Fake(), {}
api.say(L.DINO_CHANNEL, '!dino umbra')
L.read_channels(st, api, fetch)
assert len(api.msgs) == 1
api.say(L.DINO_CHANNEL, '!dino umbra'); api.say(L.ITEM_CHANNEL, 'just talking')
L.read_channels(st, api, fetch); L.read_channels(st, api, fetch)
assert sum(m['author'].get('bot', False) for m in api.msgs.values()) == 1
print('channels ok')

if '-v' in sys.argv:
    for t in ('!dino umbra', '!dino vitryon', '!breed argentavis', '!resource metal', '!item heavy turret 10', '!item tek bunker',
              '!near 49.8 50.2', '!cave alchemy mines', '!item turret', '!rates'):
        print(f'\n>>> {t}\n{R(t)}')
    for p in [L.POSTS['forum'][i] for i in (0, 40, -1)] + L.POSTS['messages']:
        print('\n###', p.get('title', p['key']), p.get('tags')); print(p['text'])
print('ALL OK')
