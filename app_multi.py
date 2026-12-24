"""
Music Download — versione multilingua (italiano, inglese, rumeno).
Non si avvia da solo: usa run("en") o run("ro") dai launcher app_en.py / app_ro.py.

Requisiti:
    pip install yt-dlp pillow
    ffmpeg nel PATH (incluso nell'exe)
"""

import io
import math
import random
import os
import re
import sys
import threading
import urllib.request
import webbrowser
import tkinter as tk
from datetime import datetime
from tkinter import filedialog, messagebox, ttk

import yt_dlp
from PIL import Image, ImageDraw, ImageTk

MODELLI_NOME = {
    "nome_artista_titolo": "%(artist,uploader)s - %(title)s",
    "nome_titolo": "%(title)s",
    "nome_traccia": "%(playlist_index|)s%(playlist_index& - |)s%(artist,uploader)s - %(title)s",
}


def modello_da_scelta(etichetta):
    """Converte il testo mostrato nel menu nel modello di nome di yt-dlp."""
    for chiave, modello in MODELLI_NOME.items():
        if t(chiave) == etichetta:
            return modello
    return MODELLI_NOME["nome_artista_titolo"]
LARGHEZZA = 880  # larghezza finestra (px)
ALTEZZA = 700    # altezza finestra (px)
TEMA_SCURO = False  # ricordato anche al cambio lingua

CARTELLA_DEFAULT = os.path.join(os.path.expanduser("~"), "Desktop", "Musica")
LINGUA = "en"  # impostata da run()
VERSIONE = "1.1"
REPO_GITHUB = "Snapdragon4/SoundGrab"  # per gli aggiornamenti automatici

TESTI = {
    "it": {
        "online": "Connesso", "offline": "Non connesso",
        "nome_artista_titolo": "Artista - Titolo", "nome_titolo": "Titolo", "nome_traccia": "N. traccia - Artista - Titolo",
        "apri_cartella": "Apri cartella", "qualita": "Qualità:", "formato": "Formato:", "riprove": "Riprove:", "nome_file": "Nome file:", "tema_scuro": "Tema: Scuro", "tema_chiaro": "Tema: Chiaro",
        "marchio1": "SOUND", "marchio2": "GRAB", "lingua": "Lingua: IT",
        "nav_scarica": "Scarica", "nav_cronologia": "Cronologia",
        "auto_off": "Auto: OFF", "auto_on": "Auto: ON",
        "titolo_scarica": "Scarica musica", "sottotitolo": "Your music, offline", "aggiornamento": "Aggiorna a", "aggiornando": "Aggiorno…", "titolo_cronologia": "Cronologia download",
        "link": "Link", "playlist": "Scarica playlist intere", "cartella": "Cartella",
        "sfoglia": "Sfoglia…", "pronto": "Pronto.", "anteprima": "Anteprima",
        "scarica": "Scarica", "scegli_titolo": "Scegli i brani da scaricare",
        "scegli_testo": "{n} brani — togli la spunta a quelli che non vuoi:",
        "seleziona_tutti": "Seleziona tutti", "deseleziona_tutti": "Deseleziona tutti",
        "scarica_selezionati": "Scarica i selezionati",
        "attenzione": "Attenzione", "incolla_playlist": "Incolla prima il link di una playlist.",
        "inserisci_link": "Inserisci un link.", "nessun_brano": "Non hai selezionato nessun brano.",
        "errore_anteprima": "Errore anteprima", "errore_playlist": "Non riesco a leggere la playlist:",
        "carico_elenco": "Carico l'elenco dei brani…",
        "trovati": "Trovati {n} brani. Scegli quali scaricare.",
        "auto_attivo": "Auto attivo. Copia un link da YouTube Music…",
        "auto_disattivato": "Auto disattivato.",
        "in_attesa": "In attesa di un nuovo link…",
        "scaricato": "Scaricato! In attesa di un nuovo link…",
        "errore": "Errore: {e}", "scaricando": "Scaricando…",
        "conversione": "Conversione in MP3 e copertina…",
        "elaboro": "({i}/{n}) Elaboro il link…",
        "completati": "Completati: {ok}. Errori: {n}.",
        "falliti": "Alcuni download sono falliti", "fatto": "Fatto",
        "completati_in": "Download completati in:", "brano_singolo": "Brano singolo",
        "senza_titolo": "(senza titolo)", "secondi_rimasti": "{eta}s rimasti", "ultimi": "Ultimi download",
        "nessun_download": "Nessun download ancora", "scorciatoie": "Scorciatoie",
        "sc_musica": "Musica", "sc_incolla": "Incolla", "statistiche": "La tua musica",
        "st_brani": "Brani", "st_spazio": "Spazio occupato", "st_ultimo": "Ultimo aggiunto",
    },
    "en": {
        "online": "Connected", "offline": "Offline",
        "nome_artista_titolo": "Artist - Title", "nome_titolo": "Title", "nome_traccia": "Track no. - Artist - Title",
        "apri_cartella": "Open folder", "qualita": "Quality:", "formato": "Format:", "riprove": "Retries:", "nome_file": "File name:", "tema_scuro": "Theme: Dark", "tema_chiaro": "Theme: Light",
        "marchio1": "SOUND", "marchio2": "GRAB", "lingua": "Language: EN",
        "nav_scarica": "Download", "nav_cronologia": "History",
        "auto_off": "Auto: OFF", "auto_on": "Auto: ON",
        "titolo_scarica": "Download music", "sottotitolo": "Your music, offline", "aggiornamento": "Update to", "aggiornando": "Updating…", "titolo_cronologia": "Download history",
        "link": "Link", "playlist": "Download full playlists", "cartella": "Folder",
        "sfoglia": "Browse…", "pronto": "Ready.", "anteprima": "Preview",
        "scarica": "Download", "scegli_titolo": "Choose tracks to download",
        "scegli_testo": "{n} tracks — uncheck the ones you don't want:",
        "seleziona_tutti": "Select all", "deseleziona_tutti": "Deselect all",
        "scarica_selezionati": "Download selected",
        "attenzione": "Warning", "incolla_playlist": "Paste a playlist link first.",
        "inserisci_link": "Enter a link.", "nessun_brano": "You haven't selected any track.",
        "errore_anteprima": "Preview error", "errore_playlist": "Can't read the playlist:",
        "carico_elenco": "Loading track list…",
        "trovati": "Found {n} tracks. Choose which to download.",
        "auto_attivo": "Auto on. Copy a link from YouTube Music…",
        "auto_disattivato": "Auto off.",
        "in_attesa": "Waiting for a new link…",
        "scaricato": "Downloaded! Waiting for a new link…",
        "errore": "Error: {e}", "scaricando": "Downloading…",
        "conversione": "Converting to MP3 and adding cover…",
        "elaboro": "({i}/{n}) Processing link…",
        "completati": "Completed: {ok}. Errors: {n}.",
        "falliti": "Some downloads failed", "fatto": "Done",
        "completati_in": "Downloads completed in:", "brano_singolo": "Single track",
        "senza_titolo": "(untitled)", "secondi_rimasti": "{eta}s left", "ultimi": "Recent downloads",
        "nessun_download": "No downloads yet", "scorciatoie": "Shortcuts",
        "sc_musica": "Music", "sc_incolla": "Paste", "statistiche": "Your music",
        "st_brani": "Tracks", "st_spazio": "Space used", "st_ultimo": "Last added",
    },
    "ro": {
        "online": "Conectat", "offline": "Deconectat",
        "nome_artista_titolo": "Artist - Titlu", "nome_titolo": "Titlu", "nome_traccia": "Nr. - Artist - Titlu",
        "apri_cartella": "Deschide dosarul", "qualita": "Calitate:", "formato": "Format:", "riprove": "Reîncercări:", "nome_file": "Nume fișier:", "tema_scuro": "Temă: Întunecată", "tema_chiaro": "Temă: Luminoasă",
        "marchio1": "SOUND", "marchio2": "GRAB", "lingua": "Limbă: RO",
        "nav_scarica": "Descarcă", "nav_cronologia": "Istoric",
        "auto_off": "Auto: OFF", "auto_on": "Auto: ON",
        "titolo_scarica": "Descarcă muzică", "sottotitolo": "Your music, offline", "aggiornamento": "Actualizează la", "aggiornando": "Actualizez…", "titolo_cronologia": "Istoricul descărcărilor",
        "link": "Link", "playlist": "Descarcă playlist-uri întregi", "cartella": "Dosar",
        "sfoglia": "Răsfoiește…", "pronto": "Gata.", "anteprima": "Previzualizare",
        "scarica": "Descarcă", "scegli_titolo": "Alege melodiile de descărcat",
        "scegli_testo": "{n} melodii — debifează-le pe cele pe care nu le vrei:",
        "seleziona_tutti": "Selectează tot", "deseleziona_tutti": "Deselectează tot",
        "scarica_selezionati": "Descarcă selectate",
        "attenzione": "Atenție", "incolla_playlist": "Lipește mai întâi linkul unei playlist.",
        "inserisci_link": "Introdu un link.", "nessun_brano": "Nu ai selectat nicio melodie.",
        "errore_anteprima": "Eroare la previzualizare",
        "errore_playlist": "Nu pot citi playlist-ul:",
        "carico_elenco": "Se încarcă lista melodiilor…",
        "trovati": "Am găsit {n} melodii. Alege care să fie descărcate.",
        "auto_attivo": "Auto activ. Copiază un link din YouTube Music…",
        "auto_disattivato": "Auto dezactivat.",
        "in_attesa": "Se așteaptă un link nou…",
        "scaricato": "Descărcat! Se așteaptă un link nou…",
        "errore": "Eroare: {e}", "scaricando": "Se descarcă…",
        "conversione": "Conversie în MP3 și copertă…",
        "elaboro": "({i}/{n}) Se procesează linkul…",
        "completati": "Finalizate: {ok}. Erori: {n}.",
        "falliti": "Unele descărcări au eșuat", "fatto": "Gata",
        "completati_in": "Descărcările au fost finalizate în:",
        "brano_singolo": "Melodie unică", "senza_titolo": "(fără titlu)",
        "secondi_rimasti": "{eta}s rămase", "ultimi": "Descărcări recente",
        "nessun_download": "Nicio descărcare încă", "scorciatoie": "Scurtături",
        "sc_musica": "Muzică", "sc_incolla": "Lipește", "statistiche": "Muzica ta",
        "st_brani": "Melodii", "st_spazio": "Spațiu ocupat", "st_ultimo": "Ultima adăugată",
    },
}


