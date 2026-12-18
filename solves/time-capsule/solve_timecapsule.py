#!/usr/bin/env python3
# time-capsule: key = sha256(str(ms_timestamp))[:16], AES-CBC.
# Note says sealed 28 Nov 2026, 11:47 PM, Chennai (IST = UTC+5:30).
# Brute-force every millisecond in that minute (and widen if needed).
import hashlib, datetime, sys
from Crypto.Cipher import AES

d = r"C:\Users\stali\OneDrive\Desktop\Shaastra CTF\challenges\time-capsule\c1_time_capsule_extracted"
blob = open(d + r"\capsule.bin", "rb").read()
iv, ct = blob[:16], blob[16:]

# IST is UTC+5:30
ist = datetime.timezone(datetime.timedelta(hours=5, minutes=30))

def try_range(start_dt, seconds):
    base_ms = int(start_dt.timestamp() * 1000)
    for off in range(seconds * 1000):
        ms = base_ms + off
        key = hashlib.sha256(str(ms).encode()).digest()[:16]
        pt = AES.new(key, AES.MODE_CBC, iv).decrypt(ct)
        # valid PKCS7 padding check
        pad = pt[-1]
        if 1 <= pad <= 16 and pt[-pad:] == bytes([pad]) * pad:
            try:
                text = pt[:-pad].decode()
            except Exception:
                continue
            if "Shaastra{" in text or all(32 <= b < 127 or b in (9,10,13) for b in pt[:-pad]):
                print("FOUND ms =", ms, "->", start_dt + datetime.timedelta(milliseconds=off))
                print(text)
                return text, ms
    return None

# 11:47 PM on 2026-11-28
start = datetime.datetime(2026, 11, 28, 23, 47, 0, tzinfo=ist)
res = try_range(start, 60)
if not res:
    print("not in 23:47 minute, widening to whole hour 23:00-23:59")
    res = try_range(datetime.datetime(2026, 11, 28, 23, 0, 0, tzinfo=ist), 3600)
if not res:
    print("not in hour, widening to whole day")
    res = try_range(datetime.datetime(2026, 11, 28, 0, 0, 0, tzinfo=ist), 86400)
print("RESULT:", res)
