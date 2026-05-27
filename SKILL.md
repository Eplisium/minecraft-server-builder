---
name: minecraft-server-builder
description: "Comprehensive Minecraft server builder and knowledge base — covers all server types (Vanilla, Paper, Fabric, Forge, NeoForge, Purpur, Folia, Velocity), modpack deployment (CurseForge, Modrinth, FTB), Docker, performance tuning, security, networking, world management, monitoring, and troubleshooting. Current for Minecraft 26.x / 1.21.x (May 2026)."
tags: [minecraft, gaming, server, paper, fabric, forge, neoforge, purpur, docker, modpack, performance, security, networking]
platforms: [linux, macos, windows]
version: 1.0.0
author: Eplisium, Hermes Agent
created_by: agent
metadata:
  hermes:
    tags: [minecraft, gaming, server, paper, fabric, forge, neoforge, purpur, docker, modpack, performance, security, networking]
---

# Minecraft Server Builder — Complete Guide

Everything you need to set up, configure, optimize, and manage Minecraft servers. Covers every major server type, modpack platform, deployment method, and production-hardening technique.

## When to Use This Skill

- Setting up any Minecraft server (Vanilla, modded, plugin-based, proxy)
- Choosing the right server software for a use case
- Deploying modpacks from CurseForge, Modrinth, or FTB
- Performance tuning and lag troubleshooting
- Security hardening and DDoS protection
- Networking (port forwarding, domains, tunneling)
- Docker-based deployment
- World management (pre-generation, backups, maps)
- Monitoring and diagnostics

## Quick Decision Guide

**"What server software should I use?"**

| Use Case | Server Software | Why |
|----------|----------------|-----|
| Vanilla SMP with friends | **Paper** | Drop-in replacement, massive perf boost, plugin support |
| Modded content (Create, Mekanism) | **NeoForge** (1.20.2+) or **Forge** (≤1.20.1) | Mod ecosystem requires it |
| Lightweight modded (optimization mods) | **Fabric** + Lithium/Phosphor | Best perf with mod flexibility |
| Large public server (50+ players) | **Paper** or **Purpur** | Proven at scale, extensive tuning |
| Massive server (200+ players) | **Folia** (regionized multithreading) | Only option that scales horizontally |
| Network of servers (lobbies, minigames) | **Velocity** proxy + Paper backends | Modern, fast, secure proxy |
| Cracked/offline server | **Paper** + **AuthMe** | Offline auth with proper security |
| Creative/building server | **Paper** + **FAWE** | FastAsyncWorldEdit for large edits |
| Hybrid (mods + plugins) | Avoid if possible; **Magma** or **Arclight** if forced | Notoriously unstable |

---

## 1. Minecraft Version Landscape (May 2026)

### Current Versions

| Track | Version | Notes |
|-------|---------|-------|
| **Latest Release** | **26.1.2** | New versioning (dropped "1." prefix) |
| **Latest Snapshot** | 26.2-pre-1 | Next major update in development |
| **Previous Stable** | 1.21.11 | Last of the 1.21.x line |

**Version history:** 1.20.x → 1.21.x → **26.x** (new scheme as of early 2026)

### Live Version Checking APIs

These are read-only API endpoints the agent can query to check current versions:

- **Mojang version manifest:** `https://launchermeta.mojang.com/mc/game/version_manifest_v2.json` — contains `latest.release` and `latest.snapshot` fields
- **Paper builds:** `https://api.papermc.io/v2/projects/paper` — lists all version groups and versions
- **Paper specific builds:** `https://api.papermc.io/v2/projects/paper/versions/{VERSION}/builds` — get latest build number, then download at `/downloads/paper-{VERSION}-{BUILD}.jar`
- **Purpur builds:** `https://api.purpurmc.org/v2/purpur/{VERSION}` — has `builds.latest` field
- **Velocity proxy:** `https://api.papermc.io/v2/projects/velocity` — version list
- **NeoForge versions:** `https://maven.neoforged.net/releases/net/neoforged/neoforge/maven-metadata.xml` — XML with version entries
- **Fabric versions:** `https://meta.fabricmc.net/v2/versions/game` — JSON array with `version` and `stable` fields

