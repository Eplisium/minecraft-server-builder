# Ops templates: systemd, backups, firewall

Tested pieces are marked ✅ (run on Paper 26.3-178 / Java 25, 2026-10-13; backup.sh live + stopped re-run on 26.3-237, 2026-11-01).

## Dedicated user + layout
```bash
sudo useradd -r -m -d /srv/mc -s /usr/sbin/nologin minecraft
sudo -u minecraft mkdir -p /srv/mc/survival /srv/mc/backups
```

## systemd unit (`/etc/systemd/system/mc@.service`, one instance per server dir)
```ini
[Unit]
Description=Minecraft server %i
After=network-online.target
Wants=network-online.target

[Service]
User=minecraft
Group=minecraft
WorkingDirectory=/srv/mc/%i
# Java 25 explicitly. Never rely on /usr/bin/java (it may be 21)
ExecStart=/usr/lib/jvm/java-25-openjdk-amd64/bin/java @/srv/mc/%i/jvm.args -jar server.jar nogui
# Paper handles SIGTERM as a graceful stop (verified). Give big worlds time to flush.
KillSignal=SIGTERM
TimeoutStopSec=120
SuccessExitStatus=0 1 143
Restart=on-failure
RestartSec=15
# hardening
NoNewPrivileges=true
PrivateTmp=true
ProtectSystem=strict
ProtectHome=true
ReadWritePaths=/srv/mc/%i /srv/mc/backups
ProtectKernelTunables=true
ProtectKernelModules=true
ProtectControlGroups=true
RestrictSUIDSGID=true
LockPersonality=true
MemoryMax=10G          # heap + ~25% overhead. OOM in the unit beats the kernel killing something random

[Install]
WantedBy=multi-user.target
```
`jvm.args` holds one flag per line (heap + Paper's recommended flags from SKILL.md §5.3).
`server.jar` is a symlink to the versioned jar, so upgrading is a symlink swap plus restart.
`systemctl enable --now mc@survival`, logs: `journalctl -u mc@survival -f`.

Need an interactive console? Use RCON (`scripts/mc.py rcon ...`) instead of tmux/screen.
With systemd, stdin isn't a console.

## Backups ✅ `scripts/backup.sh`
- Reads RCON settings from `server.properties`. If the server answers, it runs `save-off` → `save-all flush` →
  tar (zstd, or gzip if zstd is missing) → `save-on` (re-enabled by a trap even on failure) and announces "Backup complete".
- If RCON doesn't answer, it treats the server as stopped and archives directly.
- Archives `level-name` (26.x: one `world/` with `dimensions/`) plus any legacy `world_nether`/`world_the_end`.
- Rotation: keeps the newest `KEEP` (default 28).
```cron
# /etc/cron.d/mc-backup  (6-hourly + offsite sync)
0 */6 * * * minecraft SERVER_DIR=/srv/mc/survival BACKUP_DIR=/srv/mc/backups /srv/mc/bin/backup.sh >> /srv/mc/backups/backup.log 2>&1
30 */6 * * * minecraft rclone sync /srv/mc/backups remote:mc-backups --max-age 48h
```
**Restore drill (monthly):** extract the newest archive into a scratch dir with the same jar, boot it
on a spare port, and log in or check `Done (`. A backup you haven't restored isn't a backup.

## RCON safety
- Vanilla/Paper bind RCON on **0.0.0.0** (log: `RCON running on 0.0.0.0:25575`). There's no bind option,
  so **firewall it**, use a long random password, and reach it over SSH tunnel or localhost only.
- RCON is plaintext. Treat the password as LAN-only security.
- `mc.py rcon` reads the password from `$RCON_PASSWORD`, which keeps it out of `ps` output.

## Firewall (ufw)
```bash
sudo ufw allow 25565/tcp comment 'minecraft java'
sudo ufw allow 19132/udp comment 'geyser bedrock'          # only if Geyser
sudo ufw deny 25575/tcp comment 'rcon - local only'
# Velocity backends: allow only the proxy host
sudo ufw allow from 10.0.0.5 to any port 25566 proto tcp comment 'backend from proxy'
```
nftables connection-flood limit (optional, in front of a public port):
```
tcp dport 25565 ct state new limit rate over 10/second burst 20 packets drop
```

## Upgrade swap pattern
```bash
cd /srv/mc/survival
python3 /srv/mc/bin/mc.py download paper 26.3 .
ln -sfn paper-26.3-237.jar server.jar   # whatever `mc.py download paper` saved
systemctl restart mc@survival
```
Do this only after the copy-world test in `upgrade-to-26x.md` passes.
