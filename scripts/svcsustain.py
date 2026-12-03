#!/usr/bin/env python3
"""Sustained Simple Voice Chat ping: N pings, 1/s, from ONE socket (like a real client's keep-alives).
A one-shot svcping.py pass does not clear a voice reconnect loop; this shows mid-session loss.
Usage: svcsustain.py <ip> [count=30]   (pass an IP; resolve the hostname first, e.g. getent hosts).
Stdlib only (WSL, Windows python.exe, macOS, GitHub Actions runner). Needs allow_pings=true (SVC default).
Prints: '<ip>: 29/30 replies, rtt min/avg/max a/b/c ms, missed [i, ...]'. A missed run in the middle = the path drops
or the server restarted during the test (check the restart window before blaming the network).
"""
import socket, struct, sys, time, uuid
PING = uuid.UUID("58bc9ae9-c7a8-45e4-a11c-efbb67199425")
host = sys.argv[1]; port = 24454; n = int(sys.argv[2]) if len(sys.argv) > 2 else 30
s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM); s.settimeout(1.0)
ok = 0; rtts = []; miss = []
for i in range(n):
    pid = uuid.uuid4(); t0 = time.time()
    pl = pid.bytes + struct.pack(">q", int(t0 * 1000))
    s.sendto(b"\xff" + PING.bytes + bytes([len(pl)]) + pl, (host, port))
    try:
        while True:
            d, a = s.recvfrom(2048)
            if d[:16] == pid.bytes:
                ok += 1; rtts.append(int((time.time() - t0) * 1000)); break
    except socket.timeout:
        miss.append(i)
    except OSError:
        miss.append(i)
    time.sleep(max(0, 1 - (time.time() - t0)))
print(f"{host}: {ok}/{n} replies, rtt min/avg/max {min(rtts) if rtts else '-'}/{sum(rtts)//max(1,len(rtts))}/{max(rtts) if rtts else '-'} ms, missed {miss}")