### Java Version Requirements

| MC Version | Java Required | Recommended |
|-----------|--------------|-------------|
| 1.16 and below | Java 8 | Java 8 |
| 1.17 | Java 16+ | Java 17 |
| 1.18 – 1.20.4 | Java 17+ | Java 17 |
| 1.20.5+ / 26.x | Java 21+ | Java 21 |

Install via package manager: `openjdk-21-jre-headless` (Ubuntu/Debian) or equivalent. Verify with `java -version`. Use `update-alternatives --config java` if multiple versions are installed.

---

## 2. Server Software Comparison

### Plugin-Based Servers (Bukkit/Spigot API)

| Server | Parent | Focus | MC Versions | Download |
|--------|--------|-------|-------------|----------|
| **Paper** | Spigot | Performance + compatibility | 1.7 – 26.x | papermc.io |
| **Purpur** | Paper | Extra features + config options | 1.19 – 26.1.2 | purpurmc.org |
| **Pufferfish** | Paper | Maximum performance | 1.17 – 1.21.x | pufferfish.host |
| **Leaves** | Paper | Bug fixes + optimizations | 1.19 – 1.21.x | leavesmc.org |
| **Folia** | Paper | Regionized multithreading | 1.19 – 1.21.11 | papermc.io/folia |
| **Spigot** | CraftBukkit | Legacy, still maintained | 1.8 – 1.21.x | spigotmc.org |

**Paper** is the default recommendation for almost all servers. Drop-in replacement for Spigot/Vanilla with massive performance improvements and 40K+ plugins.

**Purpur** adds extra config toggles (rideable mobs, configurable tps) on top of Paper — use it for more gameplay customization without plugins.

**Folia** is Paper with regionized multithreading — each chunk region ticks independently. Required for 200+ concurrent players. Note: many plugins are incompatible.

### Mod-Based Servers (Modloader API)

| Server | Focus | MC Versions | Download |
|--------|-------|-------------|----------|
| **NeoForge** | Community Forge fork, actively developed | 1.20.2 – 26.x | neoforged.net |
| **Forge** | Original modding platform | 1.1 – 1.20.1 | minecraftforge.net |
| **Fabric** | Lightweight, fast updates | 1.14 – 26.x | fabricmc.net |

**NeoForge vs Forge:** For MC 1.20.2+, use NeoForge — the modding ecosystem migrated. Forge is frozen at 1.20.1.

**Fabric** is lighter and updates faster. Best for optimization mods (Lithium, Phosphor, Starlight).

**NeoForge and Fabric are incompatible** — mods target one or the other.

### Proxy Servers (Network Frontends)

| Server | Focus | Download |
|--------|-------|----------|
| **Velocity** | Modern, fast, secure proxy | papermc.io/velocity |
| **BungeeCord** | Legacy proxy, wide plugin support | github.com/SpigotMC/BungeeCord |
| **Waterfall** | BungeeCord fork with perf fixes | papermc.io |

**Velocity** is the recommended proxy. Faster, more secure than BungeeCord.

### Download URLs

- **Paper:** `https://api.papermc.io/v2/projects/paper/versions/{VER}/builds/{BUILD}/downloads/paper-{VER}-{BUILD}.jar`
- **Purpur:** `https://api.purpurmc.org/v2/purpur/{VER}/latest/download`
- **Velocity:** `https://api.papermc.io/v2/projects/velocity/versions/{VER}/builds/{BUILD}/downloads/velocity-{VER}-{BUILD}.jar`
- **Fabric installer:** `https://maven.fabricmc.net/net/fabricmc/fabric-installer/{VER}/fabric-installer-{VER}.jar`
- **NeoForge:** Downloads page at `https://neoforged.net/downloads/`

---

## 3. Setup Walkthrough

### 3.1 Paper / Purpur (Recommended for Most Servers)

