# Paper 1.21.11 Plugin Compatibility Matrix

Tested: May 2026, Paper build 69, Java 25.0.3

## Verified Working Plugins

| Plugin | Version | Source | Java Req | Notes |
|--------|---------|--------|----------|-------|
| LuckPerms | 5.5.53 | luckperms.net | 21+ | Loader JAR, downloads at runtime |
| EssentialsX | 2.21.2 | Modrinth | 21+ | Lists 1.21.8, works on 1.21.11 |
| CoreProtect | 23.2 (CE) | Modrinth | 21+ | Community Edition fork |
| GriefPrevention | 16.18.7 | Modrinth | 21+ | |
| WorldEdit | 7.4.3 | Modrinth | **25+** | Class file 69 |
| WorldGuard | 7.0.17 | Modrinth | **25+** | Class file 69 |
| VaultUnlocked | 2.17.0 | Hangar | 21+ | Drop-in Vault replacement |
| Chunky | 1.4.40 | Modrinth | 21+ | |
| BlueMap | 5.16 | Modrinth | 21+ | Needs resource download on first boot |
| DiscordSRV | 1.30.5 | Modrinth | 21+ | Needs bot token |
| TAB | 5.0.7 | Hangar | 21+ | Shows NMS fallback warnings on 1.21.11 (functional) |
| PlaceholderAPI | 2.12.2 | Modrinth | 21+ | |
| LightAntiCheat | 1.2.6 | Hangar | 21+ | |
| AxGraves | 1.28.0 | Hangar | 21+ | Death chest plugin |
| SleepFixer | 2.1.0 | Hangar | 21+ | |

## Broken Plugins

| Plugin | Version | Issue | Alternative |
|--------|---------|-------|-------------|
| GravesX | 4.9.10.10 | NullPointerException on enable (Paper 1.21.11) | AxGraves |

## Key Notes

- **TAB compatibility**: Shows "Failed to initialize minecraft fields" warnings — falls back to Bukkit API. Layout feature, ping spoof, and spectator effect won't work. Still functional for tab list formatting and name tags.
- **BlueMap**: First start warns about missing resources. Must edit `plugins/BlueMap/core.conf` to accept download, then reload.
- **EssentialsX**: Shows "unsupported server version" warning but functions normally.
- **LuckPerms**: The 11KB loader JAR is intentional — it downloads the real plugin binary at first startup.
- **Java 25**: WorldEdit 7.4.3 and WorldGuard 7.0.17 use class file version 69. Older Java versions will fail with `UnsupportedClassVersionError: class file version 69.0`.
