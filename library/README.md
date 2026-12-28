# ARK library data

| File | From | Licence |
|---|---|---|
| `dragontopia.json`, `items.json` | [ARK Wiki](https://ark.wiki.gg) map data and infoboxes, reshaped by `build_data.py` | [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0), these files are shared under the same licence |
| breeding times (`breed_s`) | [ARK Smart Breeding](https://github.com/cadon/ARKStatsExtractor) ASA values | MIT |
| `posts.json` | links and own summaries, written by `build_posts.py` | links belong to their creators |
| live rates | official Small Tribes config file | read live, not stored |

- Change a build or preset: edit `build_posts.py`, run it, then `python library/test_library.py`.
- New entries are posted on the next run. Entries already posted are never posted twice and are not edited.
- Tribe spots (`!spot`) are stored only in a Discord message, never here.
- ound_inis.json: console commands people shared on Discord, cleaned by `build_found_inis.py`. No server or player names go in it.
