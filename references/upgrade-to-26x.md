# Upgrade playbook: 1.21.x → 26.x (applies to any big version jump)

World upgrades are **one-way**. A 26.3 world can't be opened by 1.21.11 again.

## 1. Readiness check (no downtime)
```bash
S=~/.hermes/skills/gaming/minecraft-server-builder/scripts/mc.py
python3 $S versions                                  # target version + Paper build channel STABLE?
ls /srv/mc/survival/plugins/*.jar                     # inventory
python3 $S plugins 26.3 luckperms essentialsx coreprotect worldedit worldguard ...
```
Go/no-go: every plugin you **can't run without** (permissions, protection/claims, economy, logging)
lists the target version or is confirmed working on a test boot. Optional ones can wait.
For each red plugin, check the author's GitHub/Discord for dev builds, or decide to drop or replace it.

## 2. Install Java 25 alongside the old Java
`sudo apt install openjdk-25-jre-headless` or an Adoptium tarball in `/opt`. Keep 21 for rollback.
Paper 26.x **refuses** to start on <25.

## 3. Rehearse on a copy
```bash
systemctl stop mc@survival                 # or use the newest hot backup
cp -a /srv/mc/survival /srv/mc/upgrade-test
systemctl start mc@survival                # live server back up
cd /srv/mc/upgrade-test
sed -i 's/^server-port=.*/server-port=25599/; s/^enable-rcon=.*/enable-rcon=false/' server.properties
python3 $S download paper 26.3 . && ln -sfn paper-26.3-*.jar server.jar
# swap plugin jars to their 26.3 builds
/usr/lib/jvm/java-25-openjdk-amd64/bin/java -Xms4G -Xmx4G -jar server.jar nogui
```
Optional, for big worlds: add `--forceUpgrade` on the first boot to convert every chunk up front.
It's slow, but it removes upgrade lag during play.

Check on the copy:
- `logs/latest.log`: no plugin enable errors and no `Could not load` lines.
- **World layout migrated** to `world/dimensions/minecraft/{overworld,the_nether,the_end}`. Old
  `world_nether/`, `world_the_end/` contents moved in. Fix Multiverse world entries, BlueMap/squaremap
  configs, backup scripts and any hard-coded paths.
- **Game rules are snake_case** (`/gamerule keep_inventory`). camelCase now errors with
  "Incorrect argument for command". Update datapacks, command blocks, plugin configs, EssentialsX kits/aliases.
- **`pvp` in server.properties is ignored** (since 1.21.9). Set `/gamerule pvp` per world.
- Log in: spawn, a few builds, an end portal, permissions for a non-op rank, economy balance, claims.
- `/spark tps` steady at 20 after chunk churn settles.

## 4. Cut over
1. Announce downtime, then `stop`.
2. Take a **cold backup** (`scripts/backup.sh` with the server stopped) and label it `pre-26.3`.
3. Swap jar and plugins exactly as rehearsed, and point the systemd unit at Java 25.
4. Start, watch the log, run the checks again.

## 5. Rollback
Stop, restore the `pre-26.3` archive, revert the jar symlink and Java path, start.
Anything players did after cutover is lost, so decide your rollback window up front (e.g. first 2 hours).

## Field notes (a 17-plugin Paper 1.21.11 SMP)
On 2026-10-13, EssentialsX, CoreProtect and VaultUnlocked hadn't tagged 26.3 yet (see `plugin-compat-26.3.md`
for the dev builds that ran cleanly). Run step 3 on a copy before any upgrade promise.
