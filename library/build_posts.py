"""Writes posts.json: every forum post and guide message the bot puts up. Edit the lists here, then run it.
Links only: no template files, videos or guide text are copied."""
import json, os

T = 'https://wikily.gg/ark-survival-ascended/building-templates/templates/'
YT = 'https://www.youtube.com/watch?v='
CAP, FLOAT = 'Over cap', 'Check rules'

# id | name | creator | structures | likes | what it is / note | extra tags
TEMPLATES = {
    'Turret Tower': '''1809|merry chistmas 13x13 (updated)|SmarftmagPizza|1.9k|53|Most-liked tower on the list
884|Torreon Anti-Meta 23x23|Rechstark|3.4k|42|Made to counter Dreadnoughtus with Meks. Comes in 5 parts, over 2,000 structures
1285|UNDER WATER META BOTTOM|P1AGUETV|1.7k|35|Underwater floating bottom section|Water,Check rules
1092|kak new meta tower|P1AGUETV|1.5k|26|Outer walls are taken down again after building
1351|Small Tower|Jagui89|107|19|Tek gen, teleporter and turrets, listed as good for 6 people|Starter
1609|Merry Christmas 13x13|SmarftmagPizza|1.6k|17|Earlier version of 1809
1286|UW TURRET BOX|P1AGUETV|446|15|Underwater box with oxygen pockets|Water
1662|Skelly 11.3 UPDATED|SmarftmagPizza|1.2k|14|Skeleton tower, add-ons are in 1661
1201|100 turret 11x11|P1AGUETV|1.5k|14|100 turrets with a generator vault drop
2122|terrnader tower 16x16|the munk|2.8k|11|100 turrets, with roof and vault parts
357|Turret Tower v2|Rikimaru|264|11|Compact, full parts list on the page|Starter
265|CAJA DE TORRETAS|Oscaarojeda_|1.8k|11|Turret box, you place the turrets yourself
1492|13x13 old version|SmarftmagPizza|964|8|All-in-one, no roof
818|Turret Tower|ItsA_Envy|2.1k|7|Basic tower, no anti-stego roof
1661|Skeleton tower add-ons|SmarftmagPizza|16|6|Extra pieces, use with 1662
2719|Vault roof layer 15x15|SmarftmagPizza|285|5|Roof add-on
343|Simple Turret Tower|Rikimaru|175|4|94 heavies and 4 teslas, cheap|Starter
376|16x16 Skelly Build|T E K|3.1k|4|Some steps have to be done by hand''',
    'FOB': '''384|HYDRA 1x1 FOB push tower|HYDRA GERMANY|66|36|Tiny push tower that snaps onto structures. Best one to test importing with|Starter
1088|1x1 underwater FOB / floating tower|P1AGUETV|139|23|Underwater or floating|Water,Check rules
338|FOB|Hopper Plays|103|17|Small and cheap|Starter
893|Fob 1x1 2.0|Raspuuuu|104|16|Small 1x1
383|HYDRA 6x6 FOB|HYDRA GERMANY|478|15|Bigger version from the maker of 384
1844|Small PvP TEK Fob|prefgothgirls|652|15|Forcefield at 3.4 range, optional bear traps
1198|HYDRA 6x6 FOB with turrets (fixed)|P1AGUETV|489|11|Version of 383 with turrets
1186|Small Teleporter FOB|P1AGUETV|207|11|Protects a teleporter and generator
2600|cs fob w spam|the munk|852|10|FOB with spam around it
551|[OFFICIAL] Simple Fob|Kxrse|176|8|Heavies only, 6 bunk beds
967|1x1 Fob 4.0|Raspuuuu|279|7|40 tek and 30 heavy turrets, 176 element
1087|116 Turret OP 2x2 Fob|P1AGUETV|348|6|116 turrets: more than the 100 cap, so some will not fire|Over cap
1330|[OfficialPvP] TekRoofFob|NegiLeek|299|5|Tek roof FOB
1185|Large Teleporter FOB|P1AGUETV|441|5|Bigger version of 1186
1697|Small FOB|Lurkbold|37|5|Emergency FOB|Starter
1306|[OfficialPvP] EasyRoofFob|NegiLeek|249|4|Cheaper roof FOB than 1330
1610|FOB 3x3|Mozart|312|4|3x3 FOB
2567|MEGA PUSH|Snatcher47 (by CALIBO)|180|3|Push FOB
2565|Full FOB with spam and pit|Snatcher47 (by CALIBO)|338|2|Has room for PvP dinos''',
    'Bunker': '''2518|Floating Warroom|nicorippe|827|22|Cryofridges, vaults and teleporters in a floating room|Check rules
382|HYDRA BUNKER BASE 1.0|HYDRA GERMANY|506|14|Bunker base
1946|TRIBE TOWER SHELL|SKILLED|453|2|Shell only, add your own turrets''',
    'Defense Parts': '''1687|ANTI TANK SPAM|SmarftmagPizza|29|46|Straight, 90 and 45 degree pieces
1475|Vaultdrop for generators|SmarftmagPizza|10|8|Protects your generator
2495|Vaulted Tek Gen|prefgothgirls|8|5|Tek generator protected by vaults
337|Vault Drop OP|Hopper Plays|14|5|Vault drop''',
    'Raid Dino': '''2282|BUILD QUETZAL 2026|Hopper Plays|40|12|Quetzal platform, last ramp is placed by hand
1482|Modular Ling Ling raid pack|SmarftmagPizza|144|11|Raid dino pack in pieces
2542|Multiple Paracer builds|Hasuna|99|10|2 foot and 2 back builds
456|RACER PUSH 2|Hopper Plays|33|9|Push build
2119|TH_RACER_LEGIT|ThanatosGaming|27|7|Low cost
2118|TH_LEGIT_QUETZAL_V2|ThanatosGaming|36|6|Low cost Quetzal
2312|TH_REP_PLESIO|ThanatosGaming|133|3|Plesio build for water raids|Water''',
}

