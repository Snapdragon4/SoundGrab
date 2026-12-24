# -*- mode: python ; coding: utf-8 -*-


a = Analysis(
    ['app_multi.py'],
    pathex=[],
    binaries=[('ffmpeg/ffmpeg.exe', '.'), ('C:/Users/Emi/AppData/Local/Microsoft/WinGet/Packages/Gyan.FFmpeg_Microsoft.Winget.Source_8wekyb3d8bbwe/ffmpeg-9.1-full_build/bin/ffprobe.exe', '.')],
    datas=[('icona.ico', '.'), ('icona.png', '.'), ('sfondo.png', '.')],
    hiddenimports=[],
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[],
    noarchive=False,
    optimize=0,
)
pyz = PYZ(a.pure)

exe = EXE(
    pyz,
    a.scripts,
    [],
    exclude_binaries=True,
    name='SoundGrab',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=False,
    console=False,
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
    icon=['icona.ico'],
)
# Modalità "onedir": cartella dist/SoundGrab con exe + librerie già estratte.
# L'installer la copia in Programmi, così all'avvio non si decomprime nulla
# (con "onefile" ogni avvio estraeva ~200 MB in una cartella temporanea).
coll = COLLECT(
    exe,
    a.binaries,
    a.datas,
    strip=False,
    upx=False,
    upx_exclude=[],
    name='SoundGrab',
)
