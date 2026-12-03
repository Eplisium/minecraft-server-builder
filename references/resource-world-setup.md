# Resource World Setup — Mining World with Custom Ore Generation

Pattern for creating a separate mining world with enhanced ores, extra lava, and weekly resets.

## Architecture

```
Main world (world)          Resource World (resource_world)
├── Persistent              ├── Resets weekly (Sunday 4AM)
├── Normal ores             ├── 2-3x larger ore veins
├── Player builds           ├── 3-5x more diamonds
└── Separate inventory      ├── Extra lava pools
    (Multiverse-Inventories)└── Custom datapack overrides
```

## Required Plugins

| Plugin | Source | Purpose |
|--------|--------|---------|
| **Multiverse-Core** | Hangar: `Multiverse/Multiverse-Core` | World management |
| **Multiverse-Inventories** | Hangar: `Multiverse/Multiverse-Inventories` | Separate inventories |

## Datapack Structure

Custom ore generation uses Minecraft's datapack system. Create in `plugins/` (Multiverse auto-loads from there):

```
plugins/resource-world-datapack/
├── pack.mcmeta
└── data/minecraft/worldgen/
    ├── configured_feature/
    │   ├── diamond_ore.json      # Vein size, block types
    │   ├── deep_diamond_ore.json # Deep-level variant
    │   ├── iron_ore.json
    │   ├── gold_ore.json
    │   ├── lapis_ore.json
    │   ├── redstone_ore.json
    │   ├── emerald_ore.json
    │   ├── coal_ore.json
    │   ├── copper_ore.json
    │   ├── lava_lake.json        # Surface lava pools
    │   └── underground_lava_lake.json
    └── placed_feature/
        ├── diamond_ore.json      # Height range, frequency
        ├── deep_diamond_ore.json
        ├── iron_ore.json
        ├── gold_ore.json
        ├── lapis_ore.json
        ├── redstone_ore.json
        ├── emerald_ore.json
        ├── coal_ore.json
        ├── copper_ore.json
        ├── lava_lake.json
        └── underground_lava_lake.json
```

### pack.mcmeta
```json
{
  "pack": {
    "pack_format": 48,
    "description": "Resource World Enhanced Ores"
  }
}
```

### Configured Feature (vein size and block type)
```json
{
  "type": "minecraft:ore",
  "config": {
    "size": 20,
    "discard_chance_on_air_exposure": 0.5,
    "targets": [
      {
        "target": {
          "predicate_type": "minecraft:tag_match",
          "tag": "minecraft:stone_ore_replaceables"
        },
        "state": { "Name": "minecraft:diamond_ore" }
      },
      {
        "target": {
          "predicate_type": "minecraft:tag_match",
          "tag": "minecraft:deepslate_ore_replaceables"
        },
        "state": { "Name": "minecraft:deepslate_diamond_ore" }
      }
    ]
  }
}
```

### Placed Feature (height range and frequency)
```json
{
  "feature": "minecraft:diamond_ore",
  "placement": [
    { "type": "minecraft:count", "count": 12 },
    { "type": "minecraft:in_square" },
    {
      "type": "minecraft:height_range",
      "height": {
        "type": "minecraft:trapezoid",
        "min_inclusive": { "absolute": -64 },
        "max_inclusive": { "absolute": 32 }
      }
    },
    { "type": "minecraft:biome" }
  ]
}
```

### Lava Lake Feature
```json
{
  "type": "minecraft:lake",
  "config": {
    "fluid": {
      "type": "minecraft:simple_state_provider",
      "state": { "Name": "minecraft:lava", "Properties": { "level": "0" } }
    },
    "barrier": {
      "type": "minecraft:simple_state_provider",
      "state": { "Name": "minecraft:stone" }
    },
    "outline": {
      "type": "minecraft:simple_state_provider",
      "state": { "Name": "minecraft:stone" }
    },
    "lava_pool": {
      "type": "minecraft:uniform",
      "value": {
        "min_inclusive": { "absolute": 10 },
        "max_inclusive": { "absolute": 20 }
      }
    },
    "air_above": true
  }
}
```

## Ore Enhancement Multipliers (Tested Values)

| Ore | Vanilla Size | Resource World | Vanilla Frequency | Resource World |
|-----|-------------|----------------|-------------------|----------------|
| Diamond | 4-8 | 20-28 | 4/chunk | 12-20/chunk |
| Iron | 9 | 15 | 90/chunk | 120/chunk |
| Gold | 9 | 12 | 4/chunk | 10/chunk |
| Lapis | 7 | 14 | 4/chunk | 12/chunk |
| Redstone | 8 | 12 | 8/chunk | 15/chunk |
| Emerald | 4 | 10 | 4/chunk | 8/chunk |
| Coal | 17 | 20 | 20/chunk | 30/chunk |
| Copper | 10 | 16 | 16/chunk | 20/chunk |

## World Reset Script

```bash
#!/bin/bash
SERVER_DIR="/path/to/server"
WORLD_NAME="resource_world"

# Warn players
send_command "say &c⛏ RESOURCE WORLD RESET IN 60 SECONDS!"

# Teleport players out
send_command "mv tp @a[r=resource_world] world"
sleep 5

# Unload world
send_command "mv unload $WORLD_NAME"
sleep 5

# Backup and delete
tar -czf "backups/$WORLD_NAME-$(date +%Y%m%d).tar.gz" "$WORLD_NAME"
rm -rf "$SERVER_DIR/$WORLD_NAME"

# Create fresh world
send_command "mv create $WORLD_NAME normal -g minecraft:overworld"
```

## Cron Schedule (Weekly Sunday 4AM)

```
0 4 * * 0 /path/to/reset-resource-world.sh >> /path/to/logs/resource-reset.log 2>&1
```

## Player Commands

```yaml
# In EssentialsX custom commands or CommandBook
commands:
  resourceworld:
    aliases: [rw, mine, mining]
    permission: "resourceworld.use"
    commands:
      - "mv tp {PLAYER} resource_world"
    cooldown: 60
```

## Pitfalls

1. **Datapack must be in `plugins/` not `datapacks/`** — Multiverse loads from the plugins directory
2. **pack_format version changes** — Check https://minecraft.wiki/w/Pack_format for current version
3. **placed_feature references configured_feature by name** — Must match exactly (e.g., `"feature": "minecraft:diamond_ore"`)
4. **Biome filter required** — Without `minecraft:biome` in placement, ores spawn everywhere regardless of biome
5. **Lava pools need `air_above: true`** — Otherwise they only spawn in caves
6. **Keep backups before reset** — Always `tar` the old world before `rm -rf`
7. **Warn players before reset** — Teleport them out first or they lose inventory
8. **Multiverse-Inventories** — Without it, players can farm in resource world and bring items to main world (decide if this is intended)