# id | title | creator | roughly when | note | tags
VIDEOS = '''268UIZu87-M|Dragontopia ratholes and hidden solo spots|ChrisTheCarnivore|Dec 2026|Small hidden spots on our map|Dragontopia,Rathole,Starter
cwmqsVEk_vI|Sky base with platform and generator|Teachers Game Too|Dec 2026|How the sky platform and its generator work|Dragontopia,Check rules
3y8041qlU28|Floating sky castle|BNASTYplays|Dec 2026|Big floating base on our map|Dragontopia,Check rules
kRpkV77FEB0|Solo Small Tribes rathole|monkay|Dec 2026|One player holding a rathole on Small Tribes|Rathole
1zCAkzpZ7oU|Double rathole on Small Tribes|NKEight|Sep 2026|Building in a double rathole|Rathole
oyNqweXxz9k|Top 3 Lost Colony ratholes with builds|Grind And Clap|Jan 2026|Not our map, but the builds carry over|Rathole
Kl5LYoqM0wQ|Rathole protected with a Tek Bunker|Le Monkey|Jun 2025|Protecting a rathole on Official Small Tribes|Rathole,Bunker
92ygNdsGmpA|Tek Bunker PvP base design|Frodo the Dodo|Feb 2026|Base built around the Tek Bunker|Bunker
_3wQZlC3WE8|PvP base setup tips|Chaos Bear Gaming|Mar 2026|Two PvP base layouts|Bunker
nGOMjaCEoGY|20+ turret tips|Frodo the Dodo|Mar 2026|Turret placement and settings|Turret Tower,Defense Parts
ZNRSjZm2VLM|How to build turret towers|Frodo the Dodo|May 2025|Tower types, door walls, turret ratios and the cap|Turret Tower
UTU-PUtwaQ4|How to build turret walls|Frodo the Dodo|Dec 2024|Turret wall basics. OLD: check if outdated|Defense Parts,Outdated?
KwdoVp1ztyk|Turret wall tutorial (Spanish)|RexDark|Feb 2026|Turret wall step by step, in Spanish|Defense Parts
OfpsVrN29VE|Small turret tower|ChrisTheCarnivore|Oct 2025|Small tower|Turret Tower,Starter
Rebu3J6k4uA|Small Tribes turret tower|Cruces ARK Survival|May 2024|Tower for small tribes. OLD: check if outdated|Turret Tower,Outdated?
iY6XYAG57oI|Mushroom cave defence (Ragnarok)|Grind And Clap|Aug 2025|Cave defence walls, not our map|Cave
ToieupqlrS0|Pack cave base|Camway Gaming|Jan 2024|Making a small cave strong. OLD: check if outdated|Cave,Outdated?
Iivjr13FvKo|FOB tips|SmarfmagPizza|Dec 2024|What a FOB is for, and 5 tips. OLD: check if outdated|FOB,Outdated?
kUe_C7eLnZA|Tiny hidden 3x3 base|Kviden|Nov 2023|First-days base. OLD: check if outdated|Starter,Outdated?
uU0f8LL-mNU|Compact 4x4 early base|Kviden|Dec 2023|Early game base. OLD: check if outdated|Starter,Outdated?
YLZ3ciHcy_A|Cliff platform starter base|Etholdir|Oct 2024|Not PvP specific. OLD: check if outdated|Starter,Outdated?'''

