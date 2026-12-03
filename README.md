# 🎮 Minecraft Server Builder — Hermes Agent Skill

> A comprehensive knowledge base and builder skill for setting up, configuring, optimizing, and managing Minecraft servers. Covers every major server type, modpack platform, deployment method, and production-hardening technique.

**v2.2, verified on Minecraft 26.3 (Dec 2026)**: live-version script, checksum-verified downloads, tested RCON + hot/restic backup scripts, 26.x upgrade playbook, plugin compat matrix for 26.3, voice-chat/UDP port proofs, schematic installs (FAWE), datapack custom items, region renderer.

**Live snapshot (2026-12-03):** Java 26.3 release (26.4-rc-1 pre-release) · Paper 26.3 #273 · Folia 26.3 #30 (**STABLE** since 2026-11-15) · Purpur 26.3 #2661 · Velocity 4.3.1 · Fabric loader 0.20.1 · NeoForge 26.3.0.119 · Forge 66.1.9 · **Java 25 required** for 26.x. Run `scripts/mc.py versions` for today's numbers.

---

## 🚀 Install

```bash
# Full skill (SKILL.md + references/ + scripts/ + templates/)
hermes skills install Eplisium/hermes-skills/skills/gaming/minecraft-server-builder

# Or tap the whole collection
hermes skills tap add Eplisium/hermes-skills
```

