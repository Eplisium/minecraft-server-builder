# Plugin / mod compatibility — Minecraft 26.3

Source: Modrinth API (filtered by loader) and Hangar API, queried **2026-11-01** (first pass 2026-10-13).
"Listed" means the author tagged the build for 26.3. It is **not** a runtime test. For a live
server, boot a copy with the exact jar set and watch `logs/latest.log` for enable errors.

Re-check any row: `python3 scripts/mc.py plugins 26.3 <modrinth-slug> ...`

## Paper plugins

| Plugin | Modrinth slug | Newest build | 26.3? | Notes |
|---|---|---|---|---|
| LuckPerms | `luckperms` | v5.5.71-bukkit | ✅ | Velocity build v5.5.71-velocity also ✅ |
| EssentialsX | `essentialsx` | 2.22.0 (2026-05-31) | ⚠️ loads but logs "unsupported server version" | **Runtime-tested fix:** official dev 2.22.1-dev+27 (ci.ender.zone) has 26.3 support |
| CoreProtect (CE) | `coreprotect` | 24.1 (2026-09-24) | ❌ **refuses to start** ("Minecraft 26.3 is not supported") | **Runtime-tested fix:** build master `5407e58`+ with `-Dproject.branch=development` |
| GriefPrevention | `griefprevention` | 16.18.8 | ✅ | |
| WorldEdit | `worldedit` | 7.4.6 | ✅ | Java 25. First stable 26.3 release (2026-10-15) |
| FastAsyncWorldEdit | `fastasyncworldedit` | 2.16.2 | ✅ | Don't install alongside WorldEdit |
| WorldGuard | `worldguard` | 7.0.20 | ✅ | Needs WorldEdit or FAWE |
| Chunky | `chunky` | 1.5.3 | ✅ | |
| BlueMap | `bluemap` | 5.29-paper | ✅ | Pick the `-paper` file, the project also ships sponge/fabric |
| squaremap | `squaremap` | 1.4.3 | ✅ | |
| Dynmap | `dynmap` | 3.7-beta-8 (Jan 2025) | ❌ lists ≤1.21.4 on Modrinth | Check dynmap GitHub/Spigot; prefer BlueMap/squaremap |
| DiscordSRV | `discordsrv` | 1.30.5 | ✅ | Needs bot token |
| PlaceholderAPI | `placeholderapi` | 2.12.3 | ✅ | |
| Multiverse-Core | `multiverse-core` | 5.8.2 | ✅ | Re-check world paths: 26.x layout is `world/dimensions/...` |
| TAB | `tab-was-taken` | 6.2.1 | ✅ | It **is** on Modrinth under this slug (Hangar `NEZNAMY/TAB` lists old 5.x first; use Modrinth) |
| GrimAC | `grimac` | 2.3.75-1299a2a | ✅ | Dev builds move fast, check their GitHub |
| ViaVersion / ViaBackwards | `viaversion` / `viabackwards` | 5.12.3-SNAPSHOT | ✅ (snapshot) | Lets other client versions join |
| Geyser | `geyser` | 2.12.1-b1280 | ✅ | geysermc.org/download still tracks latest fastest (Bedrock 26.60 shipped 2026-10-27). Floodgate is on geysermc.org, not Modrinth |
| ClearLaggEnhanced | `clearlaggenhanced` | 26.10.2 | ✅ | Replaces dead ClearLagg; tune before first start (SKILL pitfall 22) |
| spark | n/a | bundled | ✅ | **Bundled with Paper** (log: "This server bundles the spark profiler"). Don't add the jar |

Hangar (`hangar.papermc.io/api/v1/projects/{owner}/{slug}/versions`):

| Plugin | Version | 26.3? |
|---|---|---|
| AxGraves (`Artillex-Studios/AxGraves`) | 1.32.1 | ✅ |
| VaultUnlocked (`TheNewEconomy/VaultUnlocked`) | 2.20.2 | ❌ lists ≤26.2 on Hangar; **Modrinth `vaultunlocked` 2.20.3 lists 26.3** |
| LightAntiCheat (`Vekster/LightAntiCheat`) | 1.2.6 | unclear: platform list is a range string; read it manually |

## Runtime-verified on Paper 26.3-179 (live 17-plugin SMP, 2026-10-13)
Enabled cleanly with no errors: LuckPerms 5.5.71, VaultUnlocked 2.20.2 (despite listing only up to 26.2), PlaceholderAPI 2.12.3,
GriefPrevention 16.18.7, WorldEdit 7.4.6-beta-02, WorldGuard 7.0.19, Multiverse-Core 5.8.2-pre, TAB 6.2.0,
PlayTimeManager 3.6.6, AxGraves 1.32.1, GrimAC 2.3.74 (despite listing only up to 26.2), Chunky 1.5.3, BlueMap 5.29,
DiscordSRV 1.30.5 (enables; needs a token), EssentialsX/Chat/Spawn 2.22.1-dev+27, CoreProtect dev 5407e58.
LightAntiCheat: last release 2024, so treat it as abandoned. SleepFixer: replace with `/gamerule players_sleeping_percentage`.

## Fabric (server-side)

| Mod | Slug | 26.3 build |
|---|---|---|
| Fabric API | `fabric-api` | 0.165.0+26.3 (0.165.1+26.4 is for the 26.4 snapshot) |
| Lithium | `lithium` | mc26.3-0.26.3-fabric |
| FerriteCore | `ferrite-core` | 9.0.0-fabric |
| C2ME | `c2me-fabric` | 0.4.2-alpha.0.114+26.3 (alpha, back up first) |
| Krypton | `krypton` | 0.3.2 |
| ServerCore | `servercore` | 1.5.20+26.3 |
| spark | `spark` | 1.10.187-fabric |
| Chunky | `chunky` | 1.5.3 |
| ModernFix | `modernfix` | ❌ no Fabric 26.3 build (Fabric line stops at 1.20.1) |

## NeoForge (server-side)

| Mod | 26.3 build |
|---|---|
| Lithium | mc26.3-0.26.3-neoforge (Lithium is now official on NeoForge, Canary is no longer needed) |
| FerriteCore | 9.0.0-neoforge |
| spark | 1.10.187-neoforge |
| C2ME | `c2me-neoforge` 0.4.2-alpha.0.109+26.3 (alpha) |
| Chunky | 1.5.4 |
| ModernFix | ❌ newest is 5.27.25+mc26.1.2 |

## Modrinth query pitfall
Without `loaders=["paper"]`, `/project/{slug}/version` returns whatever was uploaded last,
for example `luckperms` → a **NeoForge** jar and `bluemap` → a **Sponge** jar. Always filter by loader.