1. Create server directory (e.g. `~/minecraft-server`)
2. Download Paper JAR from the PaperMC API (see download URLs above)
3. Run first launch: `java -Xms4G -Xmx4G -jar paper.jar nogui` — this generates files then exits
4. Accept EULA: write `eula=true` to `eula.txt`
5. Configure `server.properties` (see section 4)
6. Launch: `java @user_jvm_args.txt -jar paper.jar nogui`

### 3.2 Fabric Server

1. Download Fabric installer JAR from fabricmc.net
2. Install server: `java -jar fabric-installer.jar server -dir ./server -mcversion {VER} -loader {LOADER_VER} -downloadMinecraft`
3. Accept EULA in `server/eula.txt`
4. Add server-side optimization mods to `server/mods/`: Lithium, Starlight, FerriteCore, ModernFix
5. Launch: `java -Xms4G -Xmx4G -jar fabric-server-launch.jar nogui`

### 3.3 NeoForge / Forge Server

1. Download NeoForge installer from neoforged.net/downloads
2. Install: `java -jar neoforge-installer.jar --installServer`
3. Accept EULA
4. Add mods to `mods/` folder
5. Launch via the generated `run.sh` script

The installer creates a run script. NeoForge uses: `java @user_jvm_args.txt @libraries/net/neoforged/neoforge/VERSION/unix_args.txt nogui`

### 3.4 Docker Deployment (itzg/minecraft-server)

The most popular MC Docker image (1B+ pulls), supports all server types.

**docker-compose.yml pattern:**
```yaml
services:
  mc:
    image: itzg/minecraft-server
    ports: ["25565:25565"]
    environment:
      EULA: "TRUE"
      TYPE: "PAPER"        # VANILLA, PAPER, SPIGOT, FABRIC, FORGE, NEOFORGE, PURPUR
      VERSION: "1.21.11"
      MEMORY: "4G"
      DIFFICULTY: "hard"
      MAX_PLAYERS: "20"
      VIEW_DISTANCE: "10"
      SIMULATION_DISTANCE: "8"
      ONLINE_MODE: "TRUE"
    volumes:
      - ./data:/data
    restart: unless-stopped
```

For modded: set `TYPE: "FORGE"` + `FORGE_VERSION: "47.3.0"` or `TYPE: "FABRIC"` + `FABRIC_LAUNCHER_VERSION`.

Manage with `docker compose up -d`, `docker compose logs -f mc`, `docker compose exec mc rcon-cli say "Hello"`.

### 3.5 Modpack Deployment

#### CurseForge

Most modpacks have a "Server Files" download on their CurseForge page. Download the ZIP, extract, find `startserver.sh`, run it with `INSTALL_ONLY=true` to install without launching, accept EULA, then launch.

For ATM-style packs: `ATM10_INSTALL_ONLY=true bash startserver.sh`

#### Modrinth

Modrinth API at `https://api.modrinth.com/v2/` — search mods/modpacks, get versions, download files. No auth needed for reads (100 req/min limit).

#### CLI Modpack Managers

- **packwiz** (Go): `go install github.com/packwiz/packwiz@latest` — TOML-based modpack management, supports Modrinth and CurseForge sources
- **ferium** (Rust): `cargo install ferium` — fast mod manager, profile-based

---

## 4. Server Configuration

### 4.1 server.properties (Key Settings)

```properties
# Network
server-port=25565
network-compression-threshold=256
rate-limit=0

# Players
max-players=20
white-list=false
enforce-whitelist=true
player-idle-timeout=30

# World
level-name=world
gamemode=survival
difficulty=hard
pvp=true
spawn-protection=16

# Performance
view-distance=10
simulation-distance=8
max-tick-time=60000

# Security
online-mode=true
enforce-secure-profile=true

# Modded essentials
allow-flight=true               # REQUIRED for modded (jetpacks, flying mounts)
max-tick-time=180000            # Higher for modded worldgen
```

### 4.2 bukkit.yml Tuning

```yaml
spawn-limits:
  monsters: 70          # Reduce for performance
  animals: 10
  water-animals: 5
  water-ambient: 20
  ambient: 1            # Bats — 0 if not needed

ticks-per:
  animal-spawns: 400
  monster-spawns: 1

chunk-gc:
  period-in-ticks: 400
```

