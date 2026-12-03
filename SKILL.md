---
name: minecraft-server-builder
description: "Use when building, upgrading, tuning or fixing any Minecraft Java server (Paper, Purpur, Folia, Velocity, Fabric, NeoForge, Forge, vanilla, Docker, modpacks). Live-version script, checksum-verified downloads, 26.x gotchas, perf, security, backups. Verified on Minecraft 26.3 (Dec 2026)."
tags: [minecraft, gaming, server, paper, purpur, folia, velocity, fabric, forge, neoforge, docker, modpack, performance, security, networking]
platforms: [linux, macos, windows]
version: 2.2.0
author: Eplisium
created_by: agent
metadata:
  hermes:
    tags: [minecraft, gaming, server, paper, purpur, folia, velocity, fabric, forge, neoforge, docker, modpack, performance, security, networking]
    related_skills: [minecraft-modpack-server, minecraft-plugin-dev, minecraft-pro-builder]
---

# Minecraft Server Builder

Build, upgrade, tune and fix Minecraft **Java Edition** servers. The skill is a hub:
this file holds the workflow, decisions and gotchas; `references/` holds the deep
material; `scripts/mc.py` does live lookups and verified downloads.

**Facts last verified 2026-12-03 against live APIs (`mc.py versions`); last real boot test: Paper 26.3-237 + Velocity 4.3.1 (2026-11-01).**
Versions move every few weeks. Run `scripts/mc.py versions` before quoting any number.

Pairs well with (if installed): `minecraft-modpack-server` (CurseForge/Modrinth pack hosting),
`minecraft-plugin-dev` (writing Paper plugins), `minecraft-pro-builder` (designing/pricing builds).

---

## 0. Agent workflow (do this in order)

1. **Get live versions.** `python3 scripts/mc.py versions`. It reports Mojang latest/snapshot, the
   Java major the latest release needs, and the newest Paper/Folia/Velocity/Purpur/Fabric/NeoForge/Forge builds.
2. **Pick software** with the decision table (section 2). Default to **Paper**.
3. **Pick the MC version.** Use the newest version your *required plugins/mods* support,
   not simply the newest release. Check with `scripts/mc.py plugins <VER> <slug>...`.
4. **Install Java** for that version (section 3). 26.x needs **Java 25**.
5. **Download** with `scripts/mc.py download <kind> [VER] [DIR]`. It verifies checksums and picks STABLE builds.
6. **First boot → EULA → configure → boot again** (section 4).
7. **Harden + automate**: systemd unit, backups, firewall (sections 7–8; templates in `references/ops-templates.md`).
8. **Verify** with the checklist at the bottom. Don't report success until a real `Done (` line
   and an open port are confirmed.

Existing server? Start with section 9 (troubleshooting) or `references/upgrade-to-26x.md`.
Datapack custom items / loot tables on 26.x: the loot `functions` key became `modifier` and the old key is ignored silently; a malformed `item_modifier` file stops the server from booting. Formats, custom wings/elytra skins via resource pack (texture layout, client-free 3D preview `scripts/elytra-preview.html`) and a no-client test rig are in `references/datapack-custom-items-26x.md`.

---

## 1. Version landscape (Dec 2026)

| Track | Version | Notes |
|---|---|---|
| Java release | **26.3** "Wilderness Bound" (2026-09-15) | Needs Java 25 |
| Java pre-release | **26.4-rc-1** (seen 2026-12-03) | Next drop (ice caves, frozen zombie) is at release-candidate stage; release is close |
| Prior releases | 26.2 (Jun), 26.1.2 (Apr), 26.1 (Mar), **1.21.11** (Dec 2025, last "1.x") | |
| Bedrock | 26.60 (2026-10-27, BDS 1.26.61.1); Wilderness Bound = 26.50/26.52 | Bedrock numbering differs from Java (source: minecraft.wiki) |

**Versioning:** Mojang dropped the `1.` prefix in 2026: `YY.drop[.hotfix]`.
Paper, Purpur, Folia, Fabric, NeoForge and Forge **all use 26.x numbering now**
(the old note "Paper still tracks 1.21.x" is obsolete).

### Ecosystem snapshot (2026-12-03)

| Project | Newest | Status |
|---|---|---|
| Paper | 26.3 build 273 | STABLE, Java ≥25 (build 237 boot-tested) |
| Purpur | 26.3 build 2661 | Available; `metadata.current` says 26.3 |
| Folia | 26.3 build 30 | **STABLE** since build 8 (2026-11-15); builds 3-6 were ALPHA |
| Velocity | 4.3.1 build 45 | STABLE, Java ≥25 (boot-tested). 4.3.2-SNAPSHOT build 53 is the BETA head |
| Fabric | loader 0.20.1, installer 1.1.2 | 26.3 stable; Fabric API 0.165.0+26.3 |
| NeoForge | 26.3.0.119 | Also still ships 26.1.2.x and 21.1.x (1.21.1) lines |
| Forge | 26.3 → 66.1.9 (latest = recommended); 26.2 → 65.1.6 latest / 65.1.5 recommended | **Still maintained**, not frozen at 1.20.1 |

