#!/usr/bin/env bash
# Hot backup for a running (or stopped) Minecraft server. Safe for 26.x and 1.x layouts.
#
#   SERVER_DIR=/srv/mc/survival BACKUP_DIR=/srv/mc/backups RCON_PASSWORD=... ./backup.sh
#
# Env:
#   SERVER_DIR   (required) server root containing server.properties
#   BACKUP_DIR   (required) where archives go. Sync this OFF the box afterwards (rclone/restic)
#   RCON_PASSWORD             if unset, read from server.properties (rcon.password)
#   RCON_HOST/RCON_PORT       default 127.0.0.1 / rcon.port from server.properties / 25575
#   KEEP         number of archives to keep (default 28 = 7 days at 6-hourly)
#   WORLDS       space-separated dirs to archive (default: level-name + any legacy *_nether/*_the_end)
#   EXCLUDE      space-separated tar --exclude patterns (e.g. '*/dimensions/minecraft/resource_world')
#   BACKUP_MODE  tar (default: one compressed archive per run in BACKUP_DIR, KEEP rotation)
#                restic (the same tar stream goes into a deduplicating restic repo; only changed data is stored)
#   RESTIC_REPOSITORY / RESTIC_PASSWORD_FILE   restic mode: repo path + password file (default BACKUP_DIR/restic,
#                ~/.config/mc-backup/restic.pass). Created on first run.
#   RESTIC_FORGET restic retention flags (default: --keep-last 28 --keep-daily 14 --keep-weekly 8)
#   QUIET=1      don't broadcast "Backup complete" in chat
#
# Restore (restic): restic -r REPO snapshots; restic -r REPO dump <id|latest> world.tar | tar -C <dir> -x
#
# Behaviour: if RCON answers → save-off, save-all flush, archive, save-on (always re-enabled via trap).
#            if RCON does not answer → assumes server is stopped and archives directly.
set -euo pipefail

: "${SERVER_DIR:?set SERVER_DIR}"; : "${BACKUP_DIR:?set BACKUP_DIR}"
KEEP="${KEEP:-28}"
HERE="$(cd "$(dirname "$0")" && pwd)"
MC="python3 $HERE/mc.py"
props() { grep -E "^$1=" "$SERVER_DIR/server.properties" 2>/dev/null | head -1 | cut -d= -f2-; }

export RCON_PASSWORD="${RCON_PASSWORD:-$(props rcon.password)}"
export RCON_PORT="${RCON_PORT:-$(props rcon.port)}"; RCON_PORT="${RCON_PORT:-25575}"
export RCON_HOST="${RCON_HOST:-127.0.0.1}"

LEVEL="$(props level-name)"; LEVEL="${LEVEL:-world}"
if [[ -z "${WORLDS:-}" ]]; then
  WORLDS="$LEVEL"
  for d in "${LEVEL}_nether" "${LEVEL}_the_end"; do [[ -d "$SERVER_DIR/$d" ]] && WORLDS+=" $d"; done
fi

live=0
if [[ "$(props enable-rcon)" == "true" && -n "$RCON_PASSWORD" ]] && $MC rcon "list" >/dev/null 2>&1; then
  live=1
fi

reenable() { [[ $live == 1 ]] && $MC rcon "save-on" >/dev/null 2>&1 || true; }
trap reenable EXIT

if [[ $live == 1 ]]; then
  $MC rcon "save-off" >/dev/null
  $MC rcon "save-all flush" >/dev/null
  sleep 2
fi

mkdir -p "$BACKUP_DIR"
MODE="${BACKUP_MODE:-tar}"
ts="$(date +%Y%m%d-%H%M%S)"
out="$BACKUP_DIR/${LEVEL}-${ts}.tar.zst"
comp="zstd -T0 -3"
command -v zstd >/dev/null || { comp="gzip -6"; out="${out%.zst}.gz"; }

# Live SQLite DBs (CoreProtect, CMI, auth...) keep writing even after save-off, so tar would
# capture torn files and exit 1 ("file changed as we read it"). Snapshot each one with SQLite's
# online backup API into a staging dir, archive the snapshots at the same paths instead.
stage="$(mktemp -d "$BACKUP_DIR/.stage.XXXXXX")"; raw="$out.tar.tmp"
cleanup() { rm -rf "$stage" "$raw"; reenable; }
trap cleanup EXIT
# shellcheck disable=SC2086
(cd "$SERVER_DIR" && python3 - "$stage" $WORLDS) > "$stage/.dblist" <<'PY'
import os, sqlite3, sys
stage, roots = sys.argv[1], sys.argv[2:]
for root in roots:
    for d, _, files in os.walk(root) if os.path.isdir(root) else []:
        for f in files:
            p = os.path.join(d, f)
            try:
                with open(p, "rb") as fh:
                    if fh.read(16) != b"SQLite format 3\x00":
                        continue
            except OSError:
                continue
            dst = os.path.join(stage, p); os.makedirs(os.path.dirname(dst), exist_ok=True)
            src = sqlite3.connect(f"file:{p}?mode=ro", uri=True, timeout=30)
            out = sqlite3.connect(dst); src.backup(out); out.close(); src.close()
            print(p)