BUILD_TAGS = ['Importable', 'Video', 'Starter', 'Rathole', 'Cave', 'Turret Tower', 'FOB', 'Bunker', 'Defense Parts',
              'Raid Dino', 'Water', 'Dragontopia', 'Over cap', 'Check rules', 'Outdated?', 'Guide']
INI_TAGS = ['Max Visibility', 'Max FPS', 'Night', 'Underwater', 'Raid', 'Light', 'Reset', 'Console Safe', 'Check rules',
            'Tested', 'Broken', 'Community', 'Archive']
STEAM = 'https://steamcommunity.com/'
INIS = [
    ('404 main INI', 'Ours, minus see-through and tree/rock hiding', ['Max Visibility', 'Max FPS', 'Raid', 'Check rules'], '', '',
     'r.grass.DesityQualityLevel 0 | grass.sizeScale 0 | r.ShadowQuality 0 | r.Water.SingleLayer.OptimizedClear 0 | r.Lumen.Reflections.Allow 0 | r.EarlyZPass 0 | r.AOOverwriteSceneColor 0 | r.Lumen.Reflections.Contrast 0 | wp.Runtime.HLOD.ForceDisable 1 | r.Color.Grading 0 | r.MotionBlur.Amount 0 | r.Fog 0 | r.DistanceFieldShadowing 0 | r.LightCulling.Quality 0 | sg.FoliageQuality 0 | r.Water.SingleLayer.Reflection 0 | r.LightShaftQuality 0 | sg.TextureQuality 0 | r.BloomQuality 0 | r.Water.SingleLayer 0 | wp.Runtime.HLOD 0 | r.VolumetricFog 0 | r.SkylightIntensityMultiplier 3 | r.Shadow.CSM.MaxCascades 0 | r.Nanite.MaxPixelsPerEdge 3 | r.PostProcessing.DisableMaterials 1 | r.ContactShadows 0 | r.VolumetricCloud 0 | sg.GlobalIlluminationQuality 0 | ark.MaxActiveDestroyedMeshGeoCollectionCount 0 | r.SSR.Quality 1 | r.HFShadowQuality 0 | fx.niagara.emitter.maxgpubufferelements 0 | r.VT.EnableFeedback 0 | r.mipmaplodbias 0 | R.lumen.hardwareraytracing 0 | R.fidelityfx.fsr3.reactivemaskreflectionscale 0 | R.raytracing.reflections.directlighting 0 | r.MaxAnisotropy 1 | r.LensFlareQuality 0 | r.FidelityFX.FSR3.UseNativeDX12 1 | grass.densityscale 0 | r.depthoffieldquality 0 | r.materialqualitylevel 2 | r.lumen.screenprobegather.radiancecache.proberesolution 16 | r.vsync 0 | r.Shading.FurnaceTest.SampleCount 0 | r.SkyAtmosphere 1 | r.Tonemapper.Sharpen 3 | r.nanite.vsmmeshshaderrasterization 0 | r.dynamicglobalilluminationmethod 0 | r.Shadow.Virtual.Enable 0 | r.ScreenPercentage 100 | r.Streaming.PoolSize 1 | r.detailmode 0 | slate.contrast 2 | stat fps | gamma 2.8 | Slate.GlobalScrollAmount 50 | r.Lumen.DiffuseIndirect.Allow 1 | r.Lumen.ScreenProbeGather.ScreenTraces 0 | r.AOverwriteSceneColor 1 | fx.EnableNiagaraSpriteRendering 0 | r.MinRoughnessOverride 1 | grass.DisableDynamicShadows 1 | r.LightShafts 0 | FX.MaxCPUParticlesPerEmitter 1'),
    ('Max visibility', 'Our own mix for seeing players through grass, fog and shadow', ['Max Visibility', 'Raid'], '', '',
     'grass.sizeScale 0 | grass.densityScale 0 | sg.FoliageQuality 0 | r.Fog 0 | r.VolumetricFog 0 | r.VolumetricCloud 0 | r.LightShaftQuality 0 | r.BloomQuality 0 | r.ShadowQuality 0 | r.ContactShadows 0 | r.DistanceFieldShadowing 0 | r.Lumen.DiffuseIndirect.Allow 0 | r.Lumen.Reflections.Allow 0 | r.Water.SingleLayer.Reflection 0 | wp.Runtime.HLOD 0 | r.SkylightIntensityMultiplier 4 | gamma 3'),
    ('Tobalo PvP 2026', 'Newest PvP set we have, made for Small Tribes. Try this one first', ['Max Visibility', 'Raid'], 'Tobalo 84', YT + 'nnTjM1ctXZE',
     'stat fps | t.MaxFPS 0 | r.VolumetricCloud 0 | r.VolumetricFog 0 | r.BloomQuality 0 | r.LightShaftQuality 0 | grass.sizeScale 0 | r.ShadowQuality 0 | r.Lumen.DiffuseIndirect.Allow 0 | r.Lumen.Reflections.Allow 0 | r.Water.SingleLayer.Reflection 0 | wp.Runtime.HLOD.ForceDisable 1 | gamma 3 | r.Nanite.MaxPixelsPerEdge 5 | r.MipMapLODBias 1 | r.SkylightIntensityMultiplier 3 | r.Tonemapper.Sharpen 2 | grass.densityScale 0'),
    ('War Room visibility', 'Short 2026 set with sharper outlines', ['Max Visibility', 'Raid'], 'ASA WarRoom', 'https://asawarroom.com/guides/pvp-graphics-and-ini-optimization',
     'grass.sizeScale 0 | sg.FoliageQuality 0 | r.ShadowQuality 0 | r.Shadow.Virtual.Enable 0 | r.Fog 0 | r.VolumetricFog 0 | r.VolumetricCloud 0 | gamma 3 | r.Nanite.MaxPixelsPerEdge 3 | t.MaxFPS 0 | r.Tonemapper.Sharpen 2'),
    ('EPLOG PvP', '2024 PvP set, so check it still works', ['Max Visibility', 'Raid'], 'EPLOG', STEAM + 'sharedfiles/filedetails/?id=3168150479',
     'grass.sizeScale 0 | r.Fog 0 | r.VolumetricCloud 0 | r.ContactShadows 0 | r.Water.SingleLayer.Reflection 0 | sg.FoliageQuality 0 | r.Shadow.CSM.MaxCascades 0 | r.DistanceFieldShadowing 0 | r.Shadow.Virtual.Enable 0 | r.Lumen.DiffuseIndirect.Allow 0 | r.MaterialQualityLevel 1 | r.Lumen.Reflections.Allow 0 | wp.Runtime.HLOD 0 | r.Nanite.MaxPixelsPerEdge 4 | r.SkylightIntensityMultiplier 4 | gamma 2'),
    ('Max FPS', 'Our own mix for frames first, looks last', ['Max FPS', 'Raid'], '', '',
     't.MaxFPS 0 | r.VolumetricCloud 0 | r.VolumetricFog 0 | r.ShadowQuality 0 | r.Shadow.Virtual.Enable 0 | r.Shadow.CSM.MaxCascades 0 | r.DynamicGlobalIlluminationMethod 0 | r.Lumen.Reflections.Allow 0 | r.BloomQuality 0 | r.LightShaftQuality 0 | r.Nanite.MaxPixelsPerEdge 4 | grass.sizeScale 0'),
    ('Blends FPS', 'Written for PC and console. We left out one memory command that could cause stutter', ['Max FPS', 'Console Safe'], 'Blends Gaming', 'https://blendsgaming.com/news/ark-asa-console-commands-better-fps',
     'gamma 2 | r.VolumetricCloud 0 | r.VolumetricFog 0 | r.ShadowQuality 0 | grass.sizeScale 0 | r.Water.SingleLayer.Reflection 0 | r.BloomQuality 0 | r.DynamicGlobalIlluminationMethod 0 | r.Nanite.MaxPixelsPerEdge 4'),
    ('Night and caves', 'Our own mix for dark places. Turn gamma down again in daylight', ['Night'], '', '',
     'r.Fog 0 | r.VolumetricFog 0 | r.ShadowQuality 0 | r.ContactShadows 0 | r.SkylightIntensityMultiplier 4 | gamma 4'),
    ('Underwater', 'Our own mix for water fights', ['Underwater'], '', '',
     'r.Water.SingleLayer.Reflection 0 | r.Fog 0 | r.VolumetricFog 0 | r.LightShaftQuality 0 | r.BloomQuality 0 | gamma 3'),
    ('Deache clear water', 'Hides the water surface, so check the server rules first. 2023, may be outdated', ['Underwater', 'Check rules'], 'Deache', STEAM + 'sharedfiles/filedetails/?id=3065840019',
     'r.Nanite.MaxPixelsPerEdge 4 | r.DynamicGlobalIlluminationMethod 2 | r.VolumetricCloud 0 | r.ShadowQuality 0 | r.Water.SingleLayer.Reflection 0 | r.VolumetricFog 0 | r.Water.SingleLayer 0'),
    ('Light', 'Our own mix: only the heavy sky and light effects go', ['Light'], '', '',
     'r.VolumetricCloud 0 | r.VolumetricFog 0 | r.LightShaftQuality 0 | r.BloomQuality 0'),
    ('Steam community light', '2024. Change r.VSync 1 to r.VSync 0 for lower input lag', ['Light'], 'a Steam community post', STEAM + 'app/2399830/discussions/0/4411921001879959763',
     'r.VolumetricFog 0 | r.VolumetricCloud 0 | r.Shadow.CSM.MaxCascades 0 | r.BloomQuality 0 | r.Fog 0 | r.VSync 1 | r.Water.SingleLayer.Reflection 0 | grass.sizeScale 0'),
    ('Clear fog only', 'Just removes fog and clouds', ['Light'], 'a Steam community post', STEAM + 'app/2399830/discussions/0/3975051032846817455',
     'r.VolumetricCloud 0 | r.VolumetricFog 0 | r.Fog 0'),
    ('ARK Status lightest', 'Three commands, smallest visual change', ['Light', 'Max FPS'], 'ARK Status', 'https://arkstatus.com/settings-performance/',
     'r.Lumen.Reflections.Allow 0 | r.Shadow.CSM.MaxCascades 0 | r.VolumetricCloud 0'),
    ('No sky', 'Removes the sky. 2023, may be outdated', ['Light', 'Check rules'], 'Hallowed', YT + 'GZxUA6IZB1g',
     'r.VolumetricCloud 0 | r.SkyAtmosphere 0'),
]