### Java requirements

| MC version | Java |
|---|---|
| ≤ 1.16.5 | 8 (11 works for 1.16) |
| 1.17.x | 16+ |
| 1.18 – 1.20.4 | 17+ |
| 1.20.5 – 1.21.11 | 21+ (but many current plugin builds need **25**) |
| **26.x** | **25+, enforced.** Paper refuses to start: *"Minecraft 26.1 and newer requires running the server with Java 25 or above."* |

Install Java 25: `sudo apt install openjdk-25-jre-headless` (Ubuntu 24.04 has 25.0.4), or an
Adoptium tarball in `/opt` (e.g. `/opt/jdk-25.0.3+9/bin/java`). If the system default `java` is
older (often **21**), call the JDK 25 binary by full path. Java 25 is the current LTS. Don't use 27
(non-LTS) for production.

---

## 2. Choosing server software

| Use case | Pick | Why |
|---|---|---|
| Vanilla-feel SMP, friends to ~100 players | **Paper** | Fast, huge plugin ecosystem, bundles spark |
| Want gameplay toggles without plugins | **Purpur** | Paper + hundreds of config options |
| 200+ players on one world | **Folia** | Regionised multithreading. STABLE builds on 26.3 now, but many plugins are still incompatible |
| Several servers (lobby + survival + minigames) | **Velocity** + Paper backends | Modern secure proxy (modern forwarding) |
| Content mods (Create, Mekanism, big packs) | **NeoForge** | Where most big-mod development lives |
| Light mods / performance mods / fast updates | **Fabric** | Quickest to new versions |
| Mod requires Forge specifically | **Forge** | Still updated through 26.3 |
| Mods + plugins together | Avoid. If forced: Arclight/Mohist/Youer | Hybrids break often; never for paid clients |
| Bedrock players joining Java | Paper + **Geyser** + **Floodgate** | Bedrock on UDP 19132 |
| Creative/build server | Paper + **FAWE** | Async world editing |

**Fabric vs NeoForge mods are not cross-compatible** (Sinytra Connector exists but is
fragile). Pick the loader the client modpack uses.

### Not worth using anymore
- **Spigot / CraftBukkit**: Paper is a strict superset and faster.
- **BungeeCord / Waterfall**: Waterfall is end-of-life; use Velocity.
- **Pufferfish / Leaves**: niche forks that lag Paper releases. Check they support your version first.
- **Starlight / Phosphor**: obsolete. Vanilla's lighting was rewritten and Paper uses its own chunk system (Moonrise).
- **Noisium**: archived upstream; forks exist ("Noisiumed"). Prefer **C2ME** for worldgen speed on Fabric.

---

## 3. Getting the bits

### `scripts/mc.py` (stdlib only, tested)
```bash
S=~/.hermes/skills/gaming/minecraft-server-builder/scripts/mc.py   # adjust to your install path
python3 $S versions                         # everything upstream, JSON
python3 $S download paper 26.3 ~/mc/srv     # STABLE build, sha256-verified
python3 $S download purpur "" ~/mc/srv      # "" = newest
python3 $S download velocity "" ~/mc/proxy
python3 $S download vanilla 26.3 ~/mc/srv   # sha1-verified from Mojang
python3 $S download fabric 26.3 ~/mc/srv    # fabric server launcher jar
python3 $S plugins 26.3 luckperms worldedit essentialsx   # Modrinth Paper builds for that version
RCON_PORT=25575 RCON_PASSWORD=... python3 $S rcon "list" "spark tps"   # no mcrcon needed
```

### Raw endpoints (details in `references/api-endpoints.md`)
- **PaperMC Fill v3** (Paper, Folia, Velocity, Waterfall): `https://fill.papermc.io/v3/projects/{project}`
  → `/versions/{ver}/builds/latest` → `downloads["server:default"].url` + `checksums.sha256`.
  Send a real `User-Agent`. **`api.papermc.io/v2` is dead (HTTP 410)**, so update any old scripts.
- **Purpur:** `https://api.purpurmc.org/v2/purpur/{ver}/latest/download`
- **Mojang:** `https://piston-meta.mojang.com/mc/game/version_manifest_v2.json`
- **Fabric server jar:** `https://meta.fabricmc.net/v2/versions/loader/{mc}/{loader}/{installer}/server/jar`
- **NeoForge:** maven `https://maven.neoforged.net/releases/net/neoforged/neoforge/{ver}/neoforge-{ver}-installer.jar`
- **Forge:** `https://files.minecraftforge.net/net/minecraftforge/forge/promotions_slim.json`
- **Plugins:** Modrinth `api.modrinth.com/v2` (filter `loaders=["paper"]` or you get NeoForge/Fabric builds of the same project!), Hangar `hangar.papermc.io/api/v1`.

---

