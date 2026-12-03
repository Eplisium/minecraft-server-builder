# Custom items via datapack on 26.x (verified on Paper 26.3, data pack 121.0, resource pack 97.1)

## Formats that changed silently
- **Loot table item modifiers.** 26.x writes `"modifier": {"type": "minecraft:set_components", ...}` (a single object) on the entry. The old `"functions": [{"function": ...}]` list is IGNORED without any log line, and the item drops bare. 1.21.x ignores `modifier`. To stay compatible with both, write BOTH keys on every entry.
- **Standalone item modifier files** (`data/<ns>/item_modifier/*.json`, used by `item modify`) follow the same shape: ONE object keyed `"type"`. A top-level list fails with "Not a JSON object", the old `"function"` key with "No key type". Unlike loot tables these errors are FATAL: the registry load fails and the server refuses to boot ("Failed to load datapacks, can't proceed"). Boot a scratch copy with the datapack before it ever goes into a live `world/datapacks/`.
- Check any other loot or worldgen JSON against vanilla before shipping. Pull the real files from `versions/<ver>/paper-<ver>.jar` (`data/minecraft/loot_table/...`). Real versions live in `version.json` -> `pack_version` (resource_major/minor, data_major/minor).
- Unchanged in 26.3: recipe `result: {id, count, components}`; nested entries `{"type": "minecraft:loot_table", "value": "ns:path"}`; item model definitions `assets/<ns>/items/<id>.json` = `{"model": {"type": "minecraft:model", "model": "<ns>:item/<id>"}}`, with models parented to `minecraft:item/generated` or `handheld`. Verified against the 26.3 client jar, which you can fetch from piston-meta `version_manifest_v2.json`.

## Consumable custom item recipe (works in 26.3)
- Base item: `minecraft:poisonous_potato` with `"!minecraft:food": {}`. No vanilla recipe uses it, it has no right-click override, and stripping food means it can be used at full hunger.
- Components: `item_model`, `item_name`, `lore` (text objects with `italic: false`), `max_stack_size`, `rarity`, and `consumable {consume_seconds, animation (bow/eat/none...), sound, has_consume_particles, on_consume_effects: [apply_effects{effects:[{id,amplifier,duration}]}, remove_effects{effects:[ids]}]}`.
- One loot table per item (`type: minecraft:command`), plus `function/<item>.mcfunction` = `loot give @s loot ns:meds/<item>`, plus a weighted `random` table. Loot plugins and other packs can then reference the tables.
- pack.mcmeta that spans old and new versions: include `pack_format` + `supported_formats` + `min_format` + `max_format`.

## Custom wings / elytra skins (no mods, no paid plugins; resource pack + vanilla components)
- Item: `minecraft:elytra[item_model="<ns>:<id>",equippable={slot:"chest",asset_id:"<ns>:<id>",equip_sound:"minecraft:item.armor.equip_elytra",damage_on_hurt:false}]`. It still glides, mends and breaks like an elytra. Re-skinning one a player owns = an item modifier `set_components` with those two components (enchants/name/damage stay); set them back to `minecraft:elytra` to reset.
- Pack files: `assets/<ns>/equipment/<id>.json` = `{"layers":{"wings":[{"texture":"<ns>:<id>"}]}}`; the texture at `assets/<ns>/textures/entity/equipment/wings/<id>.png`; `items/<id>.json` as a `minecraft:condition` on `minecraft:broken` choosing `item/<id>` / `item/<id>_broken` icons. pack.mcmeta `min_format`/`max_format` = the resource_major (97 on 26.3).
- **Texture layout (26.3 ElytraModel):** 64x32 sheet, box texOffs(22,0) size 10x20x2. The visible wing is the south face u36-46 v2-22 (u36 = the model's maxX). UVs are normalised, so HD sheets at any multiple of 64x32 work (8x = 512x256 keeps generated art sharp). The layer renders without culling, so the single painted face reads from both sides, as vanilla's does.
- **Leave the side/top edges transparent on HD art.** Painting the 2-texel edges (as vanilla does) turns into solid coloured slabs along the whole wing in 3/4, side and gliding views once the face is filled edge to edge.
- **Entity layers use cutout alpha:** threshold the alpha hard (>=50% -> 255, else 0) after a premultiplied resize, or the soft edges become dark halos/holes.
- Art pipeline: generate ONE wing hanging straight down, root at top, plain background (the image tool; portrait), cut it out with rembg `isnet-general-use`, crop to the alpha bbox, resize into the 10x20 face. Mirror the art (`flip`) when its leading edge is on the wrong side. Item icon: the wing pair in a V at 32x32 with a 1px dark outline; a desaturated/darkened copy for `_broken`.
- **Preview without a client:** `scripts/elytra-preview.html` (three.js port of the client's cube/elytra model) + `scripts/elytra-preview-shot.mjs` (headless Playwright) renders back/3-4/side/front/gliding views. Always include the vanilla elytra texture as a control row: it validates the renderer before you judge your texture. Show the owner those screenshots before anything goes live.
- Delivery: zip deterministically (fixed timestamps, sorted entries) so the SHA-1 only changes with content; host it and set `resource-pack=` + `resource-pack-sha1=` in server.properties. Players on older clients via ViaBackwards may see a plain elytra.
- Keep the pack in a builder script (`build.py` + a `wings.json` list driving the textures, models and give/apply functions) so it regenerates deterministically.

## Testing without a client (do this; the summon command alone proves nothing about loot)
1. Copy the server jar plus `versions/ libraries/ cache/` to scratch. Use a new port, RCON/query off, `online-mode=false`, and no plugins. Drop the pack in `world/datapacks/`.
2. Run it in tmux, `tmux send-keys` console commands, and read `console.log`. (The `No key layers` ERROR comes from an empty flat `generator-settings`; it's harmless.)
3. `execute in minecraft:overworld run loot spawn 0 100 0 loot ns:x`, then `data get entity @e[type=item,limit=1,sort=nearest,x=0,y=100,z=0] Item`. Bare drops STACK together, which is the tell for an ignored modifier.
4. To bisect a parse problem: `summon item ... {Item:{id:..., components:{<one component>}}}` reports errors per component.
5. Recipes without a player: setblock a `crafter[orientation=east_up]`, `item replace block ... container.N with ...`, put a redstone_block on top, then `data get` the ejected item.
6. `stop`, kill tmux, and delete the scratch copy (about 450 MB).
