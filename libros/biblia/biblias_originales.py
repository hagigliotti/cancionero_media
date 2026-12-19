#!/usr/bin/env python3
"""Versiones en lenguas originales y clásicas (latín, hebreo, griego) + KJV con apócrifos + JPS 1917.

Fuente: scrollmapper/bible_databases (formats/json). Añade a versiones.json sin tocar lo que ya hay.
Uso: python3 biblias_originales.py <carpeta de scrollmapper/bible_databases> <carpeta biblia (destino)>
"""
import json, os, re, sys, html

BDB_NOMBRES = ["Genesis", "Exodus", "Leviticus", "Numbers", "Deuteronomy", "Joshua", "Judges", "Ruth", "I Samuel", "II Samuel",
               "I Kings", "II Kings", "I Chronicles", "II Chronicles", "Ezra", "Nehemiah", "Esther", "Job", "Psalms", "Proverbs",
               "Ecclesiastes", "Song of Solomon", "Isaiah", "Jeremiah", "Lamentations", "Ezekiel", "Daniel", "Hosea", "Joel", "Amos",
               "Obadiah", "Jonah", "Micah", "Nahum", "Habakkuk", "Zephaniah", "Haggai", "Zechariah", "Malachi", "Matthew", "Mark",
               "Luke", "John", "Acts", "Romans", "I Corinthians", "II Corinthians", "Galatians", "Ephesians", "Philippians",
               "Colossians", "I Thessalonians", "II Thessalonians", "I Timothy", "II Timothy", "Titus", "Philemon", "Hebrews",
               "James", "I Peter", "II Peter", "I John", "II John", "III John", "Jude", "Revelation of John"]
BDB_ALIAS = {"Revelation": 66, "Song of Songs": 22, "Canticles": 22, "Psalm": 19,
             "Tobit": 67, "Judith": 68, "Wisdom": 69, "Sirach": 70, "Baruch": 71, "I Maccabees": 72, "II Maccabees": 73}
TOTAL = 73
NOMBRES_EN = ["Genesis", "Exodus", "Leviticus", "Numbers", "Deuteronomy", "Joshua", "Judges", "Ruth", "1 Samuel", "2 Samuel", "1 Kings", "2 Kings", "1 Chronicles", "2 Chronicles", "Ezra", "Nehemiah", "Esther", "Job", "Psalms", "Proverbs", "Ecclesiastes", "Song of Solomon", "Isaiah", "Jeremiah", "Lamentations", "Ezekiel", "Daniel", "Hosea", "Joel", "Amos", "Obadiah", "Jonah", "Micah", "Nahum", "Habakkuk", "Zephaniah", "Haggai", "Zechariah", "Malachi", "Matthew", "Mark", "Luke", "John", "Acts", "Romans", "1 Corinthians", "2 Corinthians", "Galatians", "Ephesians", "Philippians", "Colossians", "1 Thessalonians", "2 Thessalonians", "1 Timothy", "2 Timothy", "Titus", "Philemon", "Hebrews", "James", "1 Peter", "2 Peter", "1 John", "2 John", "3 John", "Jude", "Revelation",
             "Tobit", "Judith", "Wisdom", "Sirach", "Baruch", "1 Maccabees", "2 Maccabees"]

# id, idioma, sigla, nombre, año, licencia, crédito, archivo
VERSIONES = [
    ("kjva", "en", "KJVA", "King James con Apócrifos (1769)", 1769, "Public domain", "", "KJVA"),
    ("jps", "en", "JPS", "Tanakh JPS (1917)", 1917, "Public domain", "Jewish Publication Society", "JPS"),
    ("vulgclem", "la", "VULG", "Vulgata Clementina", 1592, "Dominio público", "", "VulgClementine"),
    ("vulgata", "la", "VUL", "Vulgata Latina", 405, "Dominio público", "", "Vulgate"),
    ("wlc", "he", "WLC", "Westminster Leningrad Codex", 1008, "Dominio público", "Texto del Códice de Leningrado", "WLC"),
    ("tr", "el", "TR", "Textus Receptus (Nuevo Testamento)", 1894, "Dominio público", "", "TR"),
    ("byz", "el", "BYZ", "Texto Bizantino (Nuevo Testamento)", 2013, "Dominio público", "Robinson-Pierpont", "Byz"),
]

def limpiar(t):
    t = re.sub(r"<[^>]+>", "", t)
    t = html.unescape(t)
    t = re.sub(r"\{[^}]*\}", "", t)
    return re.sub(r"\s+", " ", t).strip()

def leer(path):
    d = json.load(open(path, encoding="utf-8"))
    out = {}
    for b in d["books"]:
        n = BDB_NOMBRES.index(b["name"]) + 1 if b["name"] in BDB_NOMBRES else BDB_ALIAS.get(b["name"])
        if not n:
            continue
        for ch in b["chapters"]:
            for v in ch["verses"]:
                t = limpiar(v["text"])
                if t:
                    out.setdefault(n, {}).setdefault(int(ch["chapter"]), {})[int(v["verse"])] = t
    return out

def a_caps(b):
    caps = []
    for c in range(1, (max(b) if b else 0) + 1):
        vs = b.get(c, {})
        caps.append([vs.get(v, "") for v in range(1, (max(vs) if vs else 0) + 1)])
    return caps

def main(src, destino):
    ruta_v = os.path.join(destino, "versiones.json")
    todo = json.load(open(ruta_v, encoding="utf-8"))
    ids = {v["id"] for v in todo["versiones"]}
    for vid, lang, sigla, nombre, anio, lic, cred, arch in VERSIONES:
        datos = leer(os.path.join(src, "formats", "json", arch + ".json"))
        ruta = f"v/{vid}"
        os.makedirs(os.path.join(destino, ruta), exist_ok=True)
        caps = []
        for n in range(1, TOTAL + 1):
            cc = a_caps(datos.get(n, {}))
            caps.append(len(cc))
            if cc:
                with open(os.path.join(destino, ruta, f"{n}.json"), "w", encoding="utf-8") as fo:
                    json.dump({"n": n, "nombre": NOMBRES_EN[n - 1], "caps": cc}, fo, ensure_ascii=False, separators=(",", ":"))
        versos = sum(1 for b in datos.values() for c in b.values() for v in c.values())
        print(f"{vid:9} {lang} libros: {sum(1 for c in caps if c):2}  versículos: {versos}")
        reg = {"id": vid, "idioma": lang, "sigla": sigla, "nombre": nombre, "anio": anio, "licencia": lic,
               "credito": cred, "ruta": ruta, "capitulos": caps}
        if vid in ids:
            todo["versiones"] = [reg if v["id"] == vid else v for v in todo["versiones"]]
        else:
            todo["versiones"].append(reg)
    json.dump(todo, open(ruta_v, "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))

if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