DRAGON_SRC = 'https://gamesomg.com/ark-dragontopia-dragons/'
DRAGONS = {
    'Zuffin': ('Drop raw meat near it, let it eat, pick it up, then pass its flying, egg and throwing trials, feeding after each one.', 'Shoulder pet: steals eggs, shields you, can be thrown. Not rideable.'),
    'Qilin': ('Walk up with Rockarrots on your hotbar and mount it. Fly through the wind rings, land, run, then feed it a Rockarrot.', 'Very fast on land and cloud.'),
    'Silvanor': ('Light a watchtower, craft its offering, knock it out and use the offering, then finish its root trials on its back.', 'Roots drain enemies, heals allies.'),
    'Vitryon': ('Light a watchtower, craft its offering, knock it out and use the offering, then finish its crystal trials on its back.', 'Homing lightning that stuns.'),
    'Nanuqo': ('Light a watchtower, craft its offering, knock it out and use the offering, then finish its freezing trials on its back.', 'Freezes targets, then shatters them with a bite.'),
    'Pyraxus': ('Light the watchtowers, craft its offering, knock it out and use the offering, then finish its fire trials on its back. Guides disagree on whether you need one tower or five.', 'Spreads fire over groups.'),
    'Khoron': ('Knock out one head, grab it with the Drake Claw within about 20 seconds, clear its trial, then repeat for the other head.', 'One head petrifies, the other poisons.'),
    'Xeranox': ('Feed it tames you can afford to lose until its bar is full, grab it with the Drake Claw, then kill the marked targets within 6 minutes.', 'Fast four-winged fighter that heals itself.'),
    'Gargantar': ('Let it swallow you, drop weapons or tools better than Primitive in its stomach until it passes out, then ride it and harvest the 3 items it asks for.', 'Hauler that inhales resources and enemies.'),
    'Umbra': ('Night only. Grab it with the Drake Claw, copy its air moves, survive the flyers it calls, then feed it quickly.', 'Fast plasma and ambushes.'),
    'Lumina': ('Day only. Get it below about 20% health, it grabs you, copy its moves, break the light beacons, then feed it quickly.', 'Light traps, daytime twin of Umbra.'),
    'Drathorak': ('Boss reward only, no wild spawn. Reported tame chance: Gamma 25%, Beta 50%, Alpha 75%. The terminal is at 50.0, 50.0.', ''),
}