## 4. Setup walkthroughs

### 4.1 Paper / Purpur / Folia (verified on Paper 26.3-237, 2026-11-01)
```bash
mkdir -p ~/mc/survival && cd ~/mc/survival
python3 $S download paper 26.3 .
echo "eula=true" > eula.txt            # only after the owner accepts https://aka.ms/MinecraftEULA
JAVA=/opt/jdk-25.0.3+9/bin/java        # or /usr/lib/jvm/java-25-openjdk-amd64/bin/java
$JAVA -Xms4G -Xmx4G -XX:+UseG1GC -jar paper-26.3-*.jar nogui
```
First boot of a fresh 26.3 world takes ~8 s on a modern desktop CPU. It generates `server.properties`,
`bukkit.yml`, `spigot.yml`, `config/paper-global.yml`, `config/paper-world-defaults.yml`, `plugins/`.
Stop with `stop` in the console (or SIGTERM to the java PID; Paper shuts down gracefully).

### 4.2 Fabric
```bash
python3 $S download fabric 26.3 .        # fabric-server-26.3-loader0.20.1.jar (~180 KB launcher)
$JAVA -Xms4G -Xmx4G -jar fabric-server-26.3-loader*.jar nogui   # downloads vanilla + libs first run
# mods/: fabric-api, lithium, ferrite-core, c2me-fabric, (krypton for many players)
```

### 4.3 NeoForge / Forge
```bash
V=26.3.0.119   # newest for 26.3 = `mc.py versions` -> neoforge.for_latest_release
curl -fLO https://maven.neoforged.net/releases/net/neoforged/neoforge/$V/neoforge-$V-installer.jar
$JAVA -jar neoforge-$V-installer.jar --installServer
# edit user_jvm_args.txt (heap), add mods/, accept EULA, then ./run.sh
```
Forge is the same flow with the Forge installer. Modpacks: see the `minecraft-modpack-server` skill.

### 4.4 Velocity network
1. Proxy: `python3 $S download velocity "" ~/mc/proxy` (picks the newest release, skipping -SNAPSHOT), run once with Java 25.
   **Velocity 4.3.1's generated `velocity.toml` binds `0.0.0.0:25565`** (verified 2026-11-01). On a host that already runs a server, the first start
   fails with `Address already in use`; set `bind` in the generated `velocity.toml`, then start again.
2. `velocity.toml`: `player-info-forwarding-mode = "modern"`, list backends under `[servers]`, set `try = ["lobby"]`.
3. Each Paper backend's `config/paper-global.yml`: `proxies.velocity.enabled: true`, `online-mode: true`,
   `secret:` = contents of the proxy's `forwarding.secret`. Backend `server.properties`: `online-mode=false`.
4. **Firewall backends so only the proxy can reach them.** An exposed offline-mode backend lets anyone join as anyone.

### 4.5 Docker (itzg/minecraft-server)
```yaml
services:
  mc:
    image: itzg/minecraft-server:java25      # `latest`/`stable` are also Java 25 now
    ports: ["25565:25565"]
    environment:
      EULA: "TRUE"
      TYPE: "PAPER"            # VANILLA PAPER PURPUR FOLIA FABRIC FORGE NEOFORGE ...
      VERSION: "26.3"          # pin it; "LATEST" upgrades the world on container restart
      MEMORY: "4G"
      USE_AIKAR_FLAGS: "true"
      ENABLE_ROLLING_LOGS: "true"
      MODRINTH_PROJECTS: "luckperms,chunky,bluemap"   # auto-download plugins/mods
    volumes: ["./data:/data"]
    restart: unless-stopped
    stop_grace_period: 60s     # let it save on shutdown
```
`docker compose exec mc rcon-cli` for console. Use `java21` tag only for ≤1.21.11 worlds.

---

## 5. Configuration that matters

### 5.1 server.properties (26.x)
```properties
server-port=25565
online-mode=true                 # false ONLY behind a Velocity proxy with modern forwarding
enforce-secure-profile=true      # must be false if online-mode=false
white-list=true                  # private servers: whitelist on day one
enforce-whitelist=true
view-distance=10                 # what players see
simulation-distance=6            # what ticks: the real CPU lever
network-compression-threshold=256
sync-chunk-writes=false          # Paper recommends false (async I/O); true is the vanilla default
pause-when-empty-seconds=60      # vanilla pauses ticking when nobody is online; Paper defaults -1 (off)
spawn-protection=0               # use a protection plugin instead
max-tick-time=-1                 # disable watchdog kills on modded; keep 60000 on vanilla/Paper
allow-flight=true                # REQUIRED for modded (jetpacks, mounts) or players get kicked
management-server-enabled=false  # JSON-RPC management API (1.21.9+). Keep off unless needed; never expose
```
**Gone from server.properties:** `pvp` (removed in 1.21.9, now a gamerule:
`/gamerule pvp false`). Game rules were also renamed to **snake_case** in the `minecraft:` namespace
in 1.21.11 (`keepInventory` → `keep_inventory`, etc.). Old command blocks, datapacks and
plugin configs that set camelCase rules need updating.

