# Minecraft server APIs: endpoints, shapes, gotchas

Verified 2026-10-13. `scripts/mc.py` wraps most of these.

## Mojang
- Manifest: `https://piston-meta.mojang.com/mc/game/version_manifest_v2.json`
  (`launchermeta.mojang.com` still answers too)
  ```json
  {"latest":{"release":"26.3","snapshot":"26.4-snapshot-6"},
   "versions":[{"id":"26.3","type":"release","url":"https://piston-meta.../26.3.json","releaseTime":"2026-09-15T11:23:02+00:00"}]}
  ```
- Per-version JSON (`versions[i].url`):
  - `javaVersion.majorVersion` → **25** for 26.3 (component `java-runtime-epsilon`)
  - `downloads.server.{url,sha1,size}` → vanilla server jar
- Versioning: since 2026, `YY.drop[.hotfix]` (26.1, 26.1.2, 26.2, 26.3). Snapshots are `26.4-snapshot-N`, then `-pre-N`, `-rc-N`.
  1.21.11 (Dec 2025) was the last `1.x` release.

## PaperMC: Fill v3 (Paper, Folia, Velocity, Waterfall)
**`api.papermc.io/v2/...` returns HTTP 410 Gone. Old scripts and docs using it are broken.**
Base `https://fill.papermc.io/v3`. Send a descriptive `User-Agent`.

- `GET /projects/paper` → `{"versions": {"26.3": ["26.3","26.3-rc-3"], "26.2": [...], "1.21": ["1.21.11", ...]}}`
  Groups are newest-first and include pre-release IDs (`-rc-`, `-pre`), so filter those out.
- `GET /projects/paper/versions/26.3` → `version.support.status` (`SUPPORTED`/`UNSUPPORTED`),
  `version.java.version.minimum` (25), `version.java.flags.recommended` (Aikar's flags)
- `GET /projects/paper/versions/26.3/builds` → newest-first list of
  `{"id":178,"channel":"STABLE"|"BETA"|"ALPHA","time":...,"downloads":{"server:default":{"name","url","size","checksums":{"sha256"}}}}`
- `GET .../builds/latest` → newest build **of any channel**. For production, filter `channel == "STABLE"` from `/builds`.
- Jar URLs: `https://fill-data.papermc.io/v1/objects/<sha256>/<name>.jar`

Snapshot 2026-12-03: Paper 26.3 #273 STABLE · Folia 26.3 #30 **STABLE** (STABLE since #8 on 2026-11-15; #3-6 were ALPHA) ·
Velocity 4.3.1 #45 STABLE (Java ≥25); the newest Velocity entry is 4.3.2-SNAPSHOT (BETA), so skip `-SNAPSHOT` ids when picking a release.

## Purpur
- `GET https://api.purpurmc.org/v2/purpur` → `{"metadata":{"current":"26.3"},"versions":[..., "26.3"]}`.
  **`metadata.current` lagged for weeks after 26.3 shipped**, so use the last entry of `versions`.
- `GET /v2/purpur/{ver}/latest` → `{"build":"2655","md5":"...","result":"SUCCESS"}`
- Download: `/v2/purpur/{ver}/{build}/download` (or `/{ver}/latest/download`)

## Fabric
- Game versions: `https://meta.fabricmc.net/v2/versions/game` → `[{"version":"26.3","stable":true}, ...]`
- Loader: `/v2/versions/loader` (newest first, `stable` flag; 0.20.1 on 2026-11-01). Per-MC: `/v2/versions/loader/{mc}`
- Installer: `/v2/versions/installer` (1.1.2)
- **Direct server launcher:** `/v2/versions/loader/{mc}/{loader}/{installer}/server/jar`. It's a ~180 KB
  jar that downloads vanilla and the libraries on first run, so no installer step is needed.

## NeoForge
- `https://maven.neoforged.net/releases/net/neoforged/neoforge/maven-metadata.xml`.
  `26.3.0.x` = MC 26.3 (76 was the first non-beta, 101 on 2026-11-01), `-beta` suffix = beta, `26.1.2.x` and `21.1.x`
  (MC 1.21.1 LTS) lines are still updated. **The file is in publish order and `<latest>`/`<release>` point at whatever was
  uploaded last** (on 2026-11-01 that was `26.1.2.126`, not the 26.3 build). Sort versions numerically and filter by MC prefix.
- Installer: `.../neoforge/{ver}/neoforge-{ver}-installer.jar` → `java -jar ... --installServer`

## Forge (still maintained)
- `https://files.minecraftforge.net/net/minecraftforge/forge/promotions_slim.json` → `promos["26.3-latest"] = "66.1.2"`, `promos["26.3-recommended"] = "66.1.0"`; 26.2 → 65.1.5 (2026-11-01).
- Installer: `https://maven.minecraftforge.net/net/minecraftforge/forge/{mc}-{forge}/forge-{mc}-{forge}-installer.jar`

## Modrinth
- Base `https://api.modrinth.com/v2`, no auth for reads (~300 req/min/IP). Set a User-Agent.
- `GET /project/{slug}/version?loaders=["paper"]&game_versions=["26.3"]` (URL-encode the JSON arrays with
  `urllib.parse.urlencode`; don't hand-escape JSON in shell f-strings).
  Each result: `version_number`, `game_versions`, `loaders`, `date_published`, `files[].{url,hashes.sha512,primary}`.
- Search: `/search?query=graves&facets=[["project_type:plugin"],["categories:paper"]]`
- All game versions: `/tag/game_version`
- **Always filter `loaders`.** Many projects ship Paper + Fabric + NeoForge + Sponge under one slug
  (unfiltered `luckperms` → NeoForge jar, `bluemap` → Sponge jar).

## Hangar (Paper's plugin repo)
- `GET https://hangar.papermc.io/api/v1/projects?query=graves&limit=5`
- `GET /api/v1/projects/{owner}/{slug}/versions?limit=1` → `result[0].name`,
  `platformDependencies.PAPER` (explicit versions **or range strings** like `1.8-26.3`), `downloads.PAPER.downloadUrl`

## CurseForge
- `https://api.curseforge.com/v1`. Needs an API key (`x-api-key`) from console.curseforge.com.
  Many modpacks publish a separate "Server Pack" file. See the `minecraft-modpack-server` skill.

## Adoptium (Java)
- `https://api.adoptium.net/v3/info/available_releases` → `most_recent_lts` (25), `most_recent_feature_release` (27)
- Binary: `https://api.adoptium.net/v3/binary/latest/25/ga/linux/x64/jdk/hotspot/normal/eclipse`
- Ubuntu 24.04: `apt install openjdk-25-jre-headless` (25.0.4 in noble-updates)

## itzg/docker-minecraft-server
- Tag catalogue: `https://raw.githubusercontent.com/itzg/docker-minecraft-server/refs/heads/master/images.json`
  `latest`/`stable`/`java25` = Java 25 (amd64/arm64/riscv64). `java21` for ≤1.21.11. GraalVM and java24 tags are deprecated.

## Java ↔ MC
| MC | Java |
|---|---|
| ≤1.16.5 | 8 |
| 1.17 | 16 |
| 1.18 – 1.20.4 | 17 |
| 1.20.5 – 1.21.11 | 21 (current plugin builds often need 25) |
| 26.x | **25, enforced at startup** |