def rows(block):
    return [line.split('|') for line in block.strip().split('\n')]


forum = []
RANK = {'k': 1000}
for kind, block in TEMPLATES.items():
    for r in reversed(rows(block)):  # least liked first, so the best end up on top
        tid, name, by, size, likes, note = r[:6]
        extra = r[6].split(',') if len(r) > 6 else []
        warn = ''
        if CAP in extra:
            warn += '\n⚠️ Over the 100-turret cap: leave some turrets out.'
        if FLOAT in extra:
            warn += '\n⚠️ Floating build: check the server rules before you spend mats on it.'
        forum.append({'key': f'tpl-{tid}', 'forum': 'builds', 'title': f'{kind} · {name} (#{tid})'[:100],
                      'tags': (['Importable', kind] + extra)[:5], 'react': ['👍', '👎'], 'text':
                      f'**{name}** by **{by}**\n🔗 {T}{tid}\n🆔 Template ID: `{tid}`\n🧱 {size} structures · ❤️ {likes} likes when listed\n'
                      f'📝 {note}{warn}\n📦 Parts and costs are on the template page\n'
                      '**Status: Untested by us.** React 👍 if it works, 👎 if it does not, and reply with what broke.', 'embed': True})
for vid, title, by, when, note, tags in reversed(rows(VIDEOS)):
    forum.append({'key': f'vid-{vid}', 'forum': 'builds', 'title': f'Video · {title}'[:100], 'tags': (['Video'] + tags.split(','))[:5],
                  'react': ['👍', '👎'], 'embed': True, 'text':
                  f'**{title}** by **{by}** (about {when})\n🎬 {YT}{vid}\n📝 {note}\n**Status: Untested by us.** React 👍 or 👎 after trying it.'})