### 4.3 spigot.yml Tuning

```yaml
entity-activation-range:
  animals: 24           # Default 32 — reduce for perf
  monsters: 32
  misc: 8               # Items, XP orbs
  villagers: 24         # Don't go below 16 (trading breaks)
  flying-monsters: 32

merge-radius:
  exp: 4.0              # Default 3.0 — increase to reduce entities
  item: 3.0             # Default 2.5

hopper:
  check: 1              # Increase to 4-8 for perf (slower hoppers)
```

### 4.4 paper-global.yml / paper-world-defaults.yml

Paper has the most impactful tuning:

```yaml
# paper-world-defaults.yml
chunks:
  auto-save-interval: 6000
  delay-chunk-unloads-by: 10s
  max-auto-save-chunks-per-tick: 8

collisions:
  enable-player-collisions: false

environment:
  optimize-explosions: true         # HUGE perf boost

entities:
  spawning:
    per-player-mob-spawns: true

misc:
  update-pathfinding-on-block-update: false   # MAJOR perf boost
  lag-compensate-block-breaking: true
```

### 4.5 Velocity Proxy Config (velocity.toml)

Key settings for a Velocity proxy configuration:
- **bind**: Listen address and port (default 25565)
- **motd**: Server list MOTD with color codes
- **online-mode**: true for Mojang authentication
- **servers**: Map of backend server names to their localhost addresses and ports
- **try**: Ordered list of servers to attempt connection (lobby first)
- **advanced.connection-timeout**: 5000ms
- **advanced.login-ratelimit**: 3000ms between login attempts
- **forced-hosts**: Map domains to backend server lists for virtual hosting

---

## 5. JVM Performance Tuning

### Aikar's Flags (G1GC — Recommended for Most Servers)

```
-Xms4G -Xmx4G
-XX:+UseG1GC
-XX:+ParallelRefProcEnabled
-XX:MaxGCPauseMillis=200
-XX:+UnlockExperimentalVMOptions
-XX:+DisableExplicitGC
-XX:+AlwaysPreTouch
-XX:G1NewSizePercent=30
-XX:G1MaxNewSizePercent=40
-XX:G1HeapRegionSize=8M
-XX:G1ReservePercent=20
-XX:G1HeapWastePercent=5
-XX:G1MixedGCCountTarget=4
-XX:InitiatingHeapOccupancyPercent=15
-XX:G1MixedGCLiveThresholdPercent=90
-XX:G1RSetUpdatingPauseTimePercent=5
-XX:SurvivorRatio=32
-XX:+PerfDisableSharedMem
-XX:MaxTenuringThreshold=1
-Dfile.encoding=UTF-8
-Dio.netty.allocator.type=pooled
```

### ZGC (Java 21+ — For 16GB+ Heaps)

Near-zero pause times. Best for large servers.

```
-Xms16G -Xmx16G
-XX:+UseZGC
-XX:+ZGenerational
-XX:+AlwaysPreTouch
-XX:+DisableExplicitGC
-XX:+PerfDisableSharedMem
```

### RAM Allocation Guide

| Players | Vanilla | Paper | Modded (100-200 mods) | Modded (200-350+ mods) |
|---------|---------|-------|----------------------|------------------------|
| 2-5 | 2GB | 2GB | 6-8GB | 10-16GB |
| 10-20 | 4GB | 3GB | 8-12GB | 16-24GB |
| 30-50 | 6GB | 4-6GB | 12-16GB | 24-32GB |
| 50-100 | 8GB | 6-8GB | Not recommended | Not recommended |
| 100+ | 8-16GB | 8-12GB | Use Folia | Use Folia |

**Rules:**
- Always set `-Xms` equal to `-Xmx`
- Never allocate more than ~50% of system RAM
- Leave room for OS file cache (MC does heavy I/O)

---

## 6. Networking & Security

### 6.1 Firewall Rules