PY
# session.lock is held open by the server; skip it. Skip live DBs + their WAL/journal files.
excl=(--exclude='*/session.lock'); for e in ${EXCLUDE:-}; do excl+=(--exclude="$e"); done
while read -r db; do excl+=(--exclude="$db" --exclude="$db-wal" --exclude="$db-shm" --exclude="$db-journal"); done < "$stage/.dblist"
dbs=(); [[ -s "$stage/.dblist" ]] && dbs=(-C "$stage" -T "$stage/.dblist")

if [[ $MODE == restic ]]; then
  command -v restic >/dev/null || { echo "BACKUP_MODE=restic but restic is not installed" >&2; exit 2; }
  export RESTIC_REPOSITORY="${RESTIC_REPOSITORY:-$BACKUP_DIR/restic}"
  export RESTIC_PASSWORD_FILE="${RESTIC_PASSWORD_FILE:-$HOME/.config/mc-backup/restic.pass}"
  if [[ ! -s "$RESTIC_PASSWORD_FILE" ]]; then
    mkdir -p "$(dirname "$RESTIC_PASSWORD_FILE")"; (umask 077; head -c 32 /dev/urandom | base64 > "$RESTIC_PASSWORD_FILE")
  fi
  restic cat config >/dev/null 2>&1 || restic init >/dev/null
  # one tar stream (worlds + DB snapshots at their real paths) straight into restic: no temp file, and the
  # content-defined chunking stores only the region-file sectors and DB pages that changed since the last run
  set +e
  # shellcheck disable=SC2086
  tar -C "$SERVER_DIR" "${excl[@]}" -cf - $WORLDS "${dbs[@]}" \
    | restic backup --stdin --stdin-filename "${LEVEL}.tar" --tag mc --host "${RESTIC_HOST:-$(hostname -s)}" --quiet
  rc=("${PIPESTATUS[@]}"); set -e
  (( rc[0] <= 1 )) || { echo "tar failed rc=${rc[0]}" >&2; exit 1; }   # 1 = a file changed while read: harmless here
  (( rc[1] == 0 )) || { echo "restic backup failed rc=${rc[1]}" >&2; exit 1; }
  rm -rf "$stage"; reenable; trap - EXIT
  # shellcheck disable=SC2086
  restic forget --tag mc ${RESTIC_FORGET:---keep-last 28 --keep-daily 14 --keep-weekly 8} --prune --quiet >/dev/null
  [[ $live == 1 && -z "${QUIET:-}" ]] && $MC rcon "say Backup complete" >/dev/null 2>&1 || true
  snap="$(restic snapshots --tag mc --latest 1 --compact 2>/dev/null | awk 'NR==3{print $1}')"
  echo "backup ok: restic $RESTIC_REPOSITORY snapshot $snap (repo $(du -sh "$RESTIC_REPOSITORY" | cut -f1)) live=$live worlds=[$WORLDS]"
  exit 0
fi

# shellcheck disable=SC2086
tar -C "$SERVER_DIR" "${excl[@]}" -cf "$raw" $WORLDS || [[ $? == 1 ]]   # 1 = a file changed while read: harmless here
[[ -s "$stage/.dblist" ]] && tar -C "$stage" -rf "$raw" -T "$stage/.dblist"
reenable                       # saving can resume while the archive is compressed
$comp < "$raw" > "$out.part"
mv "$out.part" "$out"
rm -rf "$stage" "$raw"

reenable; trap - EXIT
rm -f "$BACKUP_DIR"/"${LEVEL}"-*.tar.*.part   # leftovers from failed runs
[[ $live == 1 && -z "${QUIET:-}" ]] && $MC rcon "say Backup complete" >/dev/null 2>&1 || true

# rotate
ls -1t "$BACKUP_DIR"/"${LEVEL}"-*.tar.* 2>/dev/null | tail -n +"$((KEEP + 1))" | xargs -r rm -f
echo "backup ok: $out ($(du -h "$out" | cut -f1)) live=$live worlds=[$WORLDS]"