### 5.2 Paper performance (config/paper-world-defaults.yml)
Defaults verified in Paper 26.3. Change these:
```yaml
chunks:
  max-auto-save-chunks-per-tick: 24       # default 24, lower to 8 if saves cause spikes
  prevent-moving-into-unloaded-chunks: true
entities:
  spawning:
    per-player-mob-spawns: true           # default true, keep
    despawn-ranges: {...}                 # tighten soft/hard per category for big servers
environment:
  optimize-explosions: true               # default FALSE, safe win
misc:
  redstone-implementation: ALTERNATE_CURRENT   # default VANILLA; big redstone win, tiny behaviour diffs
  update-pathfinding-on-block-update: false    # default TRUE; big win, mobs re-path slightly less eagerly
collisions:
  max-entity-collisions: 2                # default 8
tick-rates:
  mob-spawner: 2
```
Also: `spigot.yml` `entity-activation-range` (villagers ≥16 or trading halls break), `merge-radius`
item 3.5/exp 4.0, and `bukkit.yml` `spawn-limits` / `ticks-per`. Full annotated set:
`references/performance-tuning.md`.

### 5.3 JVM flags
Paper publishes its recommended flags per version (Fill v3 `/versions/{ver}` → `java.flags.recommended`).
For 26.3 they are exactly **Aikar's G1 flags**:
```
-Xms6G -Xmx6G -XX:+AlwaysPreTouch -XX:+DisableExplicitGC -XX:+ParallelRefProcEnabled
-XX:+PerfDisableSharedMem -XX:+UnlockExperimentalVMOptions -XX:+UseG1GC
-XX:G1HeapRegionSize=8M -XX:G1HeapWastePercent=5 -XX:G1MaxNewSizePercent=40
-XX:G1MixedGCCountTarget=4 -XX:G1MixedGCLiveThresholdPercent=90 -XX:G1NewSizePercent=30
-XX:G1RSetUpdatingPauseTimePercent=5 -XX:G1ReservePercent=20
-XX:InitiatingHeapOccupancyPercent=15 -XX:MaxGCPauseMillis=200
-XX:MaxTenuringThreshold=1 -XX:SurvivorRatio=32
```
Heaps ≥12 GB: G1 still fine; **ZGC** is an option (`-XX:+UseZGC`). **Do not add
`-XX:+ZGenerational`**. ZGC is generational-only since JDK 24 and that flag is obsolete (warning on 25, error later).
Add `-XX:+UseCompactObjectHeaders` (product flag on JDK 25) for ~10% less heap on entity-heavy servers. Test first.

### 5.4 RAM sizing (heap, not host RAM)
| Players | Paper | Light modded (<100 mods) | Heavy modpack (200–400 mods) |
|---|---|---|---|
| 1–5 | 2–3 GB | 4–6 GB | 8–10 GB |
| 10–20 | 4 GB | 6–8 GB | 10–14 GB |
| 30–50 | 6–8 GB | 10–12 GB | 14–20 GB |
| 100+ | 10–12 GB, or Folia/Velocity split | n/a | n/a |

`-Xms` = `-Xmx`. Leave ≥2 GB plus page cache for the OS. More heap is not faster past ~12 GB on Paper.
Single-thread CPU speed and NVMe matter more than RAM.

---

## 6. Plugins & mods

**Live plugin inventory and explanations:** Query the running server with RCON `plugins`, then batch `version <name>` for each reported plugin (`scripts/mc.py rcon "plugins"`, then `scripts/mc.py rcon "version Name" ...`). Count names against the reported total; JARs on disk do not prove a plugin is enabled. For feature explanations, compare live module/status output and plugin configuration with the current source descriptor; historical handbooks and README defaults can lag the deployed version. Label configuration separately from runtime behavior, and explain feature ownership and dependencies rather than attributing every integration to one plugin.

Compatibility for 26.3 (from Modrinth/Hangar listings, 2026-11-01): `references/plugin-compat-26.3.md`.
Short version:

- **Listed for 26.3:** LuckPerms 5.5.71, WorldEdit 7.4.6 (stable now), WorldGuard 7.0.20, FAWE 2.16.2,
  GriefPrevention 16.18.8, Chunky 1.5.3, BlueMap 5.29, DiscordSRV 1.30.5, PlaceholderAPI 2.12.3,
  Multiverse-Core 5.8.2 (final), AxGraves 1.32.1, VaultUnlocked 2.20.3 (Modrinth; Hangar still 2.20.2),
  GrimAC 2.3.75, Geyser 2.12.1 (Modrinth now lists 26.3)