Allow TCP port 25565 (Java), UDP 19132 (Bedrock), TCP 8123 (web map). Rate-limit new connections to prevent floods (iptables hashlimit: 3/sec per source IP). Restrict RCON (port 25575) to management IPs only.

### 6.2 SRV Records (Custom Domains)

DNS SRV record: `_minecraft._tcp.play IN SRV 0 5 25565 mc.yourdomain.com.`

The target hostname needs an A record pointing to the server IP. SRV records are not supported on Bedrock Edition.

### 6.3 DDoS Protection

| Service | Cost | Notes |
|---------|------|-------|
| **TCPShield** | Free tier | MC-optimized, ~5-20ms latency |
| **Cloudflare Spectrum** | Paid | Enterprise-grade |
| **OVH Game** | Free with OVH hosting | Built-in game filtering |
| **PlayIt.gg** | Free / Paid | Also handles tunneling |

### 6.4 Tunneling (No Port Forwarding)

**PlayIt.gg** is the recommended free option — creates a tunnel from your local server to their global network. Works behind CGNAT and double NAT. Supports custom domains via CNAME. Download from playit.gg/downloads.

Alternative tunneling tools (not recommended for production) have connection limits and random URLs — use PlayIt.gg instead for a reliable free option.

**ZeroTier / Tailscale** — P2P VPN approach where all players install a client. Good for private friend servers.

### 6.5 Security Hardening

**Systemd service hardening** — create a service unit file for the minecraft user with security options:
- Run as dedicated `minecraft` user (never root)
- Set `NoNewPrivileges=true`, `ProtectHome=true`, `ProtectSystem=strict`
- Set `ReadWritePaths` to only the server directory
- Enable `PrivateTmp=true`, `ProtectKernelTunables=true`

**RCON security:**
- Never expose RCON port to the internet
- Use SSH tunnel for remote access: `ssh -L 25575:localhost:25575 user@server`
- Use strong passwords (RCON transmits in plaintext)
- Install mcrcon for CLI access

**VPN/Proxy detection** for ban evasion prevention:
- **IPQualityScore** — 5,000 free lookups/month
- **Proxycheck.io** — 1,000 free lookups/day
- Plugin: **AntiVPN** (Spigot) — auto-kicks detected VPN users

### 6.6 Network Tuning (sysctl)

Linux kernel network parameters for `/etc/sysctl.d/99-minecraft.conf`:
- `net.core.rmem_max` and `net.core.wmem_max`: 16777216
- `net.core.somaxconn`: 4096
- `net.ipv4.tcp_max_syn_backlog`: 4096
- `net.ipv4.tcp_tw_reuse`: 1

---

## 7. Essential Plugins & Mods

### Paper/Spigot Plugins (Most Servers Need These)

| Category | Plugin | Purpose |
|----------|--------|---------|
| **Permissions** | LuckPerms | Industry standard, web editor |
| **Core** | EssentialsX | Home, teleport, kits, jails |
| **Protection** | CoreProtect | Log + rollback all block changes |
| **Protection** | GriefPrevention | Player land claims |
| **Protection** | WorldGuard | Region protection, flags |
| **Anti-Cheat** | Vulcan | Best modern anti-cheat |
| **Backup** | DriveBackupV2 | Auto-backup to Google Drive/S3 |
| **Performance** | Spark | TPS profiler, flame graphs, memory analysis |
| **Performance** | Chunky | World pre-generation |
| **Economy** | Vault | Economy abstraction layer |
| **Admin** | WorldEdit / FAWE | Building tools |
| **Admin** | LiteBans | Ban management |
| **Chat** | DiscordSRV | Discord ↔ MC chat bridge |
| **Map** | BlueMap | 3D web map (lighter than Dynmap) |

### Fabric Optimization Mods (Server-Side)

| Mod | Purpose |
|-----|---------|
| **Lithium** | General game optimization |
| **Starlight** | Lighting engine rewrite |
| **FerriteCore** | Memory optimization |
| **ModernFix** | Memory + load time |
| **Noisium** | Faster world generation |
| **VMP** | Networking optimization for many players |