forum.append({'key': 'more-builds', 'forum': 'builds', 'title': 'Guide · Written guides and where to find more', 'tags': ['Guide', 'Dragontopia'], 'text':
              '**Dragontopia**\n• Caves, ratholes and base spots: <https://arkpvp.app/asa/bases/dragontopia-base-spots-caves/>\n\n'
              '**PvP building**\n• Building meta: <https://www.layehmarket.com/blog/ark-pvp-building-meta-asa>\n'
              '• Turret cap, what counts: <https://arkpvp.app/asa/bases/turret-cap/>\n'
              '• What to do when you get FOBbed: <https://arkpvp.app/asa/raiding-defense/fob-defense/>\n\n'
              '**Other maps (for later)**\n• Small Tribes spots by map: <https://www.layehmarket.com/blog/best-base-locations-ark-survival-ascended-small-tribes>\n'
              '• PvP base spots: <https://www.gameskinny.com/tips/best-ark-survival-ascended-base-locations-for-pvp/>\n'
              '• Genesis Part 1 ratholes: <https://www.noobfeed.com/articles/ark-survival-ascended-ratholes-hidden-base>\n\n'
              f'**Every template there is (over 1,900)**\n<{T}> then pick **More → PvP, Turret Towers, FOB or Defense**.\n'
              'Found a good one? Make a post here with the link, who made it and why it is good.'})