def t(chiave, **kw):
    testo = TESTI[LINGUA].get(chiave) or TESTI["en"][chiave]
    return testo.format(**kw) if kw else testo


def percorso_ffmpeg():
    base = getattr(sys, "_MEIPASS", None)
    if base and os.path.exists(os.path.join(base, "ffmpeg.exe")):
        return base
    return None


_CACHE_ICONE = {}


def crea_icona(tipo, dim=22, colore=(0, 36, 58)):
    chiave = (tipo, dim, colore)
    if chiave in _CACHE_ICONE:
        return _CACHE_ICONE[chiave].copy()
    img = _crea_icona_nuova(tipo, dim, colore)
    _CACHE_ICONE[chiave] = img
    return img.copy()


def _crea_icona_nuova(tipo, dim=22, colore=(0, 36, 58)):
    """Icona colorata e dettagliata, disegnata con antialias 4x.

    Tipi: 'scarica', 'occhio', 'cartella', 'orologio', 'cuffie', 'nota'.
    Le icone grandi (decorative) restano una silhouette del colore dato.
    Se il colore chiesto è bianco (pulsante primario), la freccia di
    download va in un cerchio bianco così resta colorata e leggibile.
    """
    import math
    from PIL import ImageFilter

    s = dim * 4
    q = lambda f: int(s * f)  # frazione della dimensione -> pixel
    img = Image.new("RGBA", (s, s), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)

    def gradiente(alto, basso):
        """Immagine con sfumatura verticale da 'alto' a 'basso' (tuple RGB)."""
        g = Image.new("RGB", (1, s))
        for y in range(s):
            t_ = y / max(1, s - 1)
            g.putpixel((0, y), tuple(int(alto[i] + (basso[i] - alto[i]) * t_)
                                     for i in range(3)))
        return g.resize((s, s)).convert("RGBA")

    def riempi(maschera, alto, basso):
        """Riempie la forma descritta da maschera(d) con una sfumatura."""
        m = Image.new("L", (s, s), 0)
        maschera(ImageDraw.Draw(m))
        img.paste(gradiente(alto, basso), (0, 0), m)

    def ombra(maschera):
        """Ombra morbida sotto la forma, per dare profondità."""
        m = Image.new("L", (s, s), 0)
        maschera(ImageDraw.Draw(m))
        m = m.filter(ImageFilter.GaussianBlur(s // 28))
        img.paste(Image.new("RGBA", (s, s), (10, 18, 36, 110)),
                  (0, q(0.03)), m.point(lambda v: v * 110 // 255))

    corallo, arancio = (255, 90, 60), (255, 154, 61)
    blu, blu_scuro = (64, 156, 255), (28, 96, 196)
    inchiostro = (16, 24, 40)

    if dim >= 64:  # decorativa: silhouette discreta
        c = colore + (255,)
        w = max(4, s // 10)
        if tipo == "nota":
            d.line([(q(0.34), q(0.70)), (q(0.34), q(0.22))], fill=c, width=w)
            d.line([(q(0.78), q(0.58)), (q(0.78), q(0.12))], fill=c, width=w)
            d.polygon([(q(0.34), q(0.22)), (q(0.78), q(0.12)), (q(0.78), q(0.30)),
                       (q(0.34), q(0.40))], fill=c)
            d.ellipse([q(0.14), q(0.60), q(0.44), q(0.86)], fill=c)
            d.ellipse([q(0.58), q(0.48), q(0.88), q(0.74)], fill=c)
        return img.resize((dim, dim), Image.LANCZOS)

    if tipo == "scarica":
        if tuple(colore) == (255, 255, 255):
            # Su fondo corallo: cerchio bianco, freccia corallo, vassoio blu notte
            d.ellipse([q(0.02), q(0.02), q(0.98), q(0.98)], fill=(255, 255, 255, 255))
            riempi(lambda m: (m.rounded_rectangle([q(0.42), q(0.16), q(0.58), q(0.46)],
                                                  radius=q(0.05), fill=255),
                              m.polygon([(q(0.28), q(0.40)), (q(0.72), q(0.40)),
                                         (q(0.50), q(0.66))], fill=255)),
                   corallo, arancio)
            d.line([(q(0.30), q(0.70)), (q(0.30), q(0.82)), (q(0.70), q(0.82)),
                    (q(0.70), q(0.70))], fill=(12, 20, 36, 255),
                   width=max(3, s // 14), joint="curve")
        else:
            ombra(lambda m: m.polygon([(q(0.36), q(0.06)), (q(0.64), q(0.06)),
                                       (q(0.64), q(0.42)), (q(0.84), q(0.42)),
                                       (q(0.50), q(0.74)), (q(0.16), q(0.42)),
                                       (q(0.36), q(0.42))], fill=255))
            riempi(lambda m: (m.rounded_rectangle([q(0.36), q(0.06), q(0.64), q(0.46)],
                                                  radius=q(0.06), fill=255),
                              m.polygon([(q(0.16), q(0.40)), (q(0.84), q(0.40)),
                                         (q(0.50), q(0.74))], fill=255)),
                   corallo, arancio)
            d.rounded_rectangle([q(0.40), q(0.10), q(0.50), q(0.40)],
                                radius=q(0.04), fill=(255, 176, 146, 255))
            w = max(4, s // 11)
            d.line([(q(0.14), q(0.72)), (q(0.14), q(0.88)), (q(0.86), q(0.88)),
                    (q(0.86), q(0.72))], fill=blu_scuro + (255,), width=w,
                   joint="curve")
            for x in (0.14, 0.86):
                d.ellipse([q(x) - w // 2, q(0.72) - w // 2,
                           q(x) + w // 2, q(0.72) + w // 2], fill=blu + (255,))

    elif tipo == "occhio":
        punti = []
        for i in range(41):  # palpebra superiore e inferiore (a mandorla)
            x = 0.04 + 0.92 * i / 40
            punti.append((q(x), q(0.50 - 0.30 * math.sin(math.pi * i / 40))))
        for i in range(40, -1, -1):
            x = 0.04 + 0.92 * i / 40
            punti.append((q(x), q(0.50 + 0.30 * math.sin(math.pi * i / 40))))
        ombra(lambda m: m.polygon(punti, fill=255))
        d.polygon(punti, fill=(255, 255, 255, 255))
        riempi(lambda m: m.ellipse([q(0.30), q(0.30), q(0.70), q(0.70)], fill=255),
               (96, 196, 255), blu_scuro)
        d.ellipse([q(0.41), q(0.41), q(0.59), q(0.59)], fill=inchiostro + (255,))
        d.ellipse([q(0.44), q(0.36), q(0.54), q(0.46)], fill=(255, 255, 255, 235))
        d.arc([q(0.04), q(0.18), q(0.96), q(0.82)], start=180, end=360,
              fill=inchiostro + (255,), width=max(3, s // 16))

    elif tipo == "cartella":
        ombra(lambda m: m.rounded_rectangle([q(0.05), q(0.24), q(0.95), q(0.86)],
                                            radius=q(0.07), fill=255))
        # retro con linguetta
        riempi(lambda m: (m.rounded_rectangle([q(0.05), q(0.20), q(0.46), q(0.36)],
                                              radius=q(0.06), fill=255),
                          m.rounded_rectangle([q(0.05), q(0.28), q(0.95), q(0.86)],
                                              radius=q(0.07), fill=255)),
               (255, 170, 40), (232, 116, 10))
        # foglio che spunta
        d.rounded_rectangle([q(0.15), q(0.24), q(0.85), q(0.78)],
                            radius=q(0.04), fill=(255, 255, 255, 255))
        for i, y in enumerate((0.36, 0.47, 0.58)):
            d.line([(q(0.24), q(y)), (q(0.76 - 0.12 * i), q(y))],
                   fill=(180, 196, 220, 255), width=max(2, s // 22))
        # fronte inclinato
        riempi(lambda m: m.polygon([(q(0.05), q(0.44)), (q(0.95), q(0.44)),
                                    (q(0.89), q(0.86)), (q(0.11), q(0.86))], fill=255),
               (255, 205, 70), (255, 150, 25))
        d.line([(q(0.05), q(0.44)), (q(0.95), q(0.44))],
               fill=(255, 240, 200, 255), width=max(2, s // 24))

    elif tipo == "orologio":
        ombra(lambda m: m.ellipse([q(0.06), q(0.06), q(0.94), q(0.94)], fill=255))
        riempi(lambda m: m.ellipse([q(0.06), q(0.06), q(0.94), q(0.94)], fill=255),
               corallo, arancio)
        d.ellipse([q(0.15), q(0.15), q(0.85), q(0.85)], fill=(255, 255, 255, 255))
        for i in range(12):  # tacche delle ore
            a = math.radians(i * 30)
            r1, r2 = (0.27, 0.33) if i % 3 == 0 else (0.30, 0.33)
            d.line([(q(0.5 + r1 * math.sin(a)), q(0.5 - r1 * math.cos(a))),
                    (q(0.5 + r2 * math.sin(a)), q(0.5 - r2 * math.cos(a)))],
                   fill=(120, 134, 158, 255), width=max(2, s // 26))
        w = max(3, s // 15)
        d.line([(q(0.5), q(0.5)), (q(0.5), q(0.28))],
               fill=inchiostro + (255,), width=w)                    # minuti
        d.line([(q(0.5), q(0.5)), (q(0.65), q(0.60))],
               fill=inchiostro + (255,), width=w)                    # ore
        d.line([(q(0.5), q(0.5)), (q(0.36), q(0.66))],
               fill=corallo + (255,), width=max(2, s // 24))         # secondi
        d.ellipse([q(0.45), q(0.45), q(0.55), q(0.55)], fill=corallo + (255,))

    elif tipo == "cuffie":
        ombra(lambda m: m.arc([q(0.14), q(0.10), q(0.86), q(0.88)], start=180,
                              end=360, fill=255, width=s // 7))
        w = max(5, s // 8)
        d.arc([q(0.14), q(0.10), q(0.86), q(0.88)], start=180, end=360,
              fill=corallo + (255,), width=w)
        d.arc([q(0.14), q(0.10), q(0.86), q(0.88)], start=200, end=320,
              fill=(255, 190, 150, 255), width=max(2, s // 26))
        for x0, x1 in ((0.05, 0.29), (0.71, 0.95)):  # padiglioni
            riempi(lambda m, a=x0, b=x1: m.rounded_rectangle(
                [q(a), q(0.48), q(b), q(0.90)], radius=q(0.09), fill=255),
                corallo, arancio)
            d.rounded_rectangle([q(x0 + 0.055), q(0.56), q(x1 - 0.055), q(0.82)],
                                radius=q(0.06), fill=(58, 32, 40, 255))
            d.rounded_rectangle([q(x0 + 0.03), q(0.52), q(x0 + 0.09), q(0.72)],
                                radius=q(0.03), fill=(255, 196, 168, 255))
        # microfono
        d.arc([q(0.55), q(0.55), q(0.95), q(1.02)], start=20, end=95,
              fill=(58, 32, 40, 255), width=max(3, s // 18))
        d.ellipse([q(0.52), q(0.90), q(0.66), q(1.0)], fill=inchiostro + (255,))

    elif tipo == "nota":
        ombra(lambda m: m.ellipse([q(0.12), q(0.58), q(0.46), q(0.88)], fill=255))
        viola, azzurro = (168, 92, 246), (64, 156, 255)
        riempi(lambda m: (m.rectangle([q(0.36), q(0.14), q(0.46), q(0.72)], fill=255),
                          m.rectangle([q(0.76), q(0.06), q(0.86), q(0.60)], fill=255),
                          m.polygon([(q(0.36), q(0.14)), (q(0.86), q(0.06)),
                                     (q(0.86), q(0.26)), (q(0.36), q(0.34))], fill=255),
                          m.ellipse([q(0.12), q(0.58), q(0.46), q(0.88)], fill=255),
                          m.ellipse([q(0.52), q(0.46), q(0.86), q(0.76)], fill=255)),
               viola, azzurro)
        d.ellipse([q(0.18), q(0.62), q(0.32), q(0.72)], fill=(206, 178, 255, 255))

    elif tipo == "globo":
        riempi(lambda m: m.ellipse([q(0.04), q(0.04), q(0.96), q(0.96)],
                                   fill=255),
               (56, 189, 248), (37, 99, 235))
        for box in ([q(0.16), q(0.22), q(0.50), q(0.46)],
                    [q(0.46), q(0.52), q(0.78), q(0.78)],
                    [q(0.60), q(0.14), q(0.86), q(0.36)]):
            d.ellipse(box, fill=(34, 197, 94, 255))
        d.ellipse([q(0.04), q(0.04), q(0.96), q(0.96)],
                  outline=(29, 78, 216, 255), width=max(2, s // 22))
        d.line([(q(0.04), q(0.50)), (q(0.96), q(0.50))],
               fill=(255, 255, 255, 160), width=max(2, s // 26))
        d.arc([q(0.30), q(0.04), q(0.70), q(0.96)], 90, 270,
              fill=(255, 255, 255, 160), width=max(2, s // 26))
        d.arc([q(0.30), q(0.04), q(0.70), q(0.96)], 270, 90,
              fill=(255, 255, 255, 160), width=max(2, s // 26))
        d.ellipse([q(0.20), q(0.12), q(0.44), q(0.28)],
                  fill=(255, 255, 255, 90))

    elif tipo == "appunti":
        # Tavoletta con foglio bianco, clip e righe di testo
        ombra(lambda m: m.rounded_rectangle(
            [q(0.20), q(0.10), q(0.80), q(0.92)], radius=q(0.08), fill=255))
        riempi(lambda m: m.rounded_rectangle(
            [q(0.20), q(0.10), q(0.80), q(0.92)], radius=q(0.08), fill=255),
            (196, 132, 74), (150, 94, 46))
        d.rounded_rectangle([q(0.27), q(0.20), q(0.73), q(0.85)],
                            radius=q(0.04), fill=(255, 255, 255, 255))
        riempi(lambda m: m.rounded_rectangle(
            [q(0.38), q(0.05), q(0.62), q(0.20)], radius=q(0.05), fill=255),
            (120, 140, 170), (80, 98, 128))
        d.ellipse([q(0.465), q(0.095), q(0.535), q(0.155)],
                  fill=(230, 238, 250, 255))
        for i, y in enumerate((0.34, 0.47, 0.60)):
            d.rounded_rectangle([q(0.34), q(y), q(0.66 - 0.08 * i), q(y + 0.045)],
                                radius=q(0.02), fill=(150, 170, 200, 255))
        d.line([(q(0.40), q(0.76)), (q(0.475), q(0.815)), (q(0.61), q(0.70))],
               fill=(255, 90, 60, 255), width=max(2, q(0.045)))

    return img.resize((dim, dim), Image.LANCZOS)



def percorso_risorsa(nome):
    base = getattr(sys, "_MEIPASS", None) or os.path.dirname(os.path.abspath(__file__))
    return os.path.join(base, nome)


def formato_dim(byte):
    if not byte:
        return "?"
    for unita in ("B", "KB", "MB", "GB"):
        if byte < 1024:
            return f"{byte:.0f} {unita}" if unita == "B" else f"{byte:.1f} {unita}"
        byte /= 1024
    return f"{byte:.1f} TB"


# Palette (restyle moderno): blu notte + accento corallo dell'icona
TESTO = "#ffffff"
SUBTESTO = "#aeb9cc"
ACCENTO = "#ff5a3c"
CIANO = ACCENTO          # nome storico: colore principale / barra di avanzamento
ROSA = "#ffe3da"
SIDEBAR_BG = "#0c1424"
PAGINA = "#f4f6fb"       # sfondo pagina (tema chiaro)
CARTA = "#ffffff"        # schede e campi (tema chiaro)
INCHIOSTRO = "#101828"   # titoli e testo nei campi (tema chiaro)
ETICHETTA = "#344054"
MUTED = "#667085"
BORDO = "#d9e1ec"

# Palette tema: chiaro -> scuro (le chiavi sono i colori della UI chiara)
MAPPA_SCURA = {
    PAGINA: "#0d1526",       # sfondo pagina
    CARTA: "#182238",        # schede, campi di testo, caselle di spunta
    INCHIOSTRO: "#f2f6ff",   # titoli e testo nei campi
    ETICHETTA: "#c3cede",    # etichette
    MUTED: "#93a3ba",        # dettagli
    BORDO: "#2a3a57",        # bordi di schede e campi
    ROSA: "#3a2a33",         # selezione cronologia
}
MAPPA_CHIARA = {v: k for k, v in MAPPA_SCURA.items()}


class AeroButton(tk.Canvas):
    """Pulsante moderno ad angoli arrotondati.

    stile: "primario" (accento pieno, azione principale),
           "secondario" (scheda chiara/scura con bordo),
           "nav" (voce di menu nella sidebar, con stato attivo),
           "ghost" (pulsante discreto nella sidebar).
    """

    def __init__(self, master, text, command=None, larghezza=150, altezza=38,
                 base=None, top=None, icona=None, sfondo=SIDEBAR_BG, corpo=None,
                 stile="secondario", dim_icona=18):
        super().__init__(master, width=larghezza, height=altezza,
                         highlightthickness=0, bd=0, bg=sfondo)
        self.command = command
        self.w, self.h = larghezza, altezza
        self.sfondo = sfondo
        self.stile = stile
        self.attivo = False
        self._testo = text
        self._icona_pil = icona
        self._dim_icona = dim_icona
        self._foto = None
        self.abilitato = True
        self._disegna(hover=False)
        self.bind("<Button-1>", self._click)
        self.bind("<Enter>", lambda e: self._disegna(hover=True))
        self.bind("<Leave>", lambda e: self._disegna(hover=False))

    def _lerp(self, a, b, t_):
        a = self.winfo_rgb(a); b = self.winfo_rgb(b)
        return "#%02x%02x%02x" % tuple(int((a[i] + (b[i] - a[i]) * t_) / 256) for i in range(3))

    def _punti(self, x0, y0, x1, y1, r):
        return [
            x0 + r, y0,  x1 - r, y0,
            x1, y0,      x1, y0 + r,
            x1, y1 - r,  x1, y1,
            x1 - r, y1,  x0 + r, y1,
            x0, y1,      x0, y1 - r,
            x0, y0 + r,  x0, y0,
        ]

    def _colori(self, hover):
        """(riempimento, bordo, testo) secondo stile, tema e stato."""
        if not self.abilitato:
            return ("#e4e9f2" if not TEMA_SCURO else "#1c2942"), BORDO, "#98a2b3"
        if self.stile == "primario":
            fill = self._lerp(ACCENTO, "#ffffff", 0.12) if hover else ACCENTO
            return fill, fill, "#ffffff"
        if self.stile == "nav":
            if self.attivo:
                return "#1b2740", "#1b2740", "#ffffff"
            return (("#141f36" if hover else SIDEBAR_BG),
                    ("#141f36" if hover else SIDEBAR_BG), "#aeb9cc")
        if self.stile == "ghost":
            fill = "#1b2a47" if hover else "#141f36"
            return fill, "#243350", "#dbe4f2"
        # secondario: segue il tema della pagina
        if TEMA_SCURO:
            return ("#1e2c49" if hover else "#182238"), "#2a3a57", "#f2f6ff"
        return ("#fbfcfe" if hover else CARTA), (ACCENTO if hover else BORDO), INCHIOSTRO

    def _disegna(self, hover):
        self.delete("all")
        riemp, bordo, testo_col = self._colori(hover)
        r = min(12, self.h // 2 - 1)
        self.create_polygon(self._punti(1, 1, self.w - 2, self.h - 2, r),
                            smooth=True, fill=riemp, outline=bordo, width=1)
        if self.stile == "nav" and self.attivo:
            self.create_rectangle(1, 10, 4, self.h - 10, fill=ACCENTO, outline="")
        # testo (+ icona) centrati come gruppo, o allineati a sinistra per la nav
        item = self.create_text(0, self.h / 2, text=self._testo, fill=testo_col,
                                font=("Segoe UI Semibold", 10), anchor="w")
        larg_testo = self.bbox(item)[2]
        larg_icona = 26 if self._icona_pil else 0
        x = (self.w - larg_testo - larg_icona) / 2
        if self._icona_pil:
            rgb = tuple(self.winfo_rgb(testo_col)[i] // 256 for i in range(3))
            self._foto = ImageTk.PhotoImage(crea_icona(self._icona_pil, dim=self._dim_icona, colore=rgb))
            self.create_image(x + larg_icona / 2, self.h / 2, image=self._foto)
            x += larg_icona
        self.coords(item, x, self.h / 2)

    def _click(self, _):
        if self.abilitato and self.command:
            self.command()

    def config_testo(self, testo):
        self._testo = testo
        self._disegna(hover=False)

    def abilita(self, valore=True):
        self.abilitato = valore
        self._disegna(hover=False)

    def set_attivo(self, valore):
        self.attivo = valore
        self._disegna(hover=False)

    def aggiorna_sfondo(self, sfondo):
        self.sfondo = sfondo
        self.configure(bg=sfondo)
        self._disegna(hover=False)



class App:
    def __init__(self, root: tk.Tk, stato=None):
        self.root = root
        root.title("SoundGrab")
        if stato is None:
            root.geometry(f"{LARGHEZZA}x{ALTEZZA}")
        root.resizable(True, True)
        root.minsize(820, 680)
        try:
            root.iconbitmap(percorso_risorsa("icona.ico"))
        except Exception:
            pass

        self.cartella = tk.StringVar(value=CARTELLA_DEFAULT)
        self.playlist = tk.BooleanVar(value=False)
        self.link = tk.StringVar(value="")
        self.qualita = tk.StringVar(value="320")
        self.formato = tk.StringVar(value="mp3")
        self.modello_nome = tk.StringVar(value="%(playlist_index|)s%(playlist_index& - |)s%(artist,uploader)s - %(title)s")
        self.riprove = tk.IntVar(value=2)

        self.auto_attivo = False
        self.ultimo_appunti = ""
        self.in_download = False
        self.coda = []
        self._refs_miniature = []

        self._configura_stile()

        self.bg_canvas = tk.Canvas(root, width=LARGHEZZA, height=ALTEZZA, highlightthickness=0, bd=0)
        self.bg_canvas.place(x=0, y=0, relwidth=1, relheight=1)
        self.bg_canvas.configure(bg=SIDEBAR_BG)

        self._costruisci_ui()
        self._timer_resize = None
        root.bind("<Configure>", self._su_ridimensiona)
        if stato:
            self._ripristina_stato(stato)

    def _ripristina_stato(self, stato):
        """Rimette link, opzioni, sezione e cronologia dopo il cambio lingua."""
        self.link.set(stato["link"])
        self.cartella.set(stato["cartella"])
        self.playlist.set(stato["playlist"])
        self.qualita.set(stato["qualita"])
        self.formato.set(stato["formato"])
        self.modello_nome.set(stato["modello_nome"])
        self.riprove.set(stato["riprove"])
        self._ultimi = stato["ultimi"]
        self._disegna_ultimi()
        for riga in reversed(stato["cronologia"]):
            self.history.insert(0, riga)
        self._mostra_sezione(stato["sezione"])
        self._aggiorna_statistiche()
        self._adatta_layout(self.root.winfo_width(), self.root.winfo_height())

    def _su_ridimensiona(self, evento):
        if evento.widget is not self.root:
            return
        # aggiornamento immediato, senza ritardo: il layout segue il mouse
        if (evento.width, evento.height) != getattr(self, "_dim_finestra", None):
            self._dim_finestra = (evento.width, evento.height)
            self._adatta_layout(evento.width, evento.height)

    def _adatta_layout(self, larghezza, altezza):
        """Adatta sidebar e pagine alla dimensione della finestra."""
        c = self.bg_canvas
        SIDEBAR = 204
        extra = altezza - ALTEZZA
        c.coords(self._rett_sidebar, 0, 0, SIDEBAR, altezza)
        for fin in (self._fin_scarica, self._fin_cronologia):
            c.itemconfigure(fin, width=max(200, larghezza - SIDEBAR),
                            height=altezza)
        if hasattr(self, "btn_lingua"):
            self.btn_lingua.place(x=larghezza - 28 - 96, y=16)
        # icona del marchio proporzionale all'altezza della finestra
        dim = max(56, min(104, int(72 * altezza / ALTEZZA)))
        if abs(dim - self._dim_icona_titolo) >= 4:
            self._dim_icona_titolo = dim
            self._foto_titolo = ImageTk.PhotoImage(
                self._icona_originale.resize((dim, dim), Image.LANCZOS))
            c.itemconfigure(self._img_titolo, image=self._foto_titolo)
        c.coords(self._txt_titolo, 24, 44 + dim)
        c.coords(self._txt_sottotitolo, 24, 68 + dim)
        for i, fin in enumerate(self._fin_nav):
            c.coords(fin, 24, 86 + dim + i * 50)
        # blocchi sidebar distribuiti in verticale
        spostamenti = [
            (self._lbl_ultimi, 24, 272, 0.30),
            (self._vuoto_ultimi, SIDEBAR // 2, 364, 0.30),
            (self._lbl_scorciatoie, 24, 466, 0.65),
        ]
        for item, x, y, fattore in spostamenti:
            c.coords(item, x, y + extra * fattore)
        c.coords(self._card_ultimi, 24, 286 + extra * 0.30,
                 SIDEBAR - 24, 442 + extra * 0.30)
        for i, (segno, testo) in enumerate(self._righe_ultimi):
            y = 322 + i * 46 + extra * 0.30
            c.coords(segno, 36, y)
            c.coords(testo, 54, y)
        for i, fin in enumerate(self._fin_scorciatoie):
            c.coords(fin, 24 + i * 54, 478 + extra * 0.65)
        for i, etichetta in enumerate(self._etichette_scorciatoie):
            c.coords(etichetta, 48 + i * 54, 544 + extra * 0.65)
        # orologio e versione ancorati in fondo
        c.coords(self._separatore, 24, altezza - 104, SIDEBAR - 24,
                 altezza - 103)
        c.coords(self.lbl_ora, 24, altezza - 78)
        c.coords(self._lbl_versione, 24, altezza - 48)
        if getattr(self, "_url_aggiornamento", None):
            self.btn_aggiorna.place(x=24, y=altezza - 142)
        # ridisegna subito: la pagina segue il mouse alla frequenza
        # di aggiornamento dello schermo, senza aspettare il prossimo giro
        if not getattr(self, "_in_layout", False):
            self._in_layout = True
            try:
                self.root.update_idletasks()
            finally:
                self._in_layout = False

    def _configura_stile(self):
        s = ttk.Style()
        try:
            s.theme_use("clam")
        except tk.TclError:
            pass
        self._stile_ttk(s)

    def _stile_ttk(self, s=None):
        """Menu a tendina, spinbox e barra con i colori del tema corrente."""
        s = s or ttk.Style()
        if TEMA_SCURO:
            campo, testo, bordo, freccia = "#182238", "#f2f6ff", "#2a3a57", ACCENTO
            trough = "#182238"
        else:
            campo, testo, bordo, freccia = CARTA, INCHIOSTRO, BORDO, MUTED
            trough = "#e4e9f2"
        for nome in ("TCombobox", "TSpinbox"):
            s.configure(nome, fieldbackground=campo, background=campo,
                        foreground=testo, bordercolor=bordo, arrowcolor=freccia,
                        lightcolor=campo, darkcolor=bordo, relief="flat")
            s.map(nome, fieldbackground=[("readonly", campo)],
                  foreground=[("readonly", testo)],
                  background=[("readonly", campo)])
        s.configure("Aero.Horizontal.TProgressbar",
                    troughcolor=trough, background=ACCENTO,
                    bordercolor=trough, lightcolor=ACCENTO, darkcolor=ACCENTO,
                    thickness=10)

    def _costruisci_ui(self):
        c = self.bg_canvas
        SIDEBAR = 204
        self._rett_sidebar = c.create_rectangle(0, 0, SIDEBAR, ALTEZZA,
                                                fill=SIDEBAR_BG, outline="")

        # Marchio: icona, nome, sottotitolo
        self._icona_originale = Image.open(percorso_risorsa("icona.png"))
        self._dim_icona_titolo = 72
        self._foto_titolo = ImageTk.PhotoImage(
            self._icona_originale.resize((72, 72), Image.LANCZOS))
        self._img_titolo = c.create_image(24, 24, image=self._foto_titolo,
                                          anchor="nw")
        self._txt_titolo = c.create_text(24, 116, text="SoundGrab", anchor="w",
                                         fill="#ffffff",
                                         font=("Segoe UI Semibold", 19))
        self._txt_sottotitolo = c.create_text(24, 140, text=t("sottotitolo"),
                                              anchor="w", fill=SUBTESTO,
                                              font=("Segoe UI", 9))

        # Navigazione
        self.nav = {}
        self._fin_nav = []
        voci = [("scarica", t("nav_scarica"), "scarica"),
                ("cronologia", t("nav_cronologia"), "orologio")]
        y = 158
        for chiave, testo, ic in voci:
            b = AeroButton(c, testo, command=lambda k=chiave: self._mostra_sezione(k),
                           larghezza=156, altezza=42, sfondo=SIDEBAR_BG,
                           icona=ic, stile="nav")
            self._fin_nav.append(c.create_window(24, y, anchor="nw", window=b))
            self.nav[chiave] = b
            y += 50

        # Ultimi download + equalizzatore nello spazio libero
        self._ultimi = []
        self._lbl_ultimi = c.create_text(24, 272, text=t("ultimi").upper(), anchor="w",
                      fill=SUBTESTO, font=("Segoe UI Semibold", 8))
        self._card_ultimi = c.create_rectangle(24, 286, SIDEBAR - 24, 442, fill="#101b30",
                           outline="#1d2a47")
        self._righe_ultimi = []
        for i in range(3):
            y = 322 + i * 46
            segno = c.create_text(36, y, text="", anchor="w",
                                  font=("Segoe UI Semibold", 10))
            testo = c.create_text(54, y, text="", anchor="w", fill="#dbe4f2",
                                  font=("Segoe UI", 8))
            self._righe_ultimi.append((segno, testo))
        self._vuoto_ultimi = c.create_text(
            SIDEBAR // 2, 364, text=t("nessun_download"), fill="#5f708c",
            font=("Segoe UI", 8))
        # Scorciatoie rapide: tre tessere con icona ed etichetta
        self._lbl_scorciatoie = c.create_text(24, 466, text=t("scorciatoie").upper(), anchor="w",
                      fill=SUBTESTO, font=("Segoe UI Semibold", 8))
        scorciatoie = [
            ("cartella", t("sc_musica"), self.apri_cartella),
            ("appunti", t("sc_incolla"), self.incolla_link),
            ("cuffie", "YT Music",
             lambda: webbrowser.open("https://music.youtube.com")),
        ]
        self._fin_scorciatoie = []
        self._etichette_scorciatoie = []
        for i, (ic, etichetta, comando) in enumerate(scorciatoie):
            x = 24 + i * 54
            b = AeroButton(c, "", command=comando, larghezza=48, altezza=52,
                           sfondo=SIDEBAR_BG, icona=ic, stile="ghost", dim_icona=26)
            self._fin_scorciatoie.append(
                c.create_window(x, 478, anchor="nw", window=b))
            self._etichette_scorciatoie.append(
                c.create_text(x + 24, 544, text=etichetta, fill=SUBTESTO,
                              font=("Segoe UI", 7)))

        # Orologio e versione in fondo alla sidebar
        self._separatore = c.create_rectangle(24, 596, SIDEBAR - 24, 597,
                                              fill="#1b2740", outline="")
        self.lbl_ora = c.create_text(24, 622, text="", fill=SUBTESTO,
                                     font=("Segoe UI", 8), anchor="w")
        self._aggiorna_orologio()
        self.btn_aggiorna = AeroButton(c, "", command=self._installa_aggiornamento,
                                       larghezza=156, altezza=36,
                                       sfondo=SIDEBAR_BG, icona="scarica",
                                       stile="primario", dim_icona=16)
        self._url_aggiornamento = None
        threading.Thread(target=self._controlla_aggiornamenti,
                         daemon=True).start()
        self._lbl_versione = c.create_text(24, 652, text=f"SoundGrab {VERSIONE}", fill="#5f708c",
                      font=("Segoe UI", 8), anchor="w")

        def scheda(padre):
            """Scheda bianca (o scura nel tema scuro) con bordo sottile."""
            f = tk.Frame(padre, bg=CARTA, highlightthickness=1,
                         highlightbackground=BORDO)
            f.pack(fill="x", padx=28, pady=(0, 10))
            return f

        def etichetta(padre, testo):
            tk.Label(padre, text=testo.upper(), bg=CARTA, fg=MUTED,
                     font=("Segoe UI Semibold", 8)).pack(anchor="w", padx=18,
                                                         pady=(10, 4))

        def campo(padre, variabile, font=("Segoe UI", 11)):
            e = tk.Entry(padre, textvariable=variabile, bg=CARTA, fg=INCHIOSTRO,
                         highlightthickness=1, highlightbackground=BORDO,
                         highlightcolor=ACCENTO, insertbackground=INCHIOSTRO,
                         relief="flat", font=font)
            return e

        # --- PAGINA SCARICA ---
        self.pag_scarica = tk.Frame(c, bg=PAGINA, highlightthickness=0)
        self._fin_scarica = c.create_window(SIDEBAR, 0, anchor="nw",
                                            window=self.pag_scarica,
                        width=LARGHEZZA - SIDEBAR, height=ALTEZZA)
        p = self.pag_scarica

        tk.Label(p, text=t("titolo_scarica"), bg=PAGINA, fg=INCHIOSTRO,
                 font=("Segoe UI Semibold", 20)).pack(anchor="w", padx=28,
                                                      pady=(18, 12))

        # Scheda link + playlist
        card = scheda(p)
        etichetta(card, t("link"))
        self.entry_link = campo(card, self.link)
        self.entry_link.pack(fill="x", padx=18, ipady=7)
        riga_play = tk.Frame(card, bg=CARTA)
        riga_play.pack(fill="x", padx=18, pady=(10, 16))
        self.chk = tk.Checkbutton(riga_play, text=t("playlist"), variable=self.playlist,
                                  bg=CARTA, fg=ETICHETTA, selectcolor=CARTA,
                                  relief="flat", activebackground=CARTA,
                                  activeforeground=INCHIOSTRO, font=("Segoe UI", 10),
                                  bd=0, highlightthickness=0)
        self.chk.pack(side="left")
        self.btn_anteprima = AeroButton(riga_play, t("anteprima"),
                                        command=self.anteprima_playlist, larghezza=140,
                                        altezza=36, sfondo=CARTA, icona="occhio",
                                        stile="secondario")
        self.btn_anteprima.pack(side="right")

        # Scheda cartella
        card = scheda(p)
        etichetta(card, t("cartella"))
        riga_cart = tk.Frame(card, bg=CARTA)
        riga_cart.pack(fill="x", padx=18, pady=(0, 16))
        self.entry_cart = campo(riga_cart, self.cartella, font=("Segoe UI", 10))
        self.entry_cart.pack(side="left", fill="x", expand=True, ipady=6)
        self.btn_sfoglia = AeroButton(riga_cart, t("sfoglia"), command=self.scegli_cartella,
                                      larghezza=104, altezza=34, sfondo=CARTA,
                                      stile="secondario")
        self.btn_sfoglia.pack(side="left", padx=(10, 0))

        # Avanzamento
        riga_stato = tk.Frame(p, bg=PAGINA)
        riga_stato.pack(fill="x", padx=28, pady=(6, 2))
        self.lbl_stato = tk.Label(riga_stato, text=t("pronto"), bg=PAGINA, fg=ETICHETTA,
                                  font=("Segoe UI Semibold", 10), anchor="w")
        self.lbl_stato.pack(side="left")
        self.lbl_pct = tk.Label(riga_stato, text="0%", bg=PAGINA, fg=ACCENTO,
                                font=("Segoe UI Semibold", 20))
        self.lbl_pct.pack(side="right")
        self.barra = ttk.Progressbar(p, mode="determinate", maximum=100,
                                     style="Aero.Horizontal.TProgressbar")
        self.barra.pack(fill="x", padx=28)
        riga_dett = tk.Frame(p, bg=PAGINA)
        riga_dett.pack(fill="x", padx=28, pady=(6, 0))
        self.lbl_dett = tk.Label(riga_dett, text="", bg=PAGINA, fg=MUTED,
                                 font=("Segoe UI", 9), anchor="w")
        self.lbl_dett.pack(side="left")
        self.lbl_vel = tk.Label(riga_dett, text="", bg=PAGINA, fg=MUTED,
                                font=("Segoe UI", 9), anchor="e")
        self.lbl_vel.pack(side="right")

        # Azioni principali
        riga_azioni = tk.Frame(p, bg=PAGINA)
        riga_azioni.pack(fill="x", padx=28, pady=(14, 0))
        self.btn_scarica = AeroButton(riga_azioni, t("scarica"), command=self.avvia,
                                      larghezza=200, altezza=48, sfondo=PAGINA,
                                      icona="scarica", stile="primario")
        self.btn_scarica.pack(side="left")
        self.btn_cartella = AeroButton(riga_azioni, t("apri_cartella"),
                                       command=self.apri_cartella, larghezza=170,
                                       altezza=48, sfondo=PAGINA, icona="cartella",
                                       stile="secondario")
        self.btn_cartella.pack(side="left", padx=(12, 0))

        # Statistiche cartella Musica
        card_st = scheda(p)
        card_st.pack_configure(pady=(14, 0))
        riga_st = tk.Frame(card_st, bg=CARTA)
        riga_st.pack(fill="x", padx=18, pady=10)
        tk.Label(riga_st, text=t("statistiche").upper(), bg=CARTA, fg=MUTED,
                 font=("Segoe UI Semibold", 8)).pack(side="left", padx=(0, 22))
        valori_st = []
        for chiave, corpo in (("st_brani", 14), ("st_spazio", 14),
                              ("st_ultimo", 9)):
            col = tk.Frame(riga_st, bg=CARTA)
            col.pack(side="left", padx=(0, 22))
            valore = tk.Label(col, text="—", bg=CARTA, fg=INCHIOSTRO,
                              font=("Segoe UI Semibold", corpo), anchor="w")
            valore.pack(anchor="w")
            tk.Label(col, text=t(chiave).upper(), bg=CARTA, fg=MUTED,
                     font=("Segoe UI Semibold", 7)).pack(anchor="w")
            valori_st.append(valore)
        (self.lbl_st_brani, self.lbl_st_spazio,
         self.lbl_st_ultimo) = valori_st

        # Opzioni in fondo: qualità, formato, nome file
        riga_opz = tk.Frame(p, bg=PAGINA)
        riga_opz.pack(side="bottom", fill="x", padx=28, pady=(0, 24))
        for testo, variabile, valori, larg in (
                (t("qualita"), self.qualita, ["128", "192", "320"], 8),
                (t("formato"), self.formato, ["mp3", "flac", "m4a"], 8)):
            col = tk.Frame(riga_opz, bg=PAGINA)
            col.pack(side="left", padx=(0, 18))
            tk.Label(col, text=testo.rstrip(":").upper(), bg=PAGINA, fg=MUTED,
                     font=("Segoe UI Semibold", 8)).pack(anchor="w", pady=(0, 4))
            ttk.Combobox(col, textvariable=variabile, width=larg, state="readonly",
                         values=valori).pack(anchor="w", ipady=2)
        col = tk.Frame(riga_opz, bg=PAGINA)
        col.pack(side="left", fill="x", expand=True)
        tk.Label(col, text=t("nome_file").rstrip(":").upper(), bg=PAGINA, fg=MUTED,
                 font=("Segoe UI Semibold", 8)).pack(anchor="w", pady=(0, 4))
        self.nome_scelto = tk.StringVar(value=t("nome_artista_titolo"))
        ttk.Combobox(col, state="readonly", values=[t(k) for k in MODELLI_NOME],
                     textvariable=self.nome_scelto).pack(fill="x", ipady=2)
        self.nome_scelto.trace_add("write", lambda *_: self.modello_nome.set(
            modello_da_scelta(self.nome_scelto.get())))

        # --- PAGINA CRONOLOGIA ---
        self.pag_cronologia = tk.Frame(c, bg=PAGINA, highlightthickness=0)
        self._fin_cronologia = c.create_window(SIDEBAR, 0, anchor="nw",
                                               window=self.pag_cronologia,
                        width=LARGHEZZA - SIDEBAR, height=ALTEZZA)
        q = self.pag_cronologia
        tk.Label(q, text=t("titolo_cronologia"), bg=PAGINA, fg=INCHIOSTRO,
                 font=("Segoe UI Semibold", 20)).pack(anchor="w", padx=28,
                                                      pady=(24, 18))
        cont_h = tk.Frame(q, bg=CARTA, highlightthickness=1,
                          highlightbackground=BORDO)
        cont_h.pack(fill="both", expand=True, padx=28, pady=(0, 28))
        self.history = tk.Listbox(cont_h, bg=CARTA, fg=ETICHETTA, relief="flat",
                                  font=("Segoe UI", 9), selectbackground=ROSA,
                                  selectforeground=INCHIOSTRO, highlightthickness=0,
                                  activestyle="none")
        hs = ttk.Scrollbar(cont_h, orient="vertical", command=self.history.yview)
        self.history.configure(yscrollcommand=hs.set)
        self.history.pack(side="left", fill="both", expand=True, padx=(8, 0), pady=8)
        hs.pack(side="right", fill="y", pady=8)

        self.btn_lingua = AeroButton(c, LINGUA.upper() + "  ▾",
                                     command=self.cambia_lingua,
                                     larghezza=96, altezza=34, sfondo=PAGINA,
                                     icona="globo", stile="secondario")
        self.btn_lingua.place(x=LARGHEZZA - 28 - 96, y=16)
        tk.Misc.lift(self.btn_lingua)
        self._mostra_sezione("scarica")
        self._aggiorna_statistiche()
        if TEMA_SCURO:
            self._applica_tema()


    # ---------------- Aggiornamento automatico ----------------
    def _controlla_aggiornamenti(self):
        """Chiede a GitHub se c'è una versione più nuova (in background)."""
        try:
            import json
            richiesta = urllib.request.Request(
                f"https://api.github.com/repos/{REPO_GITHUB}/releases/latest",
                headers={"User-Agent": "SoundGrab"})
            with urllib.request.urlopen(richiesta, timeout=10) as risposta:
                dati = json.load(risposta)
            tag = dati.get("tag_name", "").lstrip("vV")
            def numeri(v):
                return tuple(int(x) for x in re.findall(r"\d+", v))
            if numeri(tag) <= numeri(VERSIONE):
                return
            for asset in dati.get("assets", []):
                if asset["name"].lower().endswith(".exe"):
                    url = asset["browser_download_url"]
                    self.root.after(0, self._mostra_aggiornamento, tag, url)
                    return
        except Exception:
            pass  # niente rete o repo non ancora pubblico: silenzio

    def _mostra_aggiornamento(self, tag, url):
        self._url_aggiornamento = url
        self.btn_aggiorna.config_testo(f"{t('aggiornamento')} {tag}")
        self.btn_aggiorna.place(x=24, y=self.root.winfo_height() - 142)
        tk.Misc.lift(self.btn_aggiorna)

    def _installa_aggiornamento(self):
        if not self._url_aggiornamento:
            return
        self.btn_aggiorna.config_testo(t("aggiornando"))
        self.btn_aggiorna.abilita(False)
        threading.Thread(target=self._scarica_e_installa, daemon=True).start()

    def _scarica_e_installa(self):
        try:
            import subprocess, tempfile
            percorso = os.path.join(tempfile.gettempdir(),
                                    "SoundGrab Setup.exe")
            richiesta = urllib.request.Request(
                self._url_aggiornamento, headers={"User-Agent": "SoundGrab"})
            with urllib.request.urlopen(richiesta, timeout=120) as r, \
                    open(percorso, "wb") as f:
                while True:
                    blocco = r.read(1 << 20)
                    if not blocco:
                        break
                    f.write(blocco)
            # installazione silenziosa, poi l'app si chiude per farsi sostituire
            subprocess.Popen([percorso, "/SILENT", "/NORESTART",
                              "/CLOSEAPPLICATIONS"])
            self.root.after(500, self.root.destroy)
        except Exception:
            self.root.after(0, lambda: self.btn_aggiorna.abilita(True))

    def cambia_lingua(self):
        """Passa a it -> en -> ro e ricostruisce l'interfaccia."""
        global LINGUA
        self.auto_attivo = False  # ferma il monitoraggio degli appunti della vecchia UI
        ordine = ["it", "en", "ro"]
        LINGUA = ordine[(ordine.index(LINGUA) + 1) % len(ordine)]
        # stato salvato: la finestra resta aperta, cambia solo la lingua
        stato = {
            "link": self.link.get(), "cartella": self.cartella.get(),
            "playlist": self.playlist.get(), "qualita": self.qualita.get(),
            "formato": self.formato.get(),
            "modello_nome": self.modello_nome.get(),
            "riprove": self.riprove.get(), "ultimi": list(self._ultimi),
            "cronologia": list(self.history.get(0, "end")),
            "sezione": getattr(self, "_sezione", "scarica"),
        }
        # congela la finestra in un'immagine: sotto si ricostruisce la UI
        # nella nuova lingua, sopra resta la foto finché non è pronta,
        # così non si vede nessuno sfarfallio né chiusura
        copertura = None
        try:
            from PIL import ImageGrab
            x, y = self.root.winfo_rootx(), self.root.winfo_rooty()
            foto = ImageGrab.grab(
                bbox=(x, y, x + self.root.winfo_width(),
                      y + self.root.winfo_height()))
            foto = foto.resize((self.root.winfo_width(),
                                self.root.winfo_height()))
            self._foto_copertura = ImageTk.PhotoImage(foto)
            copertura = tk.Label(self.root, image=self._foto_copertura,
                                 bd=0, highlightthickness=0)
            copertura.place(x=0, y=0, relwidth=1, relheight=1)
            copertura.lift()
            self.root.update_idletasks()
        except Exception:
            copertura = None
        for w in self.root.winfo_children():
            if w is not copertura:
                w.destroy()
        App(self.root, stato=stato)
        if copertura is not None:
            copertura.lift()
            self.root.update_idletasks()
            self.root.after(30, copertura.destroy)

    def _mostra_sezione(self, chiave):
        self._sezione = chiave
        if chiave == "cronologia":
            self.pag_scarica.lower()
            self.pag_cronologia.lift()
        else:
            self.pag_cronologia.lower()
            self.pag_scarica.lift()
        for nome, b in self.nav.items():
            b.set_attivo(nome == chiave)
        if hasattr(self, "btn_lingua"):
            tk.Misc.lift(self.btn_lingua)

    # ---------------- Cronologia ----------------
    def aggiungi_storico(self, testo, ok=True):
        ora = datetime.now().strftime("%H:%M")
        segno = "✓" if ok else "✗"
        self.history.insert(0, f" {segno}  [{ora}]  {testo}")
        self.history.itemconfig(0, foreground="#1a9e54" if ok else "#e5484d")
        self._ultimi.insert(0, (testo, ok))
        self._ultimi = self._ultimi[:3]
        self._disegna_ultimi()
        if ok:
            self._aggiorna_statistiche()

    def _disegna_ultimi(self):
        c = self.bg_canvas
        c.itemconfigure(self._vuoto_ultimi,
                        state="hidden" if self._ultimi else "normal")
        for i, (segno_id, testo_id) in enumerate(self._righe_ultimi):
            if i < len(self._ultimi):
                testo, ok = self._ultimi[i]
                breve = testo if len(testo) <= 19 else testo[:18] + "…"
                c.itemconfigure(segno_id, text="✓" if ok else "✗",
                                fill="#2ecc71" if ok else "#e5484d")
                c.itemconfigure(testo_id, text=breve)
            else:
                c.itemconfigure(segno_id, text="")
                c.itemconfigure(testo_id, text="")

    def _aggiorna_statistiche(self):
        """Conta brani e spazio nella cartella di download (in background)."""
        cartella = self.cartella.get().strip()
        threading.Thread(target=self._scansiona_cartella, args=(cartella,),
                         daemon=True).start()

    def _scansiona_cartella(self, cartella):
        estensioni = (".mp3", ".flac", ".m4a", ".ogg", ".opus", ".wav",
                      ".aac", ".wma")
        brani, spazio, ultimo, ultimo_t = 0, 0, "—", 0
        try:
            for radice, _cartelle, file in os.walk(cartella):
                for nome in file:
                    if nome.lower().endswith(estensioni):
                        percorso = os.path.join(radice, nome)
                        try:
                            st = os.stat(percorso)
                        except OSError:
                            continue
                        brani += 1
                        spazio += st.st_size
                        if st.st_mtime > ultimo_t:
                            ultimo_t = st.st_mtime
                            ultimo = os.path.splitext(nome)[0]
        except Exception:
            pass
        if len(ultimo) > 34:
            ultimo = ultimo[:33] + "…"
        try:
            self.root.after(0, self._mostra_statistiche, brani, spazio, ultimo)
        except Exception:
            pass

    def _mostra_statistiche(self, brani, spazio, ultimo):
        try:
            self.lbl_st_brani.config(text=str(brani))
            self.lbl_st_spazio.config(text=formato_dim(spazio) if spazio else "0 MB")
            self.lbl_st_ultimo.config(text=ultimo)
        except tk.TclError:
            pass

    def incolla_link(self):
        """Scorciatoia: incolla dagli appunti nel campo link."""
        testo = self._leggi_appunti().strip()
        if testo:
            self.link.set(testo)
            self._mostra_sezione("scarica")

    # ---------------- Scarico automatico ----------------
    def toggle_auto(self):
        self.auto_attivo = not self.auto_attivo
        if self.auto_attivo:
            self.btn_auto.config_testo(t("auto_on"))
            self._set_stato(t("auto_attivo"))
            self.ultimo_appunti = self._leggi_appunti()
            webbrowser.open("https://music.youtube.com")
            self._controlla_appunti()
        else:
            self.btn_auto.config_testo(t("auto_off"))
            self._set_stato(t("auto_disattivato"))

    def _leggi_appunti(self):
        try:
            return self.root.clipboard_get()
        except Exception:
            return ""

    def _controlla_appunti(self):
        if not self.auto_attivo:
            return
        testo = self._leggi_appunti().strip()
        if testo and testo != self.ultimo_appunti and self._e_link_youtube(testo):
            self.ultimo_appunti = testo
            self._accoda(testo)
        self.root.after(1000, self._controlla_appunti)

    @staticmethod
    def _e_playlist(link):
        return "list=" in link or "/playlist" in link

    @staticmethod
    def _e_link_youtube(testo):
        t_ = testo.lower()
        return ("youtube.com/watch" in t_ or "youtu.be/" in t_ or "youtube.com/playlist" in t_
                or "music.youtube.com" in t_) and testo.startswith("http")

    def _accoda(self, link):
        self.coda.append(link)
        if not self.in_download:
            self._prossimo_in_coda()

    def _prossimo_in_coda(self):
        if not self.coda:
            self.in_download = False
            self._set_stato(t("in_attesa") if self.auto_attivo else t("pronto"))
            self.btn_scarica.abilita(True)
            return
        self.in_download = True
        link = self.coda.pop(0)
        cartella = self.cartella.get().strip()
        os.makedirs(cartella, exist_ok=True)
        self.btn_scarica.abilita(False)
        self._imposta_barra(0)
        threading.Thread(target=self._scarica_auto, args=(link, cartella), daemon=True).start()

    def _scarica_auto(self, link, cartella):
        try:
            self.scarica_una(link, cartella)
            self.root.after(0, self.aggiungi_storico, link, True)
            self.aggiorna(stato=t("scaricato"), percento=0, dettaglio="")
        except Exception as e:  # noqa: BLE001
            self.root.after(0, self.aggiungi_storico, f"{link}  ({e})", False)
            self.aggiorna(stato=t("errore", e=e), percento=0, dettaglio=link)
        self.root.after(0, self._prossimo_in_coda)

    # ---------------- Anteprima playlist ----------------
    def anteprima_playlist(self):
        link = self.link.get().strip()
        if not link:
            messagebox.showwarning(t("attenzione"), t("incolla_playlist"))
            return
        self.btn_anteprima.abilita(False)
        self._set_stato(t("carico_elenco"))
        threading.Thread(target=self._estrai_playlist, args=(link,), daemon=True).start()

    def _estrai_playlist(self, link):
        opzioni = {"quiet": True, "no_warnings": True, "extract_flat": True, "ignoreerrors": True}
        try:
            with yt_dlp.YoutubeDL(opzioni) as ydl:
                info = ydl.extract_info(link, download=False)
        except Exception as e:  # noqa: BLE001
            self.root.after(0, self._errore_anteprima, str(e))
            return

        entries = info.get("entries") if isinstance(info, dict) else None
        if not entries:
            titolo = (info or {}).get("title", t("brano_singolo"))
            url = (info or {}).get("webpage_url") or (info or {}).get("url") or link
            brani = [(titolo, url)]
        else:
            brani = []
            for e in entries:
                if not e:
                    continue
                titolo = e.get("title", t("senza_titolo"))
                url = e.get("url") or e.get("webpage_url") or e.get("id")
                if url and not str(url).startswith("http"):
                    url = f"https://www.youtube.com/watch?v={url}"
                brani.append((titolo, url))
        self.root.after(0, self._mostra_finestra_anteprima, brani)

    def _errore_anteprima(self, msg):
        self.btn_anteprima.abilita(True)
        self._set_stato(t("pronto"))
        messagebox.showerror(t("errore_anteprima"), f"{t('errore_playlist')}\n{msg}")

    def _mostra_finestra_anteprima(self, brani):
        self.btn_anteprima.abilita(True)
        self._set_stato(t("trovati", n=len(brani)))

        win = tk.Toplevel(self.root)
        win.title(t("scegli_titolo"))
        win.geometry("600x520")
        win.configure(bg=SIDEBAR_BG)
        try:
            win.iconbitmap(percorso_risorsa("icona.ico"))
        except Exception:
            pass

        tk.Label(win, text=t("scegli_testo", n=len(brani)),
                 bg=SIDEBAR_BG, fg="#d8d8e4", font=("Segoe UI", 10)).pack(
            anchor="w", padx=14, pady=(12, 6))

        cont = tk.Frame(win, bg="#151f33")
        cont.pack(fill="both", expand=True, padx=14)
        canvas = tk.Canvas(cont, bg="#151f33", highlightthickness=0)
        scroll = ttk.Scrollbar(cont, orient="vertical", command=canvas.yview)
        interno = tk.Frame(canvas, bg="#151f33")
        interno.bind("<Configure>", lambda e: canvas.configure(scrollregion=canvas.bbox("all")))
        canvas.create_window((0, 0), window=interno, anchor="nw")
        canvas.configure(yscrollcommand=scroll.set)
        canvas.pack(side="left", fill="both", expand=True)
        scroll.pack(side="right", fill="y")

        def on_scroll(e):
            canvas.yview_scroll(int(-1 * (e.delta / 120)), "units")
        canvas.bind_all("<MouseWheel>", on_scroll)

        coppie_miniature = []
        variabili = []
        for titolo, url in brani:
            var = tk.BooleanVar(value=True)
            riga_brano = tk.Frame(interno, bg="#151f33")
            riga_brano.pack(anchor="w", fill="x", pady=2)
            lbl_img = tk.Label(riga_brano, text="", width=8, height=2, bg="#151f33")
            lbl_img.pack(side="left", padx=(0, 8))
            tk.Checkbutton(riga_brano, text=titolo, variable=var, bg="#151f33", fg="#d8d8e4",
                           selectcolor="#243350", activebackground="#151f33",
                           activeforeground="#ffffff", anchor="w", font=("Segoe UI", 9),
                           bd=0, highlightthickness=0).pack(side="left", fill="x", expand=True)
            variabili.append((var, titolo, url))
            coppie_miniature.append((lbl_img, url))
        threading.Thread(target=self._carica_miniature, args=(coppie_miniature,),
                         daemon=True).start()

        riga = tk.Frame(win, bg=SIDEBAR_BG)
        riga.pack(fill="x", padx=14, pady=12)

        def seleziona(v):
            for var, _, _ in variabili:
                var.set(v)

        AeroButton(riga, t("seleziona_tutti"), command=lambda: seleziona(True),
                   larghezza=150, altezza=36, sfondo=SIDEBAR_BG, stile="ghost").pack(side="left")
        AeroButton(riga, t("deseleziona_tutti"), command=lambda: seleziona(False),
                   larghezza=170, altezza=36, sfondo=SIDEBAR_BG, stile="ghost").pack(side="left", padx=(8, 0))

        def scarica_selezionati():
            scelti = [url for var, _, url in variabili if var.get() and url]
            if not scelti:
                messagebox.showwarning(t("attenzione"), t("nessun_brano"), parent=win)
                return
            canvas.unbind_all("<MouseWheel>")
            win.destroy()
            cartella = self.cartella.get().strip()
            os.makedirs(cartella, exist_ok=True)
            self.btn_scarica.abilita(False)
            self._imposta_barra(0)
            threading.Thread(target=self.scarica_tutti, args=(scelti, cartella),
                             kwargs={"forza_singolo": True}, daemon=True).start()

        AeroButton(riga, t("scarica_selezionati"), command=scarica_selezionati,
                   larghezza=210, altezza=38, sfondo=SIDEBAR_BG,
                   icona="scarica", stile="primario").pack(side="right")

        win.protocol("WM_DELETE_WINDOW",
                     lambda: (canvas.unbind_all("<MouseWheel>"), win.destroy()))

    # ---------------- Miniature anteprima ----------------
    @staticmethod
    def _id_video(url):
        m = re.search(r"(?:v=|youtu\.be/)([A-Za-z0-9_-]{11})", url or "")
        return m.group(1) if m else None

    def _carica_miniature(self, coppie):
        """Scarica le miniature in background (solo immagini, nessun audio)."""
        for label, url in coppie:
            vid = self._id_video(url)
            if not vid:
                continue
            try:
                with urllib.request.urlopen(
                    f"https://i.ytimg.com/vi/{vid}/mqdefault.jpg", timeout=6
                ) as r:
                    dati = r.read()
                img = Image.open(io.BytesIO(dati)).convert("RGB").resize((64, 36))
                self.root.after(0, self._metti_miniatura, label, img)
            except Exception:
                pass

    def _metti_miniatura(self, label, img):
        try:
            foto = ImageTk.PhotoImage(img)
            self._refs_miniature.append(foto)
            label.config(image=foto, width=64, height=36)
        except tk.TclError:
            pass

    # ---------------- Download ----------------
    def scegli_cartella(self):
        scelta = filedialog.askdirectory(initialdir=self.cartella.get())
        if scelta:
            self.cartella.set(scelta)
            self._aggiorna_statistiche()

    def avvia(self):
        link = self.link.get().strip()
        if not link:
            messagebox.showwarning(t("attenzione"), t("inserisci_link"))
            return
        cartella = self.cartella.get().strip()
        os.makedirs(cartella, exist_ok=True)
        self.btn_scarica.abilita(False)
        self._imposta_barra(0)
        threading.Thread(target=self.scarica_tutti, args=([link], cartella), daemon=True).start()

    # --- aggiornamenti UI ---
    def _set_stato(self, testo):
        self.lbl_stato.config(text=testo)

    def _imposta_barra(self, valore):
        self.root.after(0, self.barra.config, {"value": valore})
        self.root.after(0, self.lbl_pct.config, {"text": f"{valore:.0f}%"})

    def aggiorna(self, stato=None, percento=None, dettaglio=None, velocita=None):
        if velocita is not None:
            self.root.after(0, self.lbl_vel.config, {"text": velocita})
        if stato is not None:
            self.root.after(0, self.lbl_stato.config, {"text": stato})
        if percento is not None:
            self.root.after(0, self.barra.config, {"value": percento})
            self.root.after(0, self.lbl_pct.config, {"text": f"{percento:.0f}%"})
        if dettaglio is not None:
            self.root.after(0, self.lbl_dett.config, {"text": dettaglio})

    def scarica_tutti(self, links, cartella, forza_singolo=False):
        ok, errori = 0, []
        for i, link in enumerate(links, 1):
            self.aggiorna(stato=t("elaboro", i=i, n=len(links)), dettaglio=link)
            try:
                self.scarica_una(link, cartella, forza_singolo=forza_singolo)
                ok += 1
                self.root.after(0, self.aggiungi_storico, link, True)
            except Exception as e:  # noqa: BLE001
                errori.append(f"{link}\n  → {e}")
                self.root.after(0, self.aggiungi_storico, f"{link}  ({e})", False)
        self.root.after(0, self.fine, ok, errori, cartella)

    def scarica_una(self, link: str, cartella: str, forza_singolo=False):
        def hook(d):
            if d["status"] == "downloading":
                totale = d.get("total_bytes") or d.get("total_bytes_estimate")
                scaricati = d.get("downloaded_bytes", 0)
                pct = (scaricati / totale * 100) if totale else 0
                vel = d.get("speed")
                eta = d.get("eta")
                nome = os.path.basename(d.get("filename", ""))
                dettaglio = f"{nome}"
                extra = []
                if vel:
                    self.aggiorna(velocita=f"⬇ {formato_dim(vel)}/s")
                    extra.append(f"{formato_dim(vel)}/s")
                if eta:
                    extra.append(t("secondi_rimasti", eta=eta))
                if totale:
                    extra.append(f"{formato_dim(scaricati)} / {formato_dim(totale)}")
                if extra:
                    dettaglio += "  —  " + "  ·  ".join(extra)
                self.aggiorna(stato=t("scaricando"), percento=pct, dettaglio=dettaglio)
            elif d["status"] == "finished":
                self.aggiorna(stato=t("conversione"), percento=100, dettaglio="")

        opzioni = {
            "format": "bestaudio/best",
            "outtmpl": os.path.join(cartella, self.modello_nome.get() + ".%(ext)s"),
            "noplaylist": not ((not forza_singolo) and (self.playlist.get() or self._e_playlist(link))),
            "ignoreerrors": "only_download",
            "restrictfilenames": False,
            "writethumbnail": True,
            "progress_hooks": [hook],
            "quiet": True,
            "no_warnings": True,
            "postprocessors": [
                {"key": "FFmpegExtractAudio", "preferredcodec": self.formato.get(),
                 "preferredquality": self.qualita.get()},
                {"key": "FFmpegMetadata", "add_metadata": True},
                {"key": "EmbedThumbnail"},
            ],
        }
        ff = percorso_ffmpeg()
        if ff:
            opzioni["ffmpeg_location"] = ff

        # Riprova automaticamente i brani che falliscono (rete o errori temporanei)
        ultimo = None
        for tentativo in range(3):  # tentativo iniziale + 2 riprove
            try:
                with yt_dlp.YoutubeDL(opzioni) as ydl:
                    ydl.download([link])
                return
            except Exception as e:  # noqa: BLE001
                ultimo = e
        raise ultimo

    def fine(self, ok, errori, cartella):
        self.barra.config(value=0)
        self.lbl_pct.config(text="0%")
        self.lbl_dett.config(text="")
        self.btn_scarica.abilita(True)
        self._set_stato(t("completati", ok=ok, n=len(errori)))
        self._notifica(t("fatto"), t("completati", ok=ok, n=len(errori)))
        if errori:
            messagebox.showerror(t("falliti"), "\n\n".join(errori))
        else:
            messagebox.showinfo(t("fatto"), f"{t('completati_in')}\n{cartella}")

    def apri_cartella(self):
        cartella = self.cartella.get().strip()
        os.makedirs(cartella, exist_ok=True)
        os.startfile(cartella)

    def _notifica(self, titolo, testo):
        """Notifica di Windows (balloon nella barra delle applicazioni) se disponibile."""
        try:
            self.root.bell()
            from tkinter import Toplevel  # noqa: F401  (solo per assicurare Tk pronto)
        except Exception:
            pass
        try:
            import subprocess
            ps = (
                "Add-Type -AssemblyName System.Windows.Forms;"
                "$n=New-Object System.Windows.Forms.NotifyIcon;"
                "$n.Icon=[System.Drawing.SystemIcons]::Information;$n.Visible=$true;"
                f"$n.ShowBalloonTip(4000,'{titolo}','{testo}',"
                "[System.Windows.Forms.ToolTipIcon]::Info);Start-Sleep -Seconds 5;$n.Dispose()"
            )
            subprocess.Popen(["powershell", "-NoProfile", "-WindowStyle", "Hidden", "-Command", ps],
                             creationflags=0x08000000)  # CREATE_NO_WINDOW
        except Exception:
            pass

    def _aggiorna_orologio(self):
        ora = datetime.now().strftime("%H:%M:%S  %d/%m/%Y")
        try:
            self.bg_canvas.itemconfig(self.lbl_ora, text=ora)
        except tk.TclError:
            return  # interfaccia vecchia distrutta dal cambio lingua
        self.root.after(1000, self._aggiorna_orologio)

    def cambia_tema(self):
        global TEMA_SCURO
        TEMA_SCURO = not TEMA_SCURO
        self._applica_tema()

    def _applica_tema(self):
        """Ricolora tutta la pagina con la palette chiara o scura."""
        self.btn_tema.config_testo(t("tema_chiaro") if TEMA_SCURO else t("tema_scuro"))
        mappa = MAPPA_SCURA if TEMA_SCURO else MAPPA_CHIARA
        self._ricolora(self.pag_scarica, mappa)
        self._ricolora(self.pag_cronologia, mappa)
        sfondo_pagina = mappa.get(PAGINA, PAGINA)
        sfondo_carta = mappa.get(CARTA, CARTA)
        self.btn_sfoglia.aggiorna_sfondo(sfondo_carta)
        self.btn_anteprima.aggiorna_sfondo(sfondo_carta)
        self.btn_scarica.aggiorna_sfondo(sfondo_pagina)
        self.btn_cartella.aggiorna_sfondo(sfondo_pagina)
        self._stile_ttk()

    def _ricolora(self, w, mappa):
        opzioni = ("bg", "fg", "selectcolor", "activebackground", "activeforeground",
                   "insertbackground", "highlightbackground", "highlightcolor",
                   "selectbackground", "selectforeground")
        for opt in opzioni:
            try:
                valore = str(w.cget(opt)).lower()
            except tk.TclError:
                continue
            if valore in mappa:
                try:
                    w.configure(**{opt: mappa[valore]})
                except tk.TclError:
                    pass
        for figlio in w.winfo_children():
            self._ricolora(figlio, mappa)


    # ---------------- Cronologia ----------------

    # ---------------- Scarico automatico ----------------








    # ---------------- Anteprima playlist ----------------




    # ---------------- Miniature anteprima ----------------



    # ---------------- Download ----------------


    # --- aggiornamenti UI ---










def lingua_di_windows():
    """Legge la lingua dell'interfaccia di Windows: 'it', 'ro' o, per le altre, 'en'."""
    try:
        import ctypes
        langid = ctypes.windll.kernel32.GetUserDefaultUILanguage()
        primaria = langid & 0x3FF  # identificativo della lingua principale
        if primaria == 0x10:       # italiano
            return "it"
        if primaria == 0x18:       # rumeno
            return "ro"
    except Exception:
        pass
    return "en"


def _consapevole_dpi():
    """Dichiara a Windows che l'app gestisce i DPI da sola.

    Senza, con lo schermo impostato al 125% (o più) Windows disegna la
    finestra a bassa risoluzione e la ingrandisce come un'immagine:
    risultato, tutta l'interfaccia sfuocata.
    """
    try:
        import ctypes
        try:
            # Per-monitor DPI aware (Windows 8.1+)
            ctypes.windll.shcore.SetProcessDpiAwareness(2)
        except Exception:
            ctypes.windll.user32.SetProcessDPIAware()
    except Exception:
        pass


def run(lingua=None):
    """Avvia l'app. Senza argomento usa la lingua di Windows."""
    global LINGUA
    LINGUA = lingua or lingua_di_windows()
    _consapevole_dpi()
    root = tk.Tk()
    App(root)
    root.mainloop()


if __name__ == "__main__":
    run()
