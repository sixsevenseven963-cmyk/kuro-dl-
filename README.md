cat > /sdcard/kuro-dl/README.md << 'EOF'
# 🎵 Kuro-DL — SoundCloud CLI Downloader

> **Reverse Engineering Project #1**  
> by **techhunters-backup**

Lightweight CLI untuk download track dari SoundCloud langsung dari **Termux**, tanpa aplikasi Android, tanpa iklan, tanpa ribet.

---

## 🧠 Latar Belakang

Project ini lahir dari eksperimen **reverse engineering** pertama gua:
1. Decompile APK **[Kuro v3.9.1](https://github.com/ayashiiiyo/kuro)** (open source) pakai `apktool`.
2. Bongkar smali, cari cara app scraping `client_id` SoundCloud.
3. Nemuin logic di `smali/kuro/p/Jd0.smali` → app scrape JS SoundCloud buat dapetin `client_id`.
4. Ekstrak `client_id` dari `a-v2.sndcdn.com/assets/*.js`.
5. Bikin CLI Python yang nembak **SoundCloud API v2** langsung dari Termux.

**Hasil:** Download lagu SoundCloud **tanpa app**, tanpa ads, cuma pakai `curl` + `requests`.

---

## ✨ Fitur

- 🔍 **Search track** by keyword
- 🎵 **Download MP3** dari SoundCloud (stream langsung)
- 🔄 **Auto-refresh `client_id`** kalau expired
- 📦 **Batch download** (pilih `a` untuk semua hasil)
- 🛡️ **Skip** track yang udah didownload
- 📂 Output rapi ke `/sdcard/Music/KuroDL/`
- 🎨 UI box ASCII, enak diliat di Termux

---

## 🚀 Instalasi

### Termux (Android)
```bash
pkg install python git -y
pip install requests
git clone https://github.com/sixsevenseven963-cmyk/kuro-dl-.git
cd kuro-dl-
python3 kuro-dl.py lofi