forum.append({'key': 'read-first', 'forum': 'builds', 'title': '📌 READ FIRST · importing builds and turret rules', 'tags': ['Guide'], 'pin': True, 'text':
              '**How to use a template**\n1️⃣ Open the link in the post. The page has the ID, the parts list and the copy button.\n'
              '2️⃣ Press **Copy build for import**, then import it with the **Template Hammer** in game. It shows a ghost and builds from the materials you carry.\n'
              '3️⃣ Typing the ID instead only works with their importer **mod**, and mods do not run on Official.\n'
              '4️⃣ Guides say the Template Hammer needs the **Lost Colony** expansion and holds up to 2,000 structures.\n'
              f'👉 **Nobody here has tested this on 9742 yet.** Try the tiny one first: <{T}384>\n\n'
              '**Before you build**\n• Only **100 turrets** work inside about 33 foundations of each other. Go over and the extra ones stop firing: <https://arkpvp.app/asa/bases/turret-cap/>\n'
              '• Protect the generator first. No power means no turrets.\n'
              '• **Over cap** = too many turrets. **Check rules** = floating build, make sure it is allowed.\n'
              '• **Outdated?** = 2023 or 2024 video, the game has changed since.\n\n'
              'Every build starts as **Untested by us**. Use 👍 and 👎 so we learn what really works.'})

# INIs people shared on Discord, from build_found_inis.py. No server or player names: this repo is public.
with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'found_inis.json'), encoding='utf-8') as f:
    FOUND = json.load(f)
CUT = '✂️ Some commands were taken out (tree and rock removal, see-through, or only right for one PC)\n'
parts = []
for year in sorted(FOUND['archive']):
    entries, key = FOUND['archive'][year], f'ini-archive-{year}'
    chunks, cur = [], ''
    for i, e in enumerate(entries, 1):
        block = f"**{year} #{i}** · {e['last']}" + (' · ⚠️ ' + ', '.join(e['risk']) if e['risk'] else '') + (' · ✂️' if e['cut'] else '') + f"\n```\n{e['cmd']}\n```\n"
        assert len(block) <= 2000, len(block)
        if len(cur) + len(block) > 1995:
            chunks.append(cur)
            cur = ''
        cur += block
    chunks.append(cur)
    forum.append({'key': key, 'forum': 'ini', 'title': f'🗃️ Archive {year} · {len(entries)} more INIs', 'tags': ['Archive'], 'text':
                  f'**INIs shared on Discord in {year}**\nOne-offs that few people shared, newest first.' +
                  (' Old ones may no longer work after game updates.' if year < '2026' else '') +
                  '\n⚠️ = check the server rules first · ✂️ = we took out tree or rock removal, see-through, or one-PC-only commands\n**All UNTESTED by us.**'})
    parts += [{'key': f'{key}-{i}', 'thread': key, 'text': c.strip()} for i, c in enumerate(chunks, 1)]
for m in reversed(FOUND['main']):
    kind = next((t for t in ('Max Visibility', 'Max FPS', 'Light') if t in m['tags']), 'Mixed')
    forum.append({'key': f"ini-shared-{m['n']}", 'forum': 'ini', 'title': f"Shared #{m['n']} · {kind} · {m['count']} commands",
                  'tags': ['Community'] + m['tags'], 'react': ['👍', '👎'], 'text':
                  f"**Shared #{m['n']}**\n📝 {'; '.join(m['what']).capitalize()}\n```\n{m['cmd']}\n```" +
                  (f"⚠️ Check the server rules first: {', '.join(m['risk'])}\n" if m['risk'] else '') + (CUT if m['cut'] else '') +
                  f"Source: shared on Discord, posted {m['seen']} times (near copies counted), last seen {m['last']}\n" +
                  '**UNTESTED by us.** 👍 works on Official · 👎 broken'})

for name, note, tags, by, src, cmd in reversed(INIS):
    forum.append({'key': 'ini-' + name.lower().replace(' ', '-'), 'forum': 'ini', 'title': name, 'tags': tags, 'react': ['👍', '👎'], 'text':
                  f'**{name}**\n📝 {note}\n```\n{cmd}\n```' + (f'Source: {by}, <{src}>\n' if src else '')
                  + '**UNTESTED by us.** 👍 works on Official · 👎 broken'})
forum.append({'key': 'ini-reset', 'forum': 'ini', 'title': 'Reset', 'tags': ['Reset'], 'text':
              '**Reset**\nRestart the game. Console commands do not stay after a restart, so everything goes back to normal.\n'
              'That also means you paste your preset again each time you start ARK.'})