### Forge/NeoForge Optimization Mods

| Mod | Purpose |
|-----|---------|
| **Embeddium** | Rendering optimization |
| **FerriteCore** | Memory optimization |
| **EntityCulling** | Skip rendering entities behind walls |
| **Canary** | General optimization |
| **Starlight** | Lighting engine |

---

## 8. World Management

### 8.1 Pre-Generation (Chunky)

Pre-generate chunks to prevent lag from on-demand generation:

```
chunky world world
chunky shape circle
chunky center 0 0
chunky radius 5000
chunky start
chunky progress
```

Best practices: Run before launch or during off-hours. 5000-10000 block radius for most servers. Use `chunky silent` to reduce console spam.

### 8.2 Backup Strategy

Create a backup script that:
1. Sends `save-off` and `save-all` via mcrcon
2. Creates a compressed tar.gz of the world directory
3. Sends `save-on` to re-enable saves
4. Rotates old backups (keep last 10-24)

Schedule via cron: every 6 hours is a good default.

### 8.3 Web Maps

| Tool | Type | Server Impact | Notes |
|------|------|--------------|-------|
| **BlueMap** | 3D | Very Low | Recommended — modern, incremental |
| **Dynmap** | 2D/3D | Medium-High | Mature, many addons |
| **SquareMap** | 2D | Very Low | Lightweight |

### 8.4 Custom Terrain

| Tool | Type | Notes |
|------|------|-------|
| **Terra** | Engine | YAML-configured biomes, structures |
| **Iris** | Engine | Scriptable terrain generation |
| **Biome Bundle** | Preset | 400+ pre-built biomes (uses OTG) |

---

## 9. Monitoring & Troubleshooting

### 9.1 Spark Profiler Commands

| Command | What it does |
|---------|-------------|
| `/spark tps` | Current TPS and MSPT |
| `/spark profiler start --timeout 30` | CPU flame graph |
| `/spark heapsummary` | Memory breakdown |
| `/spark entityreport` | Entity count by chunk |
| `/spark healthreport` | Overall health |
| `/spark tickmonitor` | Per-tick breakdown |

**Reading flame graphs:** Wide bars = time-consuming functions. Look for unexpected wide bars in entity processing, chunk loading, or plugin namespaces.

### 9.2 Common TPS Drop Causes

| Symptom | Likely Cause | Fix |
|---------|-------------|-----|
| TPS drops near areas | Entity/chunk overload | `/spark entityreport`, reduce entities |
| Periodic drops every 5min | Auto-save | Adjust `max-auto-save-chunks-per-tick` |
| Drops with many players | View distance | Lower `simulation-distance` |
| Gradual degradation | Memory/GC pressure | Check GC logs, tune GC |
| Redstone-related drops | Clock circuits | Paper's `optimize-explosions` |

### 9.3 Log Analysis Patterns

Key patterns to grep in `logs/latest.log`:
- `Can't keep up` — TPS drops, server overloaded
- `[ERROR]` — plugin errors
- `disconnect` — connection issues
- `OutOfMemoryError` — increase heap or fix leak

### 9.4 Memory Leak Detection

Add JVM flags: `-XX:+HeapDumpOnOutOfMemoryError -XX:HeapDumpPath=/path/to/dumps/`

Common leak sources: force-loaded chunks, entity tracking in plugins, hologram plugins, WorldEdit/FAWE large operations.

### 9.5 Corrupted Chunk Recovery

1. Find chunk coords from crash log (block_x / 16, block_z / 16)
2. Use MCA Selector (github.com/Toolbox4Minecraft/mcaselector) to inspect/delete the corrupt chunk
3. Or restore from backup

**Prevention:** Never kill -9 the server. Always use `stop` command. Use UPS for power protection.

---

## 10. Hardware Requirements

