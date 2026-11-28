cat > /sdcard/kuro-dl/README.md << 'EOF'
# Kuro-DL — SoundCloud CLI Downloader

Lightweight CLI untuk download track dari SoundCloud tanpa aplikasi.

## 📌 Tentang

Dibuat berdasarkan **reverse engineering APK Kuro v3.9.1** — music player open source komunitas:
- GitHub: [ayashiiiyo/kuro](https://github.com/ayashiiiyo/kuro)
- License: MIT

## ✨ Fitur

- 🔍 Search track by keyword
- 🎵 Download MP3 dari SoundCloud
- 🔄 Auto-refresh `client_id` jika expired
- 📦 Batch download (pilih `a`)
- 🎨 Output rapi dengan UI box
- 🛡️ Skip track yang sudah didownload
- 📂 Output ke `/sdcard/Music/KuroDL/`

## 🚀 Instalasi

### Termux
```bash
pkg install python -y
pip install requests
