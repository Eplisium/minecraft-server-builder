#!/usr/bin/env python3
"""Ping a Simple Voice Chat server over UDP. Proves the voice port end to end (a UDP port can't be 'checked open' with nc).

Usage: svcping.py <host> [port=24454] [tries=3]   -> exit 0 and "PONG from ..." on reply, exit 1 "NO PONG" otherwise.
Needs `allow_pings=true` in plugins/voicechat/voicechat-server.properties (the default).
Wire format (SVC 2.6.x, de.maxhenkel.voicechat.debug.PingHandler): 0xFF + PING_V1 uuid (16 B) + varint len + payload,
payload = ping id uuid (16 B) + long millis; the server echoes the raw payload, so the reply starts with the ping id.
Stdlib only: runs on WSL, Windows python.exe, macOS and a GitHub Actions runner unchanged.
"""
import socket
import struct
import sys
import time
import uuid

PING_V1 = uuid.UUID("58bc9ae9-c7a8-45e4-a11c-efbb67199425")


def main():
    if len(sys.argv) < 2:
        print(__doc__)
        sys.exit(2)
    host = sys.argv[1]
    port = int(sys.argv[2]) if len(sys.argv) > 2 else 24454
    tries = int(sys.argv[3]) if len(sys.argv) > 3 else 3
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    s.settimeout(1.5)
    for i in range(tries):
        pid = uuid.uuid4()
        t0 = int(time.time() * 1000)
        payload = pid.bytes + struct.pack(">q", t0)          # 24 bytes -> one-byte varint
        s.sendto(b"\xff" + PING_V1.bytes + bytes([len(payload)]) + payload, (host, port))
        try:
            data, addr = s.recvfrom(2048)
            if data[:16] == pid.bytes:
                print(f"PONG from {addr[0]}:{addr[1]} in {int(time.time() * 1000) - t0} ms")
                sys.exit(0)
        except socket.timeout:
            print(f"timeout {i + 1}/{tries}")
        except OSError as e:                                  # ICMP unreachable surfaces here on some OSes
            print(f"error {i + 1}/{tries}: {e}")
    print("NO PONG")
    sys.exit(1)


if __name__ == "__main__":
    main()
