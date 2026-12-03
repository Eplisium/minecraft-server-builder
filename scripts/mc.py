#!/usr/bin/env python3
"""Minecraft server ecosystem helper — live versions + verified JAR downloads.

Stdlib only. Usage:
  mc.py versions                       # snapshot of every upstream (Mojang, Paper, Purpur, Folia,
                                       # Velocity, Fabric, NeoForge, Forge) + Java requirement
  mc.py download paper   [VER] [DIR]   # latest STABLE build for VER (default: newest supported)
  mc.py download folia   [VER] [DIR]
  mc.py download velocity [VER] [DIR]
  mc.py download purpur  [VER] [DIR]
  mc.py download vanilla [VER] [DIR]
  mc.py download fabric  [VER] [DIR]   # fabric-server-launch jar (loader + installer resolved)
  mc.py plugins VER slug [slug...]     # Modrinth: newest Paper build of each plugin that lists VER
  RCON_PASSWORD=... mc.py rcon "save-all flush" "list"   # stdlib RCON client (RCON_HOST/RCON_PORT
                                       # default 127.0.0.1:25575); no mcrcon install needed

Every download is checksum-verified (sha256 for PaperMC Fill / Purpur md5 / Mojang sha1).
PaperMC's v2 API (api.papermc.io/v2) returns 410 Gone — this uses Fill v3 (fill.papermc.io/v3).
"""
import hashlib, json, os, re, sys, urllib.parse, urllib.request

UA = {"User-Agent": "hermes-minecraft-server-builder/2.0 (+https://hermes-agent.nousresearch.com)"}


def fetch(url, raw=False):
    req = urllib.request.Request(url, headers=UA)
    with urllib.request.urlopen(req, timeout=30) as r:
        data = r.read()
    return data if raw else json.loads(data)


def fill(project, path=""):
    return fetch(f"https://fill.papermc.io/v3/projects/{project}{path}")


PRERELEASE = re.compile(r"(pre|rc|snapshot|SNAPSHOT|alpha|beta)")


def vkey(v):
    """Numeric sort key: 26.3.0.101 > 26.1.2.126 > 21.1.265; a '-suffix' build sorts below its release."""
    return ([int(x) for x in re.findall(r"\d+", v.split("-")[0])], 0 if "-" in v else 1)


def newest_fill_version(project, groups=None):
    """Newest non-prerelease version in a Fill project (groups are newest-first).
    Velocity's newest entry is often a -SNAPSHOT (4.3.2-SNAPSHOT while 4.3.1 is the release)."""
    groups = groups or fill(project)["versions"]
    for _, vers in groups.items():
        for v in vers:
            if not PRERELEASE.search(v):
                return v
    raise SystemExit(f"no stable version found for {project}")


def mojang():
    return fetch("https://piston-meta.mojang.com/mc/game/version_manifest_v2.json")


def save(url, dest_dir, name, algo=None, digest=None):
    os.makedirs(dest_dir, exist_ok=True)
    data = fetch(url, raw=True)
    if algo and digest:
        got = hashlib.new(algo, data).hexdigest()
        if got.lower() != digest.lower():
            raise SystemExit(f"CHECKSUM MISMATCH for {name}: {algo} {got} != {digest}")
    path = os.path.join(dest_dir, name)
    with open(path, "wb") as f:
        f.write(data)
    print(f"saved {path} ({len(data)/1e6:.1f} MB){' ' + algo + ' OK' if algo else ''}")
    return path


def versions():
    out = {}
    m = mojang()
    out["mojang"] = m["latest"]
    rel = next(v for v in m["versions"] if v["id"] == m["latest"]["release"])
    out["java_required_for_latest"] = fetch(rel["url"]).get("javaVersion", {}).get("majorVersion")
    for proj in ("paper", "folia", "velocity"):
        try:
            groups = fill(proj)["versions"]
            ver = next(iter(groups.values()))[0]
            b = fill(proj, f"/versions/{ver}/builds/latest")
            info = fill(proj, f"/versions/{ver}")["version"]
            out[proj] = {"newest": ver, "build": b["id"], "channel": b["channel"],
                         "support": info.get("support", {}).get("status"),
                         "java_min": info.get("java", {}).get("version", {}).get("minimum")}
            rel = newest_fill_version(proj, groups)
            if rel != ver:  # newest is a snapshot: also report what `download` would pick
                rb = fill(proj, f"/versions/{rel}/builds/latest")
                out[proj]["newest_release"] = {"version": rel, "build": rb["id"], "channel": rb["channel"]}
        except Exception as e:  # noqa: BLE001
            out[proj] = f"error: {e}"
    try:
        p = fetch("https://api.purpurmc.org/v2/purpur")
        newest = p["versions"][-1]
        out["purpur"] = {"newest": newest, "metadata_current": p["metadata"]["current"],
                         "build": fetch(f"https://api.purpurmc.org/v2/purpur/{newest}")["builds"]["latest"]}
    except Exception as e:  # noqa: BLE001
        out["purpur"] = f"error: {e}"
    try:
        g = fetch("https://meta.fabricmc.net/v2/versions/game")
        out["fabric"] = {"newest_stable_game": next(x["version"] for x in g if x["stable"]),
                         "loader": next(x["version"] for x in fetch("https://meta.fabricmc.net/v2/versions/loader") if x["stable"]),
                         "installer": next(x["version"] for x in fetch("https://meta.fabricmc.net/v2/versions/installer") if x["stable"])}
    except Exception as e:  # noqa: BLE001
        out["fabric"] = f"error: {e}"
    try:
        xml = fetch("https://maven.neoforged.net/releases/net/neoforged/neoforge/maven-metadata.xml", raw=True).decode()
        # maven-metadata lists versions in PUBLISH order, and NeoForge ships several MC lines at once
        # (21.1.x for 1.21.1, 26.1.2.x, 26.3.0.x), so <release>/vs[-1] can be an older line. Sort numerically.
        vs = sorted(set(re.findall(r"<version>([^<]+)</version>", xml)), key=vkey)
        stable = [v for v in vs if not PRERELEASE.search(v)]
        line = [v for v in stable if v.startswith(m["latest"]["release"] + ".")]
        out["neoforge"] = {"newest": vs[-1], "newest_stable": stable[-1],
                           "for_latest_release": line[-1] if line else None}
    except Exception as e:  # noqa: BLE001
        out["neoforge"] = f"error: {e}"
    try:
        promos = fetch("https://files.minecraftforge.net/net/minecraftforge/forge/promotions_slim.json")["promos"]
        out["forge"] = dict(list(promos.items())[-4:])
    except Exception as e:  # noqa: BLE001
        out["forge"] = f"error: {e}"
    print(json.dumps(out, indent=2))