| Players | CPU | RAM | Storage | Notes |
|---------|-----|-----|---------|-------|
| 2-5 | 2 cores, 3GHz+ | 4GB | SSD 20GB | Home server |
| 10-20 | 4 cores, 3.5GHz+ | 8GB | SSD 50GB | Small community |
| 30-50 | 6+ cores, 4GHz+ | 16GB | NVMe 100GB | Medium community |
| 50-100 | 8+ cores, 4.5GHz+ | 32GB | NVMe 200GB | Consider Folia |
| 100+ | High clock, 8+ cores | 32-64GB | NVMe 500GB+ | Use Folia + Velocity |

**Key facts:**
- Single-thread CPU performance matters most — MC's main thread is the bottleneck
- SSD is mandatory — NVMe preferred, HDD causes TPS drops
- RAM beyond 16GB has diminishing returns
- Network: ~1-2 Mbps per player at 20 TPS

---

## 11. Cheat Sheets

### View Distance vs Simulation Distance

```
view-distance       → How far players SEE (rendered chunks)
simulation-distance  → How far the server SIMULATES (entities, redstone)

Strategy: view HIGH (visuals), simulation LOW (performance)

Low-end (2-4GB):   view=8,  sim=6
Mid-range (4-8GB): view=10, sim=8
High-end (16GB+):  view=16, sim=10
```

### Entity Activation Range

Entities outside these ranges don't tick AI (still visible):
- `animals: 24` — reduce for perf
- `monsters: 32` — need for combat
- `misc: 8` — items, XP orbs
- `villagers: 24` — don't go below 16

### Modded vs Plugin

| | Mods (Forge/Fabric/NeoForge) | Plugins (Paper/Spigot) |
|-|------------------------------|----------------------|
| New content | ✅ Blocks, items, mobs | ❌ API only |
| Client required | Usually yes | No |
| Performance | Lower | Higher |
| Install | `mods/` folder | `plugins/` folder |
| Best for | Content packs | Public SMP, networks |

---

## Pitfalls

1. **NEVER run as root** — create a dedicated `minecraft` user
2. **`allow-flight=true` is REQUIRED for modded** — jetpacks/flying mounts kick players otherwise
3. **Forge and Fabric are INCOMPATIBLE** — cannot mix
4. **`-Xms` must equal `-Xmx`** — prevents heap resizing pauses
5. **max-tick-time=180000+ for modded** — worldgen causes long ticks
6. **First startup is SLOW** (several minutes for modded) — don't panic
7. **"Can't keep up!" on first launch is normal** — settles after chunk gen
8. **online-mode=false requires enforce-secure-profile=false**
9. **Never kill -9** — always use `stop` to prevent world corruption
10. **Paper's `update-pathfinding-on-block-update: false`** — massive perf boost, safe for most
11. **Don't allocate >50% of system RAM** — MC needs OS file cache
12. **NeoForge replaced Forge for MC 1.20.2+** — don't use old Forge for new versions
13. **Hybrid servers (Magma, Arclight, Mohist) are unstable** — avoid in production
14. **SRV records don't work on Bedrock Edition**

---

## Verification Checklist

After setup, verify:
1. Server process running (`pgrep -fa java`)
2. Port 25565 listening (`ss -tlnp | grep 25565`)
3. Logs show "Done (Xs)!" — server ready
4. Firewall allows 25565/tcp
5. Client can connect via Multiplayer → Add Server
6. TPS healthy: `/spark tps` → 20.0
7. Backups present in backup directory

---

## References

- PaperMC: docs.papermc.io
- Purpur: purpurmc.org/docs
- Fabric: fabricmc.net/wiki
- NeoForge: docs.neoforged.net
- Velocity: velocitypowered.com/docs
- Spark: spark.lucko.me
- BlueMap: bluemap.bluecolored.de
- Chunky: github.com/pop4959/Chunky
- LuckPerms: luckperms.net
- Docker MC: github.com/itzg/docker-minecraft-server
- Modrinth API: docs.modrinth.com
- CurseForge API: docs.curseforge.com
- Aikar's Flags: docs.papermc.io/paper/aikars-flags
- MCA Selector: github.com/Toolbox4Minecraft/mcaselector
- PlayIt.gg: playit.gg
- TCPShield: tcpshield.com
