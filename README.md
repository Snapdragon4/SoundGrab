# SoundGrab 🎧

**Your music, offline.**

![SoundGrab in English](screenshots/soundgrab-en.png)

| Italiano | Română |
|---|---|
| ![SoundGrab in italiano](screenshots/soundgrab-it.png) | ![SoundGrab în română](screenshots/soundgrab-ro.png) |

SoundGrab is a free Windows app that saves audio from YouTube and YouTube
Music links onto your own computer — single tracks or whole playlists,
in MP3, FLAC or M4A, at 128/192/320 kbps.

## Features

- 🎵 Single tracks and full playlists, with a preview to pick which tracks to keep
- 🌍 Interface in Italian, English and Romanian — switch instantly, no restart
- 📊 Music-folder statistics: track count, space used, last added
- 🕘 Recent downloads and quick shortcuts in the sidebar
- 🔄 Automatic update check on startup
- 🪟 Resizable window, sharp on high-DPI displays, fast startup

## Download

Grab `SoundGrab Setup.exe` from the [Releases](../../releases) page and run it.

## Run from source

```powershell
pip install -r requirements.txt
python app_multi.py
```

Building the installer needs PyInstaller, Inno Setup 6, and `ffmpeg.exe` /
`ffprobe.exe` placed in an `ffmpeg/` folder next to the spec file:

```powershell
python -m PyInstaller --noconfirm "Music Download.spec"
ISCC.exe setup.iss
```

## Notice

SoundGrab is a tool for personal use. Only download content you have the
right to save, and respect YouTube's terms of service and copyright law.
The author is not responsible for how the program is used. SoundGrab does
not collect personal data. YouTube is a trademark of Google LLC; this
project is not affiliated with Google or YouTube.

## License

[MIT](LICENSE)