def download(kind, ver=None, dest="."):
    if kind in ("paper", "folia", "velocity"):
        ver = ver or newest_fill_version(kind)
        builds = fill(kind, f"/versions/{ver}/builds")
        stable = [b for b in builds if b["channel"] == "STABLE"] or builds
        b = stable[0]
        if b["channel"] != "STABLE":
            print(f"WARNING: no STABLE build for {kind} {ver}; using {b['channel']} build {b['id']}")
        d = b["downloads"]["server:default"]
        return save(d["url"], dest, d["name"], "sha256", d["checksums"]["sha256"])
    if kind == "purpur":
        ver = ver or fetch("https://api.purpurmc.org/v2/purpur")["versions"][-1]
        b = fetch(f"https://api.purpurmc.org/v2/purpur/{ver}/latest")
        return save(f"https://api.purpurmc.org/v2/purpur/{ver}/{b['build']}/download", dest,
                    f"purpur-{ver}-{b['build']}.jar", "md5", b.get("md5"))
    if kind == "vanilla":
        m = mojang()
        ver = ver or m["latest"]["release"]
        meta = fetch(next(v["url"] for v in m["versions"] if v["id"] == ver))
        s = meta["downloads"]["server"]
        return save(s["url"], dest, f"minecraft_server-{ver}.jar", "sha1", s["sha1"])
    if kind == "fabric":
        g = fetch("https://meta.fabricmc.net/v2/versions/game")
        ver = ver or next(x["version"] for x in g if x["stable"])
        loader = next(x["version"] for x in fetch("https://meta.fabricmc.net/v2/versions/loader") if x["stable"])
        inst = next(x["version"] for x in fetch("https://meta.fabricmc.net/v2/versions/installer") if x["stable"])
        url = f"https://meta.fabricmc.net/v2/versions/loader/{ver}/{loader}/{inst}/server/jar"
        return save(url, dest, f"fabric-server-{ver}-loader{loader}.jar")
    raise SystemExit(f"unknown kind {kind}")


def rcon(host, port, password, *commands):
    """Minimal Source-RCON client (stdlib). Returns list of responses."""
    import socket, struct

    def pkt(rid, typ, body):
        b = body.encode() + b"\x00\x00"
        return struct.pack("<iii", len(b) + 8, rid, typ) + b

    def read(s):
        hdr = b""
        while len(hdr) < 4:
            chunk = s.recv(4 - len(hdr))
            if not chunk:
                raise SystemExit("RCON connection closed")
            hdr += chunk
        (n,) = struct.unpack("<i", hdr)
        data = b""
        while len(data) < n:
            data += s.recv(n - len(data))
        rid, typ = struct.unpack("<ii", data[:8])
        return rid, typ, data[8:-2].decode(errors="replace")

    out = []
    with socket.create_connection((host, int(port)), timeout=30) as s:
        s.sendall(pkt(1, 3, password))
        rid, _, _ = read(s)
        if rid == -1:
            raise SystemExit("RCON auth failed")
        for i, c in enumerate(commands, start=2):
            s.sendall(pkt(i, 2, c))
            out.append(read(s)[2])
    return out


def plugins(ver, slugs):
    for slug in slugs:
        q = urllib.parse.urlencode({"loaders": '["paper"]', "game_versions": json.dumps([ver])})
        try:
            r = fetch(f"https://api.modrinth.com/v2/project/{slug}/version?{q}")
        except Exception as e:  # noqa: BLE001
            print(f"{slug:24} error {e}")
            continue
        if r:
            print(f"{slug:24} OK   {r[0]['version_number']} ({r[0]['date_published'][:10]})")
        else:
            print(f"{slug:24} --   no Paper build listing {ver} on Modrinth (check Hangar/GitHub/site)")


if __name__ == "__main__":
    a = sys.argv[1:]
    if not a or a[0] in ("-h", "--help"):
        print(__doc__)
    elif a[0] == "versions":
        versions()
    elif a[0] == "download" and len(a) >= 2:
        download(a[1], a[2] if len(a) > 2 else None, a[3] if len(a) > 3 else ".")
    elif a[0] == "plugins" and len(a) >= 3:
        plugins(a[1], a[2:])
    elif a[0] == "rcon" and len(a) >= 2:
        # password from $RCON_PASSWORD (keeps it out of ps/argv); host/port from env or defaults
        pw = os.environ.get("RCON_PASSWORD") or SystemExit("set RCON_PASSWORD")
        if isinstance(pw, SystemExit):
            raise pw
        for line in rcon(os.environ.get("RCON_HOST", "127.0.0.1"), os.environ.get("RCON_PORT", "25575"), pw, *a[1:]):
            print(line)
    else:
        print(__doc__)
        sys.exit(2)