> This repo is a standalone mirror of `skills/gaming/minecraft-server-builder` in
> [Eplisium/hermes-skills](https://github.com/Eplisium/hermes-skills), which is where changes land first.
> You can also clone this repo straight into `~/.hermes/skills/gaming/minecraft-server-builder`.

---

## 📋 What's Covered

### 🏗️ Server Software

| Type | Servers |
|------|---------|
| **Plugin-based** | Paper (default), Purpur, Folia |
| **Mod-based** | NeoForge, Forge (still maintained on 26.x), Fabric |
| **Proxy** | Velocity (modern forwarding) |
| **Retired / not recommended** | Spigot/CraftBukkit, BungeeCord/Waterfall (EOL), Pufferfish/Leaves (lag Paper), Starlight/Phosphor, hybrids for client work |

### 📦 Modpack Platforms

| Platform | Tools |
|----------|-------|
| **CurseForge** | Server packs, API, manual deployment |
| **Modrinth** | API integration, server packs |
| **FTB** | Feed The Beast launcher and server packs |
| **CLI Managers** | packwiz (Go), ferium (Rust) |

### ⚙️ Configuration

- `server.properties` — all key settings explained
- `bukkit.yml` — spawn limits, chunk GC
- `spigot.yml` — entity activation range, merge radius
- `paper-global.yml` / `paper-world-defaults.yml` — performance-critical tuning
- `velocity.toml` — proxy configuration

### 🚀 Performance Tuning

- **Aikar's Flags** — G1GC JVM tuning (copy-paste ready)
- **ZGC**: low-latency GC for very large heaps (generational-only on JDK 24+, so no `ZGenerational` flag)
- **RAM Allocation Guide** — table by player count and server type
- **View Distance vs Simulation Distance** — explained with recommended configs
- **Entity Activation Range** — per-entity-type tuning
- **Linux Kernel Tuning** — sysctl parameters for network optimization

### 🔒 Security

- Hardened systemd service (dedicated user, kernel protections)
- RCON security (SSH tunnels, strong passwords)
- Firewall rules with rate limiting (UFW, iptables)
- VPN/proxy detection for ban evasion prevention
- Whitelist management

### 🌐 Networking

- Port forwarding and firewall setup
- SRV records for custom domains
- DDoS protection (TCPShield, Cloudflare Spectrum, OVH Game)
- Tunneling without port forwarding (PlayIt.gg, ZeroTier, Tailscale)

### 🗺️ World Management

- **Chunky** — world pre-generation
- **BlueMap** / **Dynmap** / **SquareMap** — web map tools
- **Terra** / **Iris** / **Biome Bundle** — custom terrain generation
- **MCA Selector** — region editing and corruption recovery
- Backup strategies with automated rotation

### 📊 Monitoring & Troubleshooting

- **Spark** profiler — TPS, flame graphs, memory analysis
- Common TPS drop causes and fixes
- Log analysis patterns
- Memory leak detection
- Corrupted chunk recovery

### 🐳 Deployment

- **Docker** — itzg/minecraft-server (1B+ pulls)
- **systemd** — production service management
- **Pterodactyl** / **AMP** / **Crafty** — management panels

---

## 🎯 Quick Decision Guide

| Use Case | Recommendation |
|----------|---------------|
| Vanilla SMP with friends | **Paper** |
| Modded content (Create, Mekanism) | **NeoForge** (Forge is still maintained too; use whichever the pack targets) |
| Lightweight modded (optimization) | **Fabric** + Lithium/FerriteCore/C2ME |
| Large public server (50+ players) | **Paper** or **Purpur** |
| Massive server (200+ players) | **Folia** (regionized multithreading; STABLE on 26.3, plugins must declare `folia-supported`) |
| Network of servers | **Velocity** proxy + Paper backends |
| Creative/building server | **Paper** + **FAWE** |
| Docker deployment | **itzg/minecraft-server** |

---

## 📁 Skill Structure

```
minecraft-server-builder/
├── SKILL.md                          # Workflow hub: decisions, setup, config, troubleshooting, pitfalls
├── README.md                         # This file
├── scripts/
│   ├── mc.py                         # live versions, verified downloads, plugin compat, stdlib RCON client
│   ├── backup.sh                     # hot backup via RCON (save-off/flush/archive/save-on), zstd, restic mode
│   ├── config-defaults.py            # dump real defaults from generated Paper/Spigot YAML
│   ├── render_region.py              # isometric PNG + block census of a box from 26.x region files
│   ├── svcping.py / svcsustain.py    # prove a Simple Voice Chat UDP port end to end
│   └── elytra-preview.html / -shot.mjs  # client-free 3D preview of custom elytra textures
├── templates/
│   └── external-port-probe.yml       # GitHub Actions outside-the-LAN TCP + UDP port check
└── references/
    ├── api-endpoints.md              # PaperMC Fill v3, Purpur, Mojang, Fabric, NeoForge, Forge, Modrinth, Hangar
    ├── plugin-compat-26.3.md         # plugin/mod support matrix for 26.3 (+ runtime-verified list)
    ├── paper-1.21.11-plugin-matrix.md
    ├── upgrade-to-26x.md             # 1.21.x -> 26.x playbook
    ├── performance-tuning.md         # annotated Paper/Spigot/Bukkit tuning + spike investigation
    ├── ops-templates.md              # systemd, backups, firewall
    ├── dedicated-hosting.md          # sizing, live stock/price checks, provider survey
    ├── datapack-custom-items-26x.md  # 26.x loot/item_modifier format, custom elytra skins
    └── resource-world-setup.md       # boosted-ore mining world with weekly reset
```

---

## 🏷️ Tags

`minecraft` `gaming` `server` `paper` `folia` `velocity` `fabric` `forge` `neoforge` `purpur` `docker` `modpack` `performance` `security` `networking`

---

## 📚 References

| Resource | URL |
|----------|-----|
| PaperMC Docs | https://docs.papermc.io |
| Purpur Docs | https://purpurmc.org/docs |
| Fabric Wiki | https://fabricmc.net/wiki |
| NeoForge Docs | https://docs.neoforged.net |
| Velocity Docs | https://velocitypowered.com/docs |
| Spark Profiler | https://spark.lucko.me |
| BlueMap | https://bluemap.bluecolored.de |
| Chunky | https://github.com/pop4959/Chunky |
| LuckPerms | https://luckperms.net |
| Docker MC | https://github.com/itzg/docker-minecraft-server |
| Modrinth API | https://docs.modrinth.com |
| CurseForge API | https://docs.curseforge.com |
| Aikar's Flags | https://docs.papermc.io/paper/aikars-flags |
| MCA Selector | https://github.com/Toolbox4Minecraft/mcaselector |
| PlayIt.gg | https://playit.gg |
| TCPShield | https://tcpshield.com |

---

## 🤝 Contributing

Found something outdated? Minecraft moves fast. Submit a PR or open an issue:

1. Fork this repo
2. Update `SKILL.md` with the latest information
3. Submit a pull request

Version-specific details (build numbers, API endpoints) are documented with live API URLs so they can be verified at any time.

---

## 📄 License

MIT — Use freely, modify as needed.

---

<p align="center">
  <i>Built with ❤️ by <a href="https://github.com/Eplisium">Eplisium</a> via <a href="https://github.com/NousResearch/hermes-agent">Hermes Agent</a></i>
</p>
