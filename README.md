# 🎮 Minecraft Server Builder — Hermes Agent Skill

> A comprehensive knowledge base and builder skill for setting up, configuring, optimizing, and managing Minecraft servers. Covers every major server type, modpack platform, deployment method, and production-hardening technique.

**Current for Minecraft 26.x / 1.21.x (May 2026)**

---

## 🚀 Install

```bash
hermes skills install https://raw.githubusercontent.com/Eplisium/minecraft-server-builder/main/SKILL.md
```

Or from the Hermes Skills Hub:
```bash
hermes skills search "minecraft"
hermes skills inspect minecraft-server-builder
hermes skills install minecraft-server-builder
```

---

## 📋 What's Covered

### 🏗️ Server Software

| Type | Servers |
|------|---------|
| **Plugin-based** | Paper, Purpur, Pufferfish, Leaves, Folia, Spigot |
| **Mod-based** | NeoForge, Forge, Fabric |
| **Proxy** | Velocity, BungeeCord, Waterfall |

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
- **ZGC** — Java 21+ low-latency garbage collection for 16GB+ heaps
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
| Modded content (Create, Mekanism) | **NeoForge** (1.20.2+) or **Forge** (≤1.20.1) |
| Lightweight modded (optimization) | **Fabric** + Lithium/Phosphor |
| Large public server (50+ players) | **Paper** or **Purpur** |
| Massive server (200+ players) | **Folia** (regionized multithreading) |
| Network of servers | **Velocity** proxy + Paper backends |
| Creative/building server | **Paper** + **FAWE** |
| Docker deployment | **itzg/minecraft-server** |

---

## 📁 Skill Structure

```
minecraft-server-builder/
├── SKILL.md          # Main skill file (680+ lines)
└── README.md         # This file
```

---

## 🏷️ Tags

`minecraft` `gaming` `server` `paper` `fabric` `forge` `neoforge` `purpur` `docker` `modpack` `performance` `security` `networking`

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
