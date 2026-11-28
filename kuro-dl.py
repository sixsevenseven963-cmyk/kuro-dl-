#!/usr/bin/env python3
"""
Kuro-DL — SoundCloud Downloader CLI
====================================
Lightweight CLI untuk download track dari SoundCloud tanpa aplikasi.

by: techhunters-backup
License: MIT
"""

import os
import re
import sys
import time

try:
    import requests
except ImportError:
    print("[!] 'requests' belum terinstall. Jalanin: pip install requests")
    sys.exit(1)

USER_AGENT = "Mozilla/5.0 (Linux; Android 13) AppleWebKit/537.36"
CLIENT_ID = "zQBXL76oebJv6L1OhUMMtNEmdG6Th0wF"
OUTPUT_DIR = "/sdcard/Music/KuroDL"
API_BASE = "https://api-v2.soundcloud.com"
SOUNDCLOUD_HOME = "https://soundcloud.com"
SEARCH_LIMIT = 10

def banner():
    print("╔══════════════════════════════════════════╗")
    print("║        KURO-DL — SoundCloud CLI         ║")
    print("║  by: techhunters-backup  |  MIT License  ║")
    print("╚══════════════════════════════════════════╝")

def safe_filename(name):
    name = re.sub(r'[<>:"/\\|?*]', '_', name)
    name = re.sub(r'\s+', ' ', name).strip()
    return name[:100]

def format_duration(ms):
    total = ms // 1000
    mm, ss = divmod(total, 60)
    return f"{mm}:{ss:02d}"

def format_size(bytes_size):
    return f"{bytes_size / (1024 * 1024):.2f} MB"

def refresh_client_id():
    print("[*] Scraping client_id baru dari SoundCloud...")
    try:
        r = requests.get(SOUNDCLOUD_HOME, headers={"User-Agent": USER_AGENT}, timeout=15)
        js_urls = re.findall(r'https://a-v2\.sndcdn\.com/assets/[^"]+\.js', r.text)
        print(f"    Found {len(js_urls)} JS assets")
        for url in js_urls:
            try:
                js = requests.get(url, headers={"User-Agent": USER_AGENT}, timeout=10).text
                match = re.search(r'client_id:"([a-zA-Z0-9]{20,})"', js)
                if match:
                    new_cid = match.group(1)
                    print(f"[✓] Client ID baru: {new_cid}")
                    return new_cid
            except Exception:
                continue
    except Exception as e:
        print(f"[!] Scrape error: {e}")
    return None

def search_tracks(query, client_id, limit=SEARCH_LIMIT):
    url = f"{API_BASE}/search/tracks"
    params = {"q": query, "client_id": client_id, "limit": limit}
    try:
        r = requests.get(url, params=params, headers={"User-Agent": USER_AGENT}, timeout=15)
        if r.status_code == 401:
            print("[!] Client ID expired, scraping ulang...")
            new_cid = refresh_client_id()
            if new_cid:
                params["client_id"] = new_cid
                r = requests.get(url, params=params, headers={"User-Agent": USER_AGENT}, timeout=15)
        if r.status_code != 200:
            print(f"[!] Search error: HTTP {r.status_code}")
            return []
        return r.json().get("collection", [])
    except Exception as e:
        print(f"[!] Search exception: {e}")
        return []

def get_stream_url(track_id, client_id):
    url = f"{API_BASE}/tracks/{track_id}/stream"
    params = {"client_id": client_id}
    try:
        r = requests.get(url, params=params, headers={"User-Agent": USER_AGENT},
                         stream=True, allow_redirects=True, timeout=30)
        if r.status_code == 200:
            return r
        print(f"[!] Stream error: HTTP {r.status_code}")
        return None
    except Exception as e:
        print(f"[!] Stream exception: {e}")
        return None

def download_track(track, client_id, output_dir=OUTPUT_DIR):
    title = track.get("title", "unknown")
    user = (track.get("user") or {}).get("username", "unknown")
    track_id = track.get("id")
    filename = f"{safe_filename(user)} - {safe_filename(title)}.mp3"
    filepath = os.path.join(output_dir, filename)
    if os.path.exists(filepath):
        print(f"[~] Skip (udah ada): {filename}")
        return True
    print(f"[*] Downloading: {user} - {title}")
    r = get_stream_url(track_id, client_id)
    if not r:
        return False
    os.makedirs(output_dir, exist_ok=True)
    total = 0
    try:
        with open(filepath, "wb") as f:
            for chunk in r.iter_content(chunk_size=8192):
                if chunk:
                    f.write(chunk)
                    total += len(chunk)
        print(f"[✓] Saved: {filename} ({format_size(total)})")
        return True
    except Exception as e:
        print(f"[!] Write error: {e}")
        if os.path.exists(filepath):
            os.remove(filepath)
        return False

def display_tracks(tracks):
    print(f"\n[✓] Ditemukan {len(tracks)} track:\n")
    for i, t in enumerate(tracks, 1):
        user = (t.get("user") or {}).get("username", "Unknown")
        title = t.get("title", "Untitled")
        dur = format_duration(t.get("duration", 0))
        print(f"  [{i:2}] {user} — {title}  ({dur})")
    print()

def prompt_choice(tracks):
    while True:
        choice = input(f"Pilih nomor (1-{len(tracks)}), 'a' untuk semua, atau 'q' untuk keluar: ").strip().lower()
        if choice == "q":
            return []
        if choice == "a":
            return list(range(len(tracks)))
        try:
            num = int(choice)
            if 1 <= num <= len(tracks):
                return [num - 1]
        except ValueError:
            pass
        print("[!] Input tidak valid.")

def main():
    banner()
    if len(sys.argv) < 2:
        print("\nUsage:")
        print("  python3 kuro-dl.py <keyword>")
        print("  python3 kuro-dl.py \"lofi hip hop\"")
        sys.exit(1)
    query = " ".join(sys.argv[1:])
    print(f"\n[*] Query: {query}")
    global CLIENT_ID
    tracks = search_tracks(query, CLIENT_ID)
    if not tracks:
        new_cid = refresh_client_id()
        if new_cid:
            CLIENT_ID = new_cid
            tracks = search_tracks(query, CLIENT_ID)
    if not tracks:
        print("[!] Tidak ada hasil. Coba query lain.")
        sys.exit(1)
    display_tracks(tracks)
    selected = prompt_choice(tracks)
    if not selected:
        print("[~] Dibatalkan.")
        return
    print()
    success = 0
    failed = 0
    start = time.time()
    for idx in selected:
        if download_track(tracks[idx], CLIENT_ID):
            success += 1
        else:
            failed += 1
    elapsed = time.time() - start
    print()
    print("╔══════════════════════════════════════════╗")
    print("║              SELESAI                     ║")
    print("╠══════════════════════════════════════════╣")
    print(f"║  Sukses  : {success:<30}║")
    print(f"║  Gagal   : {failed:<30}║")
    print(f"║  Waktu   : {elapsed:.1f}s{'':<25}║")
    print(f"║  Output  : {OUTPUT_DIR:<30}║")
    print("╚══════════════════════════════════════════╝")

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n[~] Interrupted by user.")
        sys.exit(0)