- Also ✅: TAB 6.2.1 (Modrinth slug `tab-was-taken`), squaremap 1.4.3, ViaVersion/ViaBackwards 5.12.3-SNAPSHOT.
- **Not yet listing 26.3:** EssentialsX 2.22.0 (to 26.1.2), CoreProtect 24.1 (to 26.2), Dynmap (stale since 1.21.4).
  Both EssentialsX and CoreProtect run on 26.3 from dev builds (pitfall 19). **Test on a copy** before upgrading a live server.
- **Lag clearing:** the original ClearLagg is dead on 26.x. Use **ClearLaggEnhanced** (Modrinth `clearlaggenhanced`, 26.10.2 lists 26.3,
  `/lagg`). Tune it before going live (pitfall 22).
- **spark is bundled in Paper** (`/spark tps`, `/spark profiler`). Don't install the plugin jar too.

Core stack for a public SMP: LuckPerms, EssentialsX, CoreProtect, a claims plugin (GriefPrevention
or HuskClaims), WorldGuard (spawn), Chunky, BlueMap, DiscordSRV, an anti-cheat (Grim is the free
modern option), and a VPN/alt check if public.

Fabric server-side perf: **Lithium, FerriteCore, C2ME, Krypton, ServerCore, ModernFix** (ModernFix still has no 26.3 build:
Fabric stops at 1.20.1, NeoForge at 26.1.2, as of 2026-11-01).
NeoForge: Lithium now ships NeoForge builds; FerriteCore, ModernFix. Client-only mods (Sodium,
Embeddium, EntityCulling, Iris) **do not belong in a server `mods/` folder**. They crash it or do nothing.

---

## 7. Networking & security

- **Ports:** 25565/tcp Java, 19132/udp Geyser, map web UI (BlueMap 8100, Dynmap 8123) behind a reverse proxy.
  RCON 25575 and the management API: **localhost only**, use an SSH tunnel.
- **Domain:** `A mc.example.com → IP`; non-default port needs `SRV _minecraft._tcp.mc 0 5 25566 mc.example.com.`
- **No port forward / CGNAT:** playit.gg (free, custom domains) or Tailscale/ZeroTier for private groups.
- **Simple Voice Chat (proximity voice):** plugin `voicechat` (Modrinth `simple-voice-chat`, loader `bukkit`; take the newest
  *release*, its newest builds are often betas). It needs its own **UDP** port (default 24454) forwarded on the router and
  firewall; never 25565 (it clashes with query). Players install the client mod (Fabric/NeoForge/Forge/Quilt); it's optional.
  It checks `voicechat.listen/speak/groups` live on every packet, so LuckPerms or a plugin's permission attachment can gate it.
- **WSL2 (NAT) hosts: `netsh interface portproxy` forwards TCP only.** UDP ports (voice, Geyser 19132) need a UDP relay on
  Windows (one upstream socket per client, restarted at the current WSL IP by the same logon task that sets portproxy) plus an
  inbound UDP firewall rule and a program rule for the relay's python. Pattern: a small Python UDP relay plus a PowerShell
  logon task that re-reads the WSL IP and refreshes portproxy + the relay.
- **Prove a UDP port with a protocol reply, never `nc -u`** (UDP has no handshake, so "open" means nothing). `scripts/svcping.py
  <host> 24454` sends a real SVC ping. Test hop by hop: WSL → Windows loopback → LAN IP → public IP from OUTSIDE. Public-IP tests
  from inside the LAN depend on router hairpin NAT, so use `templates/external-port-probe.yml` (GitHub Actions runner) for the
  last hop, with TCP 25565 as the control.
- **DDoS:** TCPShield (free tier), OVH Game, Cloudflare Spectrum (paid). Use Velocity with
  `haproxy-protocol` when behind TCPShield.
- **Renting a dedicated box** (sizing by player count, live OVH stock/price checks, provider survey, how to present
  options): `references/dedicated-hosting.md`.
- **Run as a dedicated user, never root**, with a hardened systemd unit (`references/ops-templates.md`).
- **Offline-mode backends** must be firewalled to the proxy only.
- Whitelist private servers, keep `enforce-secure-profile=true`, op as few people as possible,
  use LuckPerms groups instead of op.
- Only download jars from official APIs/Modrinth/Hangar/GitHub releases. Random "free premium plugin"
  jars are a common malware vector.

## 8. Worlds, backups, maps

- **26.x world layout changed:** one `world/` folder with `world/dimensions/minecraft/{overworld,the_nether,the_end}`
  (verified on Paper 26.3). The old Bukkit `world_nether/` and `world_the_end/` folders are gone for new worlds,
  and existing ones are migrated on upgrade. Update backup scripts, Multiverse configs and map plugins
  that hard-code the old paths.
- **Pre-generate** before launch: `chunky radius 5000` then `chunky start` (pair with a world border).
- **Backups:** `scripts/backup.sh` (tested): `save-off` → `save-all flush` → archive → `save-on`. Run it every 6 h,
  **copy off-box**, and **test a restore** monthly. Cron + rclone in `references/ops-templates.md`.