forum.append({'key': 'ini-read-first', 'forum': 'ini', 'title': '📌 READ FIRST · how to use these', 'tags': ['Max Visibility'], 'pin': True, 'text':
              '**How to use a preset**\n1️⃣ Copy the whole line from the grey box.\n2️⃣ In game, open the console (**Tab** on PC by default), paste, press Enter.\n'
              '3️⃣ Type `stat fps` to see your frames before and after.\n4️⃣ Too bright or dark? Type `gamma 2` up to `gamma 4`.\n\n'
              '**Where to start**\n• Strong PC and you want to see everyone: **Tobalo PvP 2026**, then **Max visibility**\n• Low frames: **Max FPS** or **Blends FPS**\n• Dark cave or night raid: **Night and caves**\n\n'
              '⚠️ Text commands only. Never download an "INI pack" or an .exe from anyone.\n'
              '⚠️ Official can block commands at any time. React 👍 or 👎 so we know what still works.\n'
              'Make your own: <https://wikily.gg/ark-survival-ascended/ini-generator/>'})

messages = [
    {'key': 'dex-dragons', 'channel': 'dino', 'text':
     '🐉 **The 12 Dragontopia dragons**\n' + '\n'.join(f'• **{n}**: [tame calculator](<https://www.dododex.com/taming/{n.lower()}>)' for n in DRAGONS)
     + '\n\nType `!dino umbra` for where it spawns, how to tame it and breeding times.\nFull steps for each one: <' + DRAGON_SRC + '>\n'
     '-# New dragons may not all have a Dododex page yet. If a link is empty, search on <https://www.dododex.com>'},
    {'key': 'dex-help', 'channel': 'dino', 'pin': True, 'text':
     '🦖 **DINO DEX · Dragontopia**\nType these right here:\n`!dino argentavis` where it spawns, food, breeding times, Dododex link\n'
     '`!breed argentavis` only the breeding times\n`!rates` today\'s official Small Tribes rates\n\n'
     '**Taming a dino?** Press the Dododex link in the answer and put in the level: it gives food, tranqs and time. '
     'Set the taming speed there to the number from `!rates`.\n'
     '**No data** means our source has no ASA numbers. The bot never guesses.\n'
     '-# Spawns and facts: ARK Wiki (CC BY-NC-SA 4.0). Breeding data: ARK Smart Breeding (MIT). Rates: official ARK file.'},
    {'key': 'item-farm', 'channel': 'item', 'text': None},
    {'key': 'item-help', 'channel': 'item', 'pin': True, 'text':
     '🗺️ **ITEM AND RESOURCE FINDER · Dragontopia**\nType these right here:\n`!resource metal` best farm spots with the nearest watchtower\n`!resource` everything it knows\n'
     '`!item heavy turret 10` materials for 10, where to craft it, level\n`!near 49.8 50.2` closest watchtower, cave and resources\n`!cave alchemy mines` cave entrances\n\n'
     '**Our own spots (tribe only)**\n`!spot add rathole 49.8 50.2 two entrances` · `!spot list` · `!spot remove rathole`\n\n'
     '**Live maps:** [resources](<https://ark.wiki.gg/wiki/Resource_Map/Dragontopia>) · [caves, loot, watchtowers](<https://ark.wiki.gg/wiki/Explorer_Map/Dragontopia>) · [spawns](<https://ark.wiki.gg/wiki/Spawn_Map/Dragontopia>)\n'
     '-# Map and item data: ARK Wiki (CC BY-NC-SA 4.0). Coordinates are lat, lon.'},
]

here = os.path.dirname(os.path.abspath(__file__))
with open(os.path.join(here, 'dragontopia.json'), encoding='utf-8') as f:
    res = json.load(f)['resources']
sheet = ['⛏️ **Best farm spots on Dragontopia** (lat, lon)']
for n in sorted(res):
    sheet.append(f'• **{n}**: ' + ' · '.join(f'{p[0]:.1f}, {p[1]:.1f}' for p in res[n][:3]))
sheet.append('• **Gold Ore**: on the drifting Golden Isles, no fixed spot')
sheet.append('More spots and the nearest watchtower: `!resource metal`')
messages[2]['text'] = '\n'.join(sheet)
messages += parts

out = {'tags': {'builds': BUILD_TAGS, 'ini': INI_TAGS}, 'forum': forum, 'messages': messages,
       'dragons': {n: {'tame': t, 'pvp': p} for n, (t, p) in DRAGONS.items()}}
with open(os.path.join(here, 'posts.json'), 'w', encoding='utf-8', newline='\n') as f:
    json.dump(out, f, ensure_ascii=False, indent=1)
print(len(forum), 'forum posts,', len(messages), 'messages')