- **Maps:** BlueMap (3D, light), squaremap (2D, lightest), Dynmap (heavy).
- **Resource/mining world with boosted ores and weekly reset:** `references/resource-world-setup.md`.
- **Corrupt chunk:** find coords in the crash log, open the world in MCA Selector, delete that chunk, or restore from backup.
- **See a build without a client:** `scripts/render_region.py` renders an isometric PNG of any box from region files and
  `--count` lists the real materials. Plugin-created worlds are under `world/dimensions/minecraft/<name>/region` on 26.x.
- **Installing a schematic someone sent for WorldEdit:**
  1. Inspect it first (gzip NBT). Root `Schematic` + `Materials: Alpha` + `Blocks`/`Data` byte arrays = legacy MCEdit;
     note Width/Height/Length and `WEOffset*` (where it lands relative to the paster).
  2. On a scratch server with the SAME WorldEdit jar: drop it in `plugins/WorldEdit/schematics/`, have an opped bot run
     `//schem load <file.ext>` (the FULL filename: the bare name fails with "Invalid value for <schematic>"; the `[L]` in
     `//schem list` is the clickable Load button, not a legacy flag), `//limit -1`, `//paste -a`, then
     `//schem save <name> sponge.3` to get a modern `.schem`.
  3. `save-all flush`, render the paste + `--count` the materials to prove the legacy ids mapped to sensible blocks.
  4. Install only the converted `<name>.schem` on live (one file per base name, mode 644), back up the original elsewhere.
  5. Tell the builder: `//schem load <name>.schem`, `//paste -a` (skips air), `//undo`; where it lands (min corner = their block
     position + `Metadata.WEOffsetX/Y/Z`, max = min + size-1; compute it from the metadata, never from guesses), its size, lag
     warning, and notable blocks (bedrock can't be mined in survival).
  6. **Big schematics (more than about 5M positions W×H×L) need FAWE before anyone pastes.** Plain WorldEdit pastes synchronously
     on the main thread and freezes the server (the watchdog fires and players drop). Install FastAsyncWorldEdit (it `provides: [WorldEdit]`,
     so WorldGuard and CoreProtect keep working). On a ~4 GB heap, set `queue.parallel-threads: 4` and `queue.target-size: 64`, because the
     defaults run the heap out of memory. Add a CoreProtect per-world `plugins/CoreProtect/<world>.yml` containing `worldedit: false` for
     build worlds. Rehearse on scratch with CoreProtect installed and a live-sized heap.

## 9. Troubleshooting

| Symptom | Cause → fix |
|---|---|
| `requires running the server with Java 25` / `UnsupportedClassVersionError (class file 69)` | Wrong Java. Use the JDK 25 path explicitly |
| `Can't keep up!` only on first boot | Worldgen. Ignore, or pre-generate |
| Constant low TPS | `/spark profiler start --timeout 60` → read the flame graph; usually entities, hoppers, redstone, or one plugin |
| Lag spikes every few minutes | Autosave. Lower `max-auto-save-chunks-per-tick`; `sync-chunk-writes=false` |
| Random 40-70 ms spikes on an idle server | Run the spike profile (`--only-ticks-over 25`) and check whether the systemd MemoryMax is pushing the JVM into swap. Procedure: `references/performance-tuning.md` "Investigation procedure" |
| Rising memory then GC pauses | `/spark heapsummary`. Look for leaking plugins, force-loaded chunks, item frames/armor-stand farms |
| `Failed to verify username` | `online-mode` mismatch or Mojang auth outage; behind Velocity check forwarding secret/mode |
| `Outdated server/client` | Client version ≠ server. Add ViaVersion (+ViaBackwards) to accept other versions |
| Kicked for flying on modded | `allow-flight=true` |
| `pvp=false` ignored | Removed in 1.21.9. `/gamerule pvp false` |
| Old gamerule names fail | snake_case since 1.21.11 (`keep_inventory`) |
| Plugin "not compatible" after upgrade | Check `scripts/mc.py plugins <ver> <slug>`, Hangar, or the author's GitHub; keep the old server until all critical plugins are green |
| Scripts download nothing from Paper | Using dead `api.papermc.io/v2`. Switch to Fill v3 |
| Frozen after `//paste` (RCON times out, watchdog dump) | Synchronous WorldEdit paste of a huge clipboard. `jcmd <pid> Thread.print` to confirm; if nothing has saved since, kill + restart reverts cleanly. Prevent with FAWE (§8 schematic step 6) |
| Server killed with no log | OOM-killer (`dmesg`/`journalctl -k`). Heap too close to host RAM |
| `pgrep -f`/`pkill -f <jar>` kills your own shell | The pattern matches your command line too. Find the PID via `pgrep -x java` + `/proc/PID/cmdline` |

## 10. Pitfalls (hard-won)

1. **Never upgrade a live world in place.** Copy it, upgrade the copy, check plugins and spawn and a few builds, then swap. Version jumps are one-way.
2. **Pin versions** in Docker/scripts. `LATEST` silently upgrades worlds.
3. **Modrinth returns other loaders' builds** unless you filter `loaders=["paper"]`. You'll "find" a NeoForge jar for a Paper server.
4. Hangar `platformDependencies` lists can be ranges (`1.8-26.3`); read them before declaring something incompatible.
5. **LuckPerms' ~11 KB loader jar from luckperms.net is normal.** Modrinth ships the full jar.
6. **Vault is unmaintained.** Use VaultUnlocked (drop-in).
7. **GravesX broke on Paper 1.21.11.** AxGraves works (and lists 26.3).
8. `-Xms` = `-Xmx`, never more than host RAM minus ~2 GB plus page cache.
9. Never `kill -9` a responsive server. Use `stop` or SIGTERM, then wait for "All RegionFile I/O tasks to complete". The only exception
   is a hung main thread that ignores `stop`: take a thread dump first, then kill it. That loses everything since the last save, which is
   a clean revert of a runaway paste.
10. Hybrid mod+plugin servers are unstable. Don't sell them to clients.
11. SRV records don't work for Bedrock; Geyser players need IP:port.
12. Folia's 26.3 builds reached the STABLE channel on 2026-11-15 (build 8), but plugin support is the real gate: every plugin must
    declare `folia-supported: true` in plugin.yml or it refuses to load. Audit the plugin list before promising Folia.
13. **RCON binds 0.0.0.0** (verified on 26.3, no bind option). Firewall 25575 or leave `enable-rcon=false`.
14. `/gamerule keepInventory` now fails with *Incorrect argument for command*. Use `keep_inventory` (verified).
15. **Verify a plugin actually reads a config file before trusting it.** Hand-written "configs" in invented formats
    (`LuckPerms/default-permissions.yml`, a `resource-world.yml` for Multiverse) load nothing. Check the log and the plugin's real data store.
16. **LuckPerms replies asynchronously, so RCON gets no output.** Verify with `lp export <file> --without-users` and read the json.gz.
17. **Multiverse 5 destructive commands** (`mv regen`, `mv delete`) need `/mv confirm <3-digit OTP>` even over RCON.
    Parse `confirm (\d+)` from the reply and send it. It works across separate RCON connections.
18. **A datapack overriding `minecraft:` worldgen changes every world.** Paper shares datapacks across worlds.
    For a per-world ore boost use a BlockPopulator plugin attached on `WorldInitEvent` (plugin.yml `load: STARTUP`).
    Baseline on 26.3: about 25 diamond ore blocks per chunk in vanilla, not 4.
19. **Release lagging the MC version?** EssentialsX: official dev builds at `ci.ender.zone/job/EssentialsX/lastSuccessfulBuild`.
    CoreProtect: build master with Maven and `-Dproject.branch=development` (a blank branch refuses to start).
20. **BlueMap on 26.x:** nether/end map configs need `world: "world"` + `dimension: "minecraft:the_nether"` (the old folders are gone).
21. **Playtime rank-ups:** use PlayTimeManager goals (time requirement → `group.<tier>` reward), not cron scripts reading its DB.
22. **Entity-clearing plugins delete player property with their defaults.** Before the first start, extract the jar's ymls into
    `plugins/<Plugin>/`, edit them (the plugin keeps existing files), then boot. For a friendly SMP: protect passive mobs, named/tamed/
    leashed mobs; whitelist placed entities (boats, minecarts, paintings, frames, armor stands, display/interaction entities); add an
    **item whitelist** for valuables AND any item that carries plugin data (box/home items, shulkers), because a cleared item is gone for
    good; turn off spawner slow-downs (they nerf farms); raise per-chunk animal/villager caps; send warnings to CHAT if another plugin
    owns the action bar. **Verify live:** forceload a test area, `summon` one tagged entity/item per case (junk, hostile, each protected
    kind), run the manual clear (`lagg clear`), then `execute if entity @e[tag=<case>]` per case, and re-count display entities in other worlds.
24. **A systemd `MemoryMax` below the JVM footprint pushes the server into swap** (cgroup limit, not host RAM). Footprint =
    heap + ~2.5-3 GB native (metaspace, threads, direct buffers, Netty) + page cache. Check `memory.events` (max count), `memory.stat`
    anon/file and `VmSwap` of the java PID. Size MemoryMax = heap + 5G, add `MemorySwapMax=1G`, `vm.swappiness=10`.
25. **Profile spikes with `spark profiler --only-ticks-over 25`** and steady load with `--ignore-sleeping`; the `--thread *` view is
    wall-clock (every thread 100%). `spark tickmonitor --threshold-tick N` reports the tick INTERVAL incl. sleep: it spams 50 ms lines.
26. **`World#locateNearestBiome` can run async** (pure climate-noise sampling on Paper 26.3). Plugins that call it on the main thread
    in a loop (RTP caches) cause 40-70 ms spikes; move it to a worker thread and continue on the main thread.
27. **Backups: `BACKUP_MODE=restic scripts/backup.sh`** pipes one tar stream into restic (`--stdin`): content-defined chunking dedups
    region files, so 6-hourly runs cost MBs instead of a full archive each. Install `zstd` for tar mode (else single-thread gzip).
    Pre-generation (Chunky) + BlueMap: set the map's `min-inhabited-time` (e.g. 100) or BlueMap renders every pre-generated chunk.

23. **Server economies leak money through recipes, not just prices.** Audit every shop as a graph: buy inputs -> craft/smelt/brew
    -> sell output, buy in one plugin -> sell in another, and AFK faucets (claim-block selling, mob-farm drops). Price crafted items
    from their inputs (min of gathered value and recipe cost x small premium, container ingredients like buckets count only their
    contents), sell rounded down / buy rounded up, keep ONE sell path, and re-audit after every MC version (recipes change). Recipes and
    tags: `unzip paper-<ver>.jar data/minecraft/recipe/* data/minecraft/tags/item/*`; item registry: `--reports` via the data generator,
    run from the server dir (it needs the bundler's `libraries/`).

Everything above was proven on a live 17-plugin Paper 26.3 SMP.

## Verification checklist
1. Process up with the right Java: `ps -o args= -p $(pgrep -x java)` shows the JDK 25 path.
2. `logs/latest.log` has `Done (`, with no `ERROR` during plugin enable.
3. Port open: `ss -tlnp | grep 25565`. From outside: a real client or `mcstatus <host> status`. Voice (UDP): `ss -ulnp | grep 24454`,
   then `scripts/svcping.py` from outside (§7).
4. `/spark tps` ≈ 20 and MSPT < 50 with players on.
5. A backup ran **and** a test restore booted.
6. systemd unit enabled and restarts on crash (`systemctl status`).

## Maintaining this skill (refresh procedure)
When asked to update or improve this skill, or when a new drop lands, re-verify instead of editing from memory:
1. `mc.py versions` and `mc.py plugins <newVER> <slugs...>`. Rewrite §1 snapshot tables and the plugin-compat reference
   (currently `references/plugin-compat-26.3.md`) from that output. Rename it to the new version; don't add a second one.
2. Boot a throwaway server: `mc.py download paper <ver> $TMPDIR/mctest`, set `server-port`/`rcon.port` to spare ports,
   and start it as a tracked background process (not `nohup ... &`). Confirm `Done (`, read the generated
   `server.properties` for added or removed keys, and dump config defaults with
   `scripts/config-defaults.py config/paper-world-defaults.yml <key or dotted.path...>` before quoting any default
   (it exits non-zero when nothing matched, so a typo can't look like "no such option").
3. Exercise the scripts against it: `mc.py rcon "list" "spark tps" "gamerule <rule>"` and `backup.sh` once with the
   server live and once stopped. Then `mc.py rcon stop` and delete the scratch dir.
4. Fix wrong sentences in place, and remove dead advice (obsolete flags/mods/APIs) instead of appending
   "update:" notes. Mark anything you couldn't verify as unverified.
5. Answering "what's the latest Minecraft version": trust the Mojang manifest (`mc.py versions`) over
   search snippets. Fan wikis and blogs lag behind or mix up Java and Bedrock numbers.

## Skill files
- `scripts/config-defaults.py`: dotted key paths + defaults from generated YAML configs (verify tuning advice)
- `scripts/mc.py`: live versions, checksum-verified downloads, plugin compatibility lookup, stdlib RCON client (all tested 2026-11-01).
  NeoForge versions are sorted numerically (its maven-metadata is in publish order across MC lines, so `<release>` can be an
  older line), and Fill projects whose head is a -SNAPSHOT also report `newest_release` (what `download` picks).
- `scripts/backup.sh`: hot/cold world backup with RCON save-off/flush, zstd/gzip, rotation (tested live on Paper 26.3)
- `scripts/render_region.py`: isometric PNG render + block census of a box from 26.x region files (handles all palette encodings)
- `scripts/svcping.py`: Simple Voice Chat UDP ping (stdlib, any OS); proves the voice port end to end (tested live, SVC 2.6.25)
- `templates/external-port-probe.yml`: throwaway GitHub Actions workflow for an outside-the-LAN TCP + voice-port check
- `references/api-endpoints.md`: every upstream API, response shapes, gotchas
- `references/plugin-compat-26.3.md`: plugin support matrix for 26.3 (Modrinth/Hangar listing data)
- `references/paper-1.21.11-plugin-matrix.md`: runtime-tested matrix for 1.21.11 (live SMP)
- `references/upgrade-to-26x.md`: 1.21.x → 26.x upgrade playbook
- `references/performance-tuning.md`: full annotated Paper/Spigot/Bukkit tuning
- `references/ops-templates.md`: systemd unit, backup script, firewall rules
- `references/dedicated-hosting.md`: choosing, pricing and verifying stock for a rented dedicated machine
- `references/resource-world-setup.md`: boosted-ore mining world with weekly reset
