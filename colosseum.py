"""Colosseum: bir gorev icin aday cozumleri tek elemeli munazara turnuvasinda yaristirir; tarayicidan canli izlenir.

Calistir: python colosseum.py [--gorev "..."] [--gladyator N] [--port P] [--sahte] [--surdur]
Yalniz standart kutuphane. Sunucu yalniz 127.0.0.1'e baglanir.
"""
import argparse
import base64
import copy
import glob
import hashlib
import hmac
import json
import math
import os
import random
import re
import secrets
import shutil
import sys
import threading
import time
import urllib.error
import urllib.parse
import urllib.request
import webbrowser
from datetime import datetime
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

import turnuva

__version__ = "0.1.0"   # tek kaynak: User-Agent, --version ve CHANGELOG.md bununla tutarli
KLASOR = os.path.dirname(os.path.abspath(__file__))
SAHTE = "sahte"   # her zaman hazir, duzenlenemez arka uc (yalniz dosya/testler; arayuzde yok)
OLLAMA_KOK = "http://127.0.0.1:11434"

RENKLER = ("zemin", "tribun", "duvar", "sancak", "altin")
SILAHLAR = ("kilic", "mizrak", "yaba", "balta", "asa", "topuz")
GOVDELER = ("ince", "iri", "kisa")

# Sahne duzenleyicisinin oge turleri (index.html'deki OGE tablosuyla ayni). TEKIL: sahnede en cok bir tane.
OGE_TURLERI = ("imparator_locasi", "hakem_locasi", "tribun", "sancak", "kapi", "baslangic_a", "baslangic_b",
               "bekleme_sol", "bekleme_sag", "kemer", "sutun", "heykel", "mesale", "buz_sarkiti", "kar_kumesi",
               "buz_kristali", "neon_tabela", "neon_lamba", "agac", "cali", "kaya")
TEKIL_OGELER = {"imparator_locasi", "hakem_locasi", "kapi", "baslangic_a", "baslangic_b", "bekleme_sol", "bekleme_sag"}
SAHNE_GEN, SAHNE_YUK, OGE_SINIRI = 320, 180, 80


def duzen_dogrula(d):
    """Sahne duzeni guvenilmez veridir (ice aktarilan tema): yalniz bilinen oge turleri, tamsayi konum tuval
    icinde, en cok OGE_SINIRI oge, renk #rrggbb, tekil ogeler bir kez. None: hazir sahne kullanilir."""
    if d is None:
        return None
    ogeler = _nesne(d, "tema.duzen").get("ogeler")
    if not isinstance(ogeler, list) or len(ogeler) > OGE_SINIRI:
        raise ValueError(f"tema.duzen.ogeler: en cok {OGE_SINIRI} ogelik liste olmali")
    cikti, gorulen = [], set()
    for i, o in enumerate(ogeler):
        o, ad = _nesne(o, f"tema.duzen.ogeler[{i}]"), f"tema.duzen.ogeler[{i}]"
        tur = _secim(o.get("tur"), f"{ad}.tur", OGE_TURLERI)
        if tur in TEKIL_OGELER:
            if tur in gorulen:
                raise ValueError(f"{ad}: {tur} sahnede bir kez olabilir")
            gorulen.add(tur)
        oge = {"tur": tur, "x": _sayi(o.get("x"), f"{ad}.x", 0, SAHNE_GEN - 1),
               "y": _sayi(o.get("y"), f"{ad}.y", 0, SAHNE_YUK - 1)}
        if o.get("renk") is not None:
            oge["renk"] = _renk(o["renk"], f"{ad}.renk")
        cikti.append(oge)
    return {"ogeler": cikti}


VARSAYILAN_TEMA = {
    "ad": "koloseum", "arena_adi": "KOLEZYUM", "sahne": "koloseum", "seyirci": "cok",
    "renk": {"zemin": "#e3c48f", "tribun": "#2a2120", "duvar": "#4a3a33", "sancak": "#c8342b", "altin": "#f2c14e"},
    "roller": {"gladyator": "Gladyatör", "gladyatorler": "Gladyatörler", "konsul": "Konsül", "konsuller": "Konsüller",
               "imparator": "İmparator"},
    "imparator": {"ad": "Marcus", "unvan": "İmparator", "pelerin": "#6b2d8f", "tac_rengi": "#f2c14e", "tac": "defne",
                  "loca": "#c8342b"},
    "konsuller": [],      # oturma sirasina gore: {"cuppe": "#rrggbb", "aksesuar": "defne|baslik|yok"}
    "gladyatorler": [],   # giris sirasina gore: null ya da {"zirh","tuy","ten","kalkan": renk, "silah", "govde"}
}

VARSAYILAN = {
    "gorev": "",
    "olcut": "",
    "gladyator": 8,
    "soz_sayisi": 4,
    "dil": "tr",
    "hiz": 1,
    "port": 8642,
    "zaman_asimi": 300,
    # baglanti = kurulumdaki sekme (yerel Ollama ya da bir API adresi + anahtar kaynagi)
    "baglantilar": [{"ad": "ollama", "tur": "ollama", "base_url": OLLAMA_KOK, "api_key_env": ""}],
    # model havuzu: kullanicinin sectigi (baglanti, model) ciftleri; roller bunlarin "ad"ini secer
    "arka_uclar": [],
    "gladyator_uclari": [],
    "konsuller": [{"ad": "Cato", "uc": ""}, {"ad": "Cicero", "uc": ""}, {"ad": "Brutus", "uc": ""}],
    "kurul": "bagimsiz",   # bagimsiz: gorusler birbirini gormeden; sirali: her konsul oncekileri gorur
    "ad_kaynagi": "model",   # model: adi model verir; uret: yerel ureteç; elle: gladyator_adlari
    "gladyator_adlari": [],
    "tema": VARSAYILAN_TEMA,
}

_RENK = re.compile(r"^#[0-9a-fA-F]{6}$")
_ENV = re.compile(r"^[A-Z_][A-Z0-9_]{0,63}$")
_YEREL = {"127.0.0.1", "localhost", "::1"}
# OpenAI uyumlu reasoning_effort; "" gonderilmez (model varsayilani). Ollama'da "none" dusunmeyi kapatir.
DUSUNME = ("", "none", "low", "medium", "high")


def _metin(v, ad, en_cok, bos_olur=False):
    if not isinstance(v, str) or len(v) > en_cok or (not bos_olur and not v.strip()):
        raise ValueError(f"{ad}: {'bos olamaz, ' if not bos_olur else ''}en cok {en_cok} karakter metin olmali")
    return v.strip()


def _sayi(v, ad, alt, ust, tur=int):
    if isinstance(v, bool) or not isinstance(v, (int, float)) or not alt <= v <= ust or (tur is int and v != int(v)):
        raise ValueError(f"{ad}: {alt}-{ust} arasi sayi olmali")
    return tur(v)


def _renk(v, ad):
    if not isinstance(v, str) or not _RENK.match(v):
        raise ValueError(f"{ad}: #rrggbb renk olmali")
    return v.lower()


def _secim(v, ad, secenekler):
    if v not in secenekler:
        raise ValueError(f"{ad}: {', '.join(map(str, secenekler))} olmali")
    return v


def _nesne(v, ad):
    if not isinstance(v, dict):
        raise ValueError(f"{ad}: nesne olmali")
    return v


def tema_dogrula(t):
    """Tema guvenilmez veridir (ice aktarilan dosya): yalniz bilinen alanlar, renkler #rrggbb, metinler sinirli.
    Eksik alan varsayilandan gelir; bilinmeyen alan atilir. Hata: ValueError."""
    t = _nesne(t, "tema")
    V = VARSAYILAN_TEMA
    renk = {**V["renk"], **_nesne(t.get("renk", {}), "tema.renk")}
    rol = {**V["roller"], **_nesne(t.get("roller", {}), "tema.roller")}
    imp = {**V["imparator"], **_nesne(t.get("imparator", {}), "tema.imparator")}
    ks, gs = t.get("konsuller", []), t.get("gladyatorler", [])
    if not isinstance(ks, list) or len(ks) > 5:
        raise ValueError("tema.konsuller: en cok 5 ogelik liste olmali")
    if not isinstance(gs, list) or len(gs) > 128:
        raise ValueError("tema.gladyatorler: en cok 128 ogelik liste olmali")

    def gladyator(g, i):
        if g is None:
            return None
        g, ad = _nesne(g, f"gladyator {i + 1}"), f"tema.gladyatorler[{i}]"
        cikti = {k: _renk(g[k], f"{ad}.{k}") for k in ("zirh", "tuy", "ten", "kalkan") if k in g}
        if "silah" in g:
            cikti["silah"] = _secim(g["silah"], f"{ad}.silah", SILAHLAR)
        if "govde" in g:
            cikti["govde"] = _secim(g["govde"], f"{ad}.govde", GOVDELER)
        return cikti or None

    def konsul(k, i):
        k = _nesne(k, f"konsul {i + 1}")
        return {"cuppe": _renk(k.get("cuppe", "#eeeae0"), f"konsul {i + 1}.cuppe"),
                "aksesuar": _secim(k.get("aksesuar", "yok"), f"konsul {i + 1}.aksesuar", ("defne", "baslik", "yok"))}

    return {
        "ad": _metin(t.get("ad", V["ad"]), "tema.ad", 30, bos_olur=True),
        "arena_adi": _metin(t.get("arena_adi", V["arena_adi"]), "tema.arena_adi", 40),
        "sahne": _metin(t.get("sahne", V["sahne"]), "tema.sahne", 20, bos_olur=True),
        "seyirci": _secim(t.get("seyirci", V["seyirci"]), "tema.seyirci", ("yok", "az", "cok")),
        "renk": {k: _renk(renk[k], f"tema.renk.{k}") for k in RENKLER},
        "roller": {k: _metin(rol[k], f"tema.roller.{k}", 20) for k in V["roller"]},
        "imparator": {"ad": _metin(imp["ad"], "imparator.ad", 30, bos_olur=True),
                      "unvan": _metin(imp["unvan"], "imparator.unvan", 30, bos_olur=True),
                      **{k: _renk(imp[k], f"imparator.{k}") for k in ("pelerin", "tac_rengi", "loca")},
                      "tac": _secim(imp["tac"], "imparator.tac", ("tac", "defne", "migfer", "yok"))},
        "konsuller": [konsul(k, i) for i, k in enumerate(ks)],
        "gladyatorler": [gladyator(g, i) for i, g in enumerate(gs)],
        "duzen": duzen_dogrula(t.get("duzen")),
    }


_HECE = ("ka", "ro", "ma", "ti", "su", "ne", "va", "lo", "ri", "da", "ze", "mu", "tor", "lan", "kus", "bar", "dem", "sel")


def ad_uret(n, tohum):
    """Yerel ad ureteci (model cagrisi yok): tohuma bagli, tekrarsiz."""
    rng, adlar = random.Random(tohum), []
    while len(adlar) < n:
        ad = "".join(rng.choice(_HECE) for _ in range(rng.randint(2, 3))).capitalize()
        if ad not in adlar:
            adlar.append(ad)
    return adlar


def _url(v, ad, anahtarli):
    """http/https adres; anahtar tasiyorsa uzak adrese yalniz https (http yalniz 127.0.0.1/localhost/::1)."""
    url = _metin(v, f"{ad}.base_url", 300)
    p = urllib.parse.urlparse(url)
    if p.scheme not in ("http", "https") or not p.netloc:
        raise ValueError(f"{ad}.base_url: yalniz http:// ya da https:// adres")
    if anahtarli and p.scheme == "http" and (p.hostname or "").lower() not in _YEREL:
        raise ValueError(f"{ad}.base_url: anahtar tasiyan arka uc uzak adrese yalniz https:// ile baglanir")
    return url


def _env(v, ad):
    env = _metin(v, f"{ad}.api_key_env", 64, bos_olur=True)
    if env and not _ENV.match(env):
        raise ValueError(f"{ad}.api_key_env: ortam degiskeni ADI olmali, BUYUK_HARF_RAKAM_ALT_CIZGI "
                         f"(anahtarin kendisi degil)")
    return env


def cagri_url(b):
    """Baglantidan sohbet ucunun base_url'si: Ollama kokune /v1 eklenir, API adresi aynen."""
    return b["base_url"].rstrip("/") + "/v1" if b["tur"] == "ollama" else b["base_url"]


def baglanti_dogrula(b, anahtarli=False):
    """Tek baglanti (sekme). anahtarli: bellekte anahtar konacaksa https kurali env olmasa da uygulanir."""
    b = _nesne(b, "baglanti")
    ad = _metin(b.get("ad"), "baglanti adi", 30)
    tur = _secim(b.get("tur", "api"), f"{ad}.tur", ("ollama", "api"))
    env = _env(b.get("api_key_env", ""), ad)
    return {"ad": ad, "tur": tur, "base_url": _url(b.get("base_url"), ad, anahtarli or bool(env)), "api_key_env": env}


def _goc_baglantisi(u, baglantilar):
    """Eski arka uc (baglantisiz): ayni adres + anahtar adina sahip baglantiya baglanir, yoksa yenisi kurulur."""
    p = urllib.parse.urlsplit(str(u.get("base_url", "")))
    ollama = p.port == 11434
    kok = re.sub(r"/v1/?$", "", str(u.get("base_url", ""))) if ollama else u.get("base_url")
    env = u.get("api_key_env", "")
    for b in baglantilar:
        if (b["tur"], b["base_url"], b["api_key_env"]) == ("ollama" if ollama else "api", kok, env):
            return b
    alinan, taban = {b["ad"] for b in baglantilar}, ("ollama" if ollama else (p.hostname or "api"))[:26]
    ad, s = taban, 2
    while ad in alinan:
        ad, s = f"{taban}{s}", s + 1
    b = baglanti_dogrula({"ad": ad, "tur": "ollama" if ollama else "api", "base_url": kok, "api_key_env": env})
    baglantilar.append(b)
    return b


def ayar_dogrula(a):
    """Ekrandan/dosyadan gelen ayari dogrular; yalniz bilinen alanlari tasir (bilinmeyen alan, ornek api anahtari,
    sessizce atilir). Eski (baglantisiz) arka uclar sessizce bir baglantiya tasinir. Hata: ValueError."""
    v = {**VARSAYILAN, **_nesne(a, "ayar")}
    baglantilar, uclar = havuz_dogrula(v)
    adlar = {SAHTE} | {u["ad"] for u in uclar}
    gu = v["gladyator_uclari"]
    if not isinstance(gu, list) or not 1 <= len(gu) <= 20 or any(x not in adlar for x in gu):
        raise ValueError("gladyatorler icin model secilmeli: once model havuzundan model sec (en cok 20)"
                         if not uclar else "gladyator_uclari: havuzdaki modellerden 1-20 ogelik liste olmali")
    return _ayar_geri_kalan(v, baglantilar, uclar, gu, adlar)


def havuz_dogrula(v):
    """baglantilar + arka_uclar (model havuzu). Doner: (baglantilar, uclar). Eski dosya gocu burada."""
    bs = v.get("baglantilar", VARSAYILAN["baglantilar"])
    if not isinstance(bs, list) or len(bs) > 20:
        raise ValueError("baglantilar: en cok 20 ogelik liste olmali")
    baglantilar = [baglanti_dogrula(b) for b in bs]
    if len({b["ad"] for b in baglantilar}) != len(baglantilar):
        raise ValueError("baglanti adlari farkli olmali")
    uclar, adlar = [], {SAHTE}
    if not isinstance(v.get("arka_uclar", []), list) or len(v.get("arka_uclar", [])) > 60:
        raise ValueError("arka_uclar (model havuzu): en cok 60 ogelik liste olmali")
    for u in v.get("arka_uclar", []):
        u = _nesne(u, "arka uc")
        ad = _metin(u.get("ad"), "arka uc adi", 140)
        if ad in adlar:
            raise ValueError(f"arka uc adi tekrar ya da ayrilmis: {ad}")
        adlar.add(ad)
        b = next((x for x in baglantilar if x["ad"] == u.get("baglanti")), None)
        if b is None:   # eski dosya: kendi adresi dogrulanir, uygun baglanti bulunur/kurulur
            _url(u.get("base_url"), ad, bool(_env(u.get("api_key_env", ""), ad)))
            b = _goc_baglantisi(u, baglantilar)
            if len(baglantilar) > 20:
                raise ValueError("baglantilar: en cok 20")
        # adres ve anahtar kaynagi HEP baglantidan: dosya bir modele baska adres yazarak bellekteki anahtari tasiyamaz
        uclar.append({"ad": ad, "baglanti": b["ad"], "base_url": cagri_url(b),
                      "model": _metin(u.get("model"), f"{ad}.model", 100), "api_key_env": b["api_key_env"],
                      "sicaklik": _sayi(u.get("sicaklik", 0.7), f"{ad}.sicaklik", 0, 2, float),
                      "max_tokens": _sayi(u.get("max_tokens", 4096), f"{ad}.max_tokens", 16, 200_000),
                      "dusunme": _secim(u.get("dusunme", ""), f"{ad}.dusunme", DUSUNME)})
    return baglantilar, uclar


def _ayar_geri_kalan(v, baglantilar, uclar, gu, adlar):
    ks = v["konsuller"]
    if not isinstance(ks, list) or len(ks) not in (1, 3, 5):
        raise ValueError("konsuller: 1, 3 ya da 5 olmali")
    konsuller = []
    for k in ks:
        if not isinstance(k, dict) or k.get("uc") not in adlar:
            raise ValueError("her konsul icin havuzdan bir model secilmeli")
        konsuller.append({"ad": _metin(k.get("ad"), "konsul adi", 30), "uc": k["uc"]})
    if len({k["ad"].casefold() for k in konsuller}) != len(konsuller):
        raise ValueError("konsul adlari farkli olmali")
    elle = v["gladyator_adlari"]
    if not isinstance(elle, list) or len(elle) > 128:
        raise ValueError("gladyator_adlari: en cok 128 ogelik liste olmali")
    elle = [_metin(x, "gladyator adi", 40) for x in elle]
    if len({x.casefold() for x in elle}) != len(elle):
        raise ValueError("gladyator adlari farkli olmali")
    return _sahne_adi({
        "gorev": _metin(v["gorev"], "gorev", 20000), "olcut": _metin(v["olcut"], "olcut", 5000, bos_olur=True),
        "gladyator": _sayi(v["gladyator"], "gladyator", 2, 128), "soz_sayisi": _sayi(v["soz_sayisi"], "soz_sayisi", 2, 12),
        "dil": _secim(v["dil"], "dil", ("tr", "en")), "hiz": _secim(v["hiz"], "hiz", (0, 1, 3)),
        "port": _sayi(v["port"], "port", 1024, 65535), "zaman_asimi": _sayi(v["zaman_asimi"], "zaman_asimi", 10, 3600),
        "baglantilar": baglantilar, "arka_uclar": uclar, "gladyator_uclari": list(gu), "konsuller": konsuller,
        "kurul": _secim(v["kurul"], "kurul", ("bagimsiz", "sirali")),
        "ad_kaynagi": _secim(v["ad_kaynagi"], "ad_kaynagi", ("model", "uret", "elle")), "gladyator_adlari": elle,
        "tema": tema_dogrula(v["tema"]),
    })


# Urun/sahne adi dile gore (tr Kolezyum, en Colosseum); dosya adlari (colosseum.py/.json) degismez.
SAHNE_ADLARI = {"tr": "KOLEZYUM", "en": "COLOSSEUM"}
_ESKI_VARSAYILAN_AD = "ARENA"   # eski surumlerin varsayilani (kullanici yazmadi); varsayilan sayilir


def _sahne_adi(ayar):
    """Sahne adi varsayilanlardan biriyse arayuz diline cevrilir; kullanicinin yazdigi ada dokunulmaz."""
    if ayar["tema"].get("arena_adi") in (*SAHNE_ADLARI.values(), _ESKI_VARSAYILAN_AD):
        ayar["tema"]["arena_adi"] = SAHNE_ADLARI.get(ayar.get("dil"), SAHNE_ADLARI["tr"])
    return ayar


def ayar_oku(yol):
    """Varsayilan + dosya (varsa). Dogrulanmaz: gorev bos olabilir, kurulum ekrani tamamlar."""
    ayar = json.loads(json.dumps(VARSAYILAN))
    if os.path.exists(yol):
        with open(yol, encoding="utf-8") as f:
            dosya = json.load(f)
        ayar.update(dosya)
    try:   # eski (baglantisiz) havuz kurulum ekranina gocmus olarak gelsin; gecersizse kurulum ekrani reddeder
        ayar["baglantilar"], ayar["arka_uclar"] = havuz_dogrula(ayar)
    except ValueError as h:
        print(f"uyari: ayar dosyasi arka uclari gecersiz ({h})", file=sys.stderr)
    try:
        ayar["tema"] = tema_dogrula(ayar.get("tema") or {})
    except ValueError as h:
        print(f"uyari: ayar dosyasi temasi gecersiz, varsayilan kullaniliyor ({h})", file=sys.stderr)
        ayar["tema"] = json.loads(json.dumps(VARSAYILAN_TEMA))
    return _sahne_adi(ayar)


class KayitHatasi(RuntimeError):
    """Diske yazilamadi (izin, disk dolu); bellekteki durum degismedi. Sunucu 500 doner."""


def yerine_koy(gecici, hedef, deneme=5):
    """os.replace; Windows'ta hedef o an baska surecce (antivirus, yedekleme) acikken gelen PermissionError icin
    kisa araliklarla yeniden dener."""
    for i in range(deneme):
        try:
            return os.replace(gecici, hedef)
        except PermissionError:
            if i == deneme - 1:
                raise
            time.sleep(0.05 * (i + 1))


def ayar_kaydet(yol, ayar):
    gecici = yol + ".tmp"
    try:
        with open(gecici, "w", encoding="utf-8") as f:
            json.dump(ayar, f, ensure_ascii=False, indent=2)
        yerine_koy(gecici, yol)
    except OSError as h:
        raise KayitHatasi(f"{os.path.basename(yol)} yazilamadi: {h}") from None


# --- Arka uclar: OpenAI uyumlu /v1/chat/completions ya da sahte ---

class ModelHatasi(RuntimeError):
    """Arka uc cevap vermedi ya da cevabi anlasilmadi (sunucu 502 doner; durum ilerlemez)."""


class _YonlendirmeYok(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *_):   # None: urllib yonlendirmeyi izlemez, 3xx HTTPError olarak gelir
        return None


_ACICI = urllib.request.build_opener(_YonlendirmeYok)
CEVAP_SINIRI = 4_000_000   # bayt; tek model cevabi


def _anahtar_basligi(env, anahtar):
    """Authorization: bellekteki anahtar (ekrandan) ya da ortam degiskeni (dosyada yalniz ADI)."""
    if anahtar:
        return {"Authorization": f"Bearer {anahtar}"}
    if env:
        deger = os.environ.get(env, "")
        if not deger:
            raise ModelHatasi(f"ortam degiskeni bos: {env}")
        return {"Authorization": f"Bearer {deger}"}
    return {}


def _ozet(ham, basliklar, n=200):
    """Uzak govdenin kisa ozeti (hata mesaji icin). Govde gonderilen anahtarin 6+ karakterlik herhangi bir parcasini
    iceriyorsa (yansitma; JSON/URL kacisi farkina karsi yalniz harf-rakamla da bakilir) hic gosterilmez. Kesmeden
    ve repr'den ONCE ham metinde denetlenir: kesilen yarim anahtar da yakalanir."""
    anahtar = basliklar.get("Authorization", "")[len("Bearer "):]
    metin = ham.decode("utf-8", "replace")
    sade = lambda x: re.sub(r"[^0-9A-Za-z]", "", x)   # noqa: E731
    for k, g in ((anahtar, metin), (sade(anahtar), sade(metin))):
        if any(k[i:i + 6] in g for i in range(len(k) - 5)):
            return "(govde gosterilmedi: anahtar parcasi iceriyor)"
    return repr(ham[:n])


# Durust, sabit istemci adi: urllib'in varsayilan "Python-urllib/3.x"sini bazi saglayicilarin onundeki Cloudflare
# reddediyor (Groq: 403 "error code: 1010"). Tarayici taklidi yapilmaz.
USER_AGENT = f"Colosseum/{__version__}"
ADRES_IPUCU = ("Adres, saglayicinin API adresi olmali (or. https://api.groq.com/openai/v1), anahtar sayfasinin "
               "adresi degil")
_IPUCU = {400: "istegi ve adresi kontrol et", 401: "anahtari kontrol et",
          403: "anahtarin bu uca izni yok ya da adres yanlis. " + ADRES_IPUCU, 404: ADRES_IPUCU,
          429: "istek siniri asildi, biraz sonra dene"}


def _http(url, veri, basliklar, zaman_asimi, kim, ad, sinir=None, liste=False):
    """Tek HTTP istegi (veri None: GET). Yonlendirme izlenmez (Authorization baska adrese tasinmasin); cevap
    sinir (varsayilan CEVAP_SINIRI) ile sinirli; hatalar anlasilir ModelHatasi. liste: model listesi; hata
    durumunda uzak govde hic dondurulmez (kullanicinin yazdigi adres ic agda olabilir), yalniz kod + ipucu."""
    sinir = sinir or CEVAP_SINIRI
    istek = urllib.request.Request(url, data=veri, headers={"User-Agent": USER_AGENT, "Accept": "application/json",
                                                            **basliklar}, method="GET" if veri is None else "POST")
    try:
        with _ACICI.open(istek, timeout=zaman_asimi) as cevap:
            ham = cevap.read(sinir + 1)
    except urllib.error.HTTPError as h:
        with h:
            govde = h.read(65536)
        if 300 <= h.code < 400:
            raise ModelHatasi(f"{kim}: HTTP {h.code} yonlendirmesi reddedildi (base_url'yi son adresle "
                              f"yazin)") from None
        if liste:
            ipucu = _IPUCU.get(h.code, "saglayici tarafinda sorun, biraz sonra dene" if h.code >= 500 else "")
            raise ModelHatasi(f"{kim}: Model listesi alınamadı (HTTP {h.code})" + (f": {ipucu}" if ipucu else "")) from None
        raise ModelHatasi(f"{kim}: HTTP {h.code} {_ozet(govde, basliklar)}") from None
    except OSError as h:   # URLError, zaman asimi, baglanti
        if isinstance(getattr(h, "reason", h), ConnectionRefusedError):
            yer = "Ollama'ya" if urllib.parse.urlsplit(url).port == 11434 else f"{url.split('?')[0]} adresine"
            raise ModelHatasi(f"{yer} bağlanılamadı: çalıştığından emin ol ({ad})") from None
        if isinstance(getattr(h, "reason", h), TimeoutError) and not liste:   # liste suresi sabit (15 sn)
            raise ModelHatasi(f"{kim}: {zaman_asimi} sn içinde cevap gelmedi (zaman aşımı); model yavaşsa "
                              f"kurulumdaki model bekleme süresini (zaman_asimi) artırın") from None
        raise ModelHatasi(f"{kim}: {h}") from None
    if len(ham) > sinir:
        raise ModelHatasi(f"{kim}: cevap {sinir} bayttan buyuk")
    return ham


MODEL_LISTESI_SINIRI = 3000

# Hazir saglayicilar: TEK veri tablosu (sayfa /durum ile alir). Her girdi resmi belgeden dogrulandi (kaynak + tarih;
# tarih fiyat tahmininin tarihidir, url'ler 2026-12-10'da yeniden dogrulandi).
# url: OpenAI uyumlu base_url (sohbet <url>/chat/completions); liste: GET <url>/models belgede var mi (yoksa model adi elle);
# liste_bicimi (istege bagli, yoksa "openai"): LISTE_BICIMLERI anahtari (yalniz model listesi istegi; sohbet OpenAI uyumlu).
# anahtar / fiyat: anahtar ve fiyat-limit sayfasi (dogrulanamadiysa None, baglanti gosterilmez); sik: listenin basinda.
# ucret: saglayici duzeyinde TAHMINI etiket (ucretsiz_katman / ucretli / bilinmiyor), istisna: [(model kimligi kalibi, etiket)].
# Guncellemek: girdiyi resmi sayfadan yeniden dogrulayip tarihi degistir. Fiyat tahminini kaldirmak: "ucret"leri
# "bilinmiyor" yap (ya da fiyat_tahmini hep {"etiket": "bilinmiyor"} donsun).
_T = "2026-11-17"
SAGLAYICILAR = {
    "openai": {"ad": "OpenAI", "url": "https://api.openai.com/v1", "liste": True, "sik": True,
               "anahtar": "https://platform.openai.com/api-keys", "fiyat": "https://developers.openai.com/api/docs/pricing",
               "ucret": "ucretli", "istisna": [], "kaynak": "https://developers.openai.com/api/docs/quickstart", "tarih": _T},
    "openrouter": {"ad": "OpenRouter", "url": "https://openrouter.ai/api/v1", "liste": True, "sik": True,
                   "anahtar": "https://openrouter.ai/keys", "fiyat": "https://openrouter.ai/models",
                   "ucret": "bilinmiyor", "istisna": [],   # fiyat model listesinden kesin gelir
                   "kaynak": "https://openrouter.ai/docs/api-reference/list-available-models", "tarih": _T},
    "groq": {"ad": "Groq", "url": "https://api.groq.com/openai/v1", "liste": True, "sik": True,
             "anahtar": "https://console.groq.com/keys", "fiyat": "https://console.groq.com/docs/rate-limits",
             "ucret": "ucretsiz_katman", "istisna": [], "kaynak": "https://console.groq.com/docs/rate-limits", "tarih": _T},
    "gemini": {"ad": "Google AI Studio (Gemini)", "url": "https://generativelanguage.googleapis.com/v1beta/openai",
               "liste": True, "sik": True, "liste_bicimi": "gemini", "anahtar": "https://aistudio.google.com/apikey",
               "fiyat": "https://aistudio.google.com/docs/pricing", "ucret": "ucretsiz_katman",
               "istisna": [(r"gemini-4-(carbon|argon)|omni|pro-preview|image|banana|lyria", "ucretli")],
               "kaynak": "https://aistudio.google.com/docs/pricing", "tarih": _T},
    "anthropic": {"ad": "Anthropic (Claude)", "url": "https://api.anthropic.com/v1", "liste": True, "sik": True,
                  "liste_bicimi": "anthropic", "anahtar": "https://platform.claude.com/settings/keys", "fiyat": None, "ucret": "bilinmiyor",
                  "istisna": [], "kaynak": "https://platform.claude.com/docs/en/cli-sdks-libraries/libraries/openai-sdk", "tarih": _T},
    "cerebras": {"ad": "Cerebras", "url": "https://api.cerebras.ai/v1", "liste": True, "sik": False,
                 "anahtar": "https://cloud.cerebras.ai", "fiyat": "https://inference-docs.cerebras.ai/support/rate-limits",
                 "ucret": "ucretli", "istisna": [], "kaynak": "https://inference-docs.cerebras.ai/support/rate-limits",
                 "tarih": _T},
    "mistral": {"ad": "Mistral", "url": "https://api.mistral.ai/v1", "liste": True, "sik": False,
                "anahtar": "https://console.mistral.ai/api-keys", "fiyat": "https://docs.mistral.ai/inference/pricing",
                "ucret": "bilinmiyor", "istisna": [], "kaynak": "https://docs.mistral.ai/api/endpoint/models", "tarih": _T},
    "deepseek": {"ad": "DeepSeek", "url": "https://api.deepseek.com", "liste": True, "sik": False,
                 "anahtar": "https://platform.deepseek.com/api_keys",
                 "fiyat": "https://api-docs.deepseek.com/quick_start/pricing", "ucret": "bilinmiyor", "istisna": [],
                 "kaynak": "https://api-docs.deepseek.com/", "tarih": _T},
    "xai": {"ad": "xAI (Grok)", "url": "https://api.x.ai/v1", "liste": True, "sik": False, "anahtar": None,
            "fiyat": None, "ucret": "bilinmiyor", "istisna": [], "kaynak": "https://docs.grok.com/docs/api-reference",
            "tarih": _T},
    "together": {"ad": "Together AI", "url": "https://api.together.ai/v1", "liste": True, "sik": False,
                 "anahtar": "https://api.together.ai/settings/projects/~current/api-keys", "fiyat": None,
                 "ucret": "bilinmiyor", "istisna": [],
                 "kaynak": "https://docs.together.ai/docs/openai-api-compatibility", "tarih": _T},
    "fireworks": {"ad": "Fireworks AI", "url": "https://api.fireworks.ai/inference/v1", "liste": True, "sik": False,
                  "anahtar": None, "fiyat": None, "ucret": "bilinmiyor", "istisna": [],
                  "kaynak": "https://docs.fireworks.ai/tools-sdks/openai-compatibility", "tarih": _T},
    "deepinfra": {"ad": "DeepInfra", "url": "https://api.deepinfra.com/v1/openai", "liste": True, "sik": False,
                  "anahtar": None, "fiyat": "https://deepinfra.com/models", "ucret": "bilinmiyor", "istisna": [],
                  "kaynak": "https://docs.deepinfra.com/chat/overview", "tarih": _T},
    "huggingface": {"ad": "Hugging Face (Inference Providers)", "url": "https://router.huggingface.co/v1", "liste": True,
                    "sik": False, "anahtar": "https://huggingface.co/settings/tokens",
                    "fiyat": "https://huggingface.co/docs/inference-providers/pricing", "ucret": "bilinmiyor",
                    "istisna": [], "kaynak": "https://huggingface.co/docs/inference-providers/index", "tarih": _T},
    "moonshot": {"ad": "Moonshot (Kimi)", "url": "https://api.moonshot.ai/v1", "liste": True, "sik": False,
                 "anahtar": "https://platform.kimi.ai/console/api-keys",
                 "fiyat": "https://platform.kimi.ai/docs/pricing/chat", "ucret": "bilinmiyor", "istisna": [],
                 "kaynak": "https://platform.kimi.ai/docs/guide/start-using-kimi-api", "tarih": _T},
}


def fiyat_tahmini(base_url, model_id):
    """SAGLAYICILAR'dan (adresi birebir tutan girdi) etiket; tablodan gelen her bilinen etiket "tahmini" isaretlidir."""
    g = next((v for v in SAGLAYICILAR.values() if v["url"] == base_url.rstrip("/")), None)
    etiket = next((e for k, e in g["istisna"] if re.search(k, model_id)), g["ucret"]) if g else "bilinmiyor"
    return {"etiket": etiket} if etiket == "bilinmiyor" else {"etiket": etiket, "tahmini": True, "tarih": g["tarih"]}


def _fiyat_sayisi(x):
    """OpenRouter fiyat alani (USD/token, metin ya da sayi) -> float; bozuk/negatif (or. "-1" dinamik) -> None."""
    if isinstance(x, bool) or not isinstance(x, (str, int, float)):
        return None
    try:
        x = float(x)
    except ValueError:
        return None
    return x if math.isfinite(x) and x >= 0 else None


def model_fiyati(b, m, mid):
    """Yalniz yanittan suzulmus fiyat bilgisi: Ollama yerel (ucretsiz); 'pricing' veren uc (OpenRouter) kesin;
    otekiler SAGLAYICILAR tahmini. Ham nesne sayfaya gitmez."""
    if b["tur"] == "ollama":
        return {"etiket": "ucretsiz", "yerel": True}
    p = m.get("pricing")
    if not isinstance(p, dict):
        return fiyat_tahmini(b["base_url"], mid)
    i, c = _fiyat_sayisi(p.get("prompt")), _fiyat_sayisi(p.get("completion"))
    if mid.endswith(":free") or (i == 0 and c == 0):
        return {"etiket": "ucretsiz"}
    if i is None or c is None:
        return {"etiket": "bilinmiyor"}
    return {"etiket": "ucretli", "istem": round(i * 1e6, 4), "tamamlama": round(c * 1e6, 4)}   # 1M token basina $
LISTE_BOYUT_SINIRI = 1_500_000   # bayt; OpenRouter'in tam listesi 2026-11'de ~0,85 MB


# Saglayiciya-ozel model listesi bicimleri (SAGLAYICILAR[..]["liste_bicimi"]). Baslik ADLARI sabit buradan; anahtar
# yalniz bellekten/ortamdan ve yalniz tablodaki adrese (base_url tablo url'siyle birebir ayni olmali) gider.
# Anthropic: x-api-key + anthropic-version, {"data": [{"id", "display_name"}], "has_more", "last_id"}, ?after_id=.
# Gemini: OpenAI bicimi ama kimlikler "models/gemini-..."; sohbet ucu (belge) onceksiz "gemini-..." bekler.
LISTE_BICIMLERI = {"anthropic": {"anahtar_basligi": "x-api-key", "basliklar": {"anthropic-version": "2023-06-01"},
                                 "sorgu": "limit=1000"},
                   "gemini": {"onek": "models/"}}
LISTE_SAYFA_SINIRI = 3


def _liste_sayfasi(veri, bicim):
    """Tek ayristirma: (model nesneleri, sonraki sayfa imleci ya da None). ollama {"models"}, openai {"data"},
    anthropic {"data", "has_more", "last_id"}."""
    liste = veri["models"] if bicim == "ollama" else veri["data"]
    if not isinstance(liste, list):
        raise TypeError
    imlec = veri.get("last_id") if bicim == "anthropic" and veri.get("has_more") is True else None
    return liste, imlec if isinstance(imlec, str) and 0 < len(imlec) <= 200 else None


def model_listesi(b, anahtar=None, zaman_asimi=15):
    """Baglantinin kullanabildigi modeller. Ollama: /api/tags (kurulu modeller); API: GET /models (OpenAI uyumlu ya da
    tablodaki saglayiciya-ozel bicim, en cok LISTE_SAYFA_SINIRI sayfa).
    Doner: [{"id", "bilgi"}] (yalniz kisa metinler; liste guvenilmez veridir, sayfada textContent ile basilir)."""
    kok = b["base_url"].rstrip("/")
    bicim = "ollama" if b["tur"] == "ollama" else next(
        (g.get("liste_bicimi", "openai") for g in SAGLAYICILAR.values() if g["url"] == kok), "openai")
    basliklar = _anahtar_basligi(b["api_key_env"], anahtar)
    ozel = LISTE_BICIMLERI.get(bicim, {})
    if "anahtar_basligi" in ozel:
        deger = basliklar.pop("Authorization", "")[len("Bearer "):]
        basliklar = {**ozel["basliklar"], **({ozel["anahtar_basligi"]: deger} if deger else {})}
    url = kok + ("/api/tags" if bicim == "ollama" else "/models") + (f"?{ozel['sorgu']}" if "sorgu" in ozel else "")
    liste = []
    for _ in range(LISTE_SAYFA_SINIRI):
        ham = _http(url, None, basliklar, zaman_asimi, b["ad"], b["ad"], sinir=LISTE_BOYUT_SINIRI, liste=True)
        try:
            sayfa, imlec = _liste_sayfasi(json.loads(ham), bicim)
        except (ValueError, KeyError, TypeError, AttributeError):
            raise ModelHatasi(f"{b['ad']}: Model listesi alınamadı: cevap OpenAI uyumlu model listesi degil. "
                              f"{ADRES_IPUCU}") from None
        liste += sayfa
        if not imlec or len(liste) >= MODEL_LISTESI_SINIRI:
            break
        url = f"{kok}/models?{ozel['sorgu']}&after_id={urllib.parse.quote(imlec, safe='')}"
    cikti = []
    for m in liste[:MODEL_LISTESI_SINIRI]:
        if not isinstance(m, dict):
            continue
        mid = m.get("name") if b["tur"] == "ollama" else m.get("id")
        if "onek" in ozel and isinstance(mid, str) and mid.startswith(ozel["onek"]):
            mid = mid[len(ozel["onek"]):]
        if not isinstance(mid, str) or not 0 < len(mid) <= 100:
            continue
        if b["tur"] == "ollama":
            d = m.get("details") if isinstance(m.get("details"), dict) else {}
            parca = [d.get("parameter_size"), d.get("quantization_level"),
                     f"{m['size'] / 1e9:.1f} GB" if isinstance(m.get("size"), (int, float)) else None]
        else:
            baglam = m.get("context_length")
            parca = [m.get("owned_by") or m.get("display_name"), f"{baglam:,} bağlam".replace(",", ".")
                     if isinstance(baglam, int) and not isinstance(baglam, bool) else None]
        cikti.append({"id": mid, "bilgi": " · ".join(str(x)[:40] for x in parca if isinstance(x, (str, int, float)) and x),
                      "fiyat": model_fiyati(b, m, mid)})
    return sorted(cikti, key=lambda m: m["id"].casefold())


def cagir(uc, mesajlar, zaman_asimi, anahtar=None):
    """OpenAI uyumlu sohbet ucu (Ollama, OpenAI, vb.). Anahtar: bellekte (ekrandan girilen) ya da ortam
    degiskeninde (api_key_env); dosyaya hic yazilmaz. Yonlendirme izlenmez."""
    basliklar = {"Content-Type": "application/json", **_anahtar_basligi(uc.get("api_key_env"), anahtar)}
    govde = {"model": uc["model"], "messages": mesajlar, "temperature": uc.get("sicaklik", 0.7),
             "max_tokens": uc.get("max_tokens", 4096), "stream": False}
    if uc.get("dusunme"):
        govde["reasoning_effort"] = uc["dusunme"]
    ham = _http(uc["base_url"].rstrip("/") + "/chat/completions", json.dumps(govde).encode(), basliklar,
                zaman_asimi, uc["model"], uc.get("ad", uc["model"]))
    try:
        secim = json.loads(ham)["choices"][0]
        metin = secim["message"]["content"]
    except (ValueError, KeyError, IndexError, TypeError):
        raise ModelHatasi(f"{uc['model']}: OpenAI uyumlu olmayan cevap {_ozet(ham, basliklar)}") from None
    if metin is not None and not isinstance(metin, str):
        raise ModelHatasi(f"{uc['model']}: cevap metni yazi degil")
    if not (metin or "").strip() and secim.get("finish_reason") == "length":
        # dusunen modeller (Ollama: message.reasoning) max_tokens'i cevaptan once bitirebilir
        raise ModelHatasi(f"{uc['model']}: max_tokens ({uc.get('max_tokens', 4096)}) cevap yazilmadan bitti "
                          f"(dusunme payi?); arka ucta max_tokens'i artirin ya da dusunme: none secin")
    return metin or ""


_SAHTE_AD = ["Kızıl Tilki", "Sessiz Çekiç", "Gece Kuşu", "Taş Ağız", "Yarım Ay", "Kör Baykuş", "Demirci Kız",
             "Tuz Gözlü", "Kuru Dal", "Uzun Gölge", "Bakır Diş", "Rüzgâr Payı"]


def sahte(adim):
    """Deterministik sahte model: ayni adim -> ayni metin. Model yuku yok."""
    h = int(hashlib.sha256(json.dumps(adim, sort_keys=True).encode()).hexdigest(), 16)
    t = adim["tur"]
    if t == "aday":
        i = adim["i"]
        ad = _SAHTE_AD[i % len(_SAHTE_AD)] + (f" {i // len(_SAHTE_AD) + 1}" if i >= len(_SAHTE_AD) else "")
        yon = ["baştan", "sondan", "ortadan", "yandan"][h % 4]
        return json.dumps({"ad": ad, "yaklasim": f"Yaklaşım {i + 1}: sorunu {yon} ele alır.",
                           "cozum": f"{ad} çözümü (sahte).\n1. Adım bir.\n2. Adım iki.\n3. Sonuç {h % 1000}."},
                          ensure_ascii=False)
    if t == "soz":
        kusur = ["ayrıntıda boğuluyor", "kenar durumları unutuyor", "gereğinden uzun", "kanıt göstermiyor"][h % 4]
        return f"Ben, {adim['kim']}, daha sade ve sağlam bir yol öneriyorum. {adim['rakip']} ise {kusur}. (söz {adim['j'] + 1})"
    if t == "gorus":
        return f"Bence {adim['a'] if h % 2 else adim['b']} daha tutarlı; öteki iyi bir fikir ama gerekçesi zayıf."
    if t == "oy":
        return json.dumps({"kazanan": "A" if h % 3 else "B", "sebep": "Daha açık ve eksiksiz."},
                          ensure_ascii=False)
    raise ValueError(t)


# --- Arena: kurulum + durum + adim yurutucu ---

YEDEK_SAYISI = 5


class AdimUyusmaz(ValueError):
    """Istek eski bir adima ait; sunucu 409 ve guncel durumu doner, sayfa esitlenir."""


class OnayGerek(ValueError):
    """Kullanici onayi olmadan devam edilmez; sunucu 409 ve neyin onaylanacagini doner."""

    def __init__(self, anahtarlar=(), yarim=None):
        self.anahtarlar, self.yarim = list(anahtarlar), yarim
        parca = [f"{u['api_key_env']} anahtari -> {u['base_url']} ({u['ad']})" for u in self.anahtarlar]
        if yarim:
            parca.append(f"yarim turnuva ({yarim['adim']}/{yarim['toplam']} adim) yedeklenip yenisi kurulacak")
        super().__init__("onay gerekli: " + "; ".join(parca))


def tek_hakem(ayar):
    """Birden cok konsulun hepsi ayni modeli (ayni adres + model adi) kullaniyor mu: pratikte tek hakem. Yalniz uyari."""
    uclar = {u["ad"]: (u["base_url"], u["model"]) for u in ayar.get("arka_uclar", [])}
    ks = ayar.get("konsuller", [])
    return len(ks) > 1 and len({uclar.get(k["uc"], k["uc"]) for k in ks}) == 1


def anahtar_hedefleri(ayar):
    """Dogrulanmis ayarda anahtar tasiyan arka uclar: anahtar ancak bunlarin base_url'sine gider."""
    return [u for u in ayar["arka_uclar"] if u["api_key_env"]]

class Arena:
    def __init__(self, ayar, ayar_yolu, durum_yolu, cikti_klasoru, sahte_gecikme=0.6, zorla_sahte=False,
                 gercek=cagir):
        self.ayar, self.ayar_yolu, self.durum_yolu, self.cikti_klasoru = ayar, ayar_yolu, durum_yolu, cikti_klasoru
        self.sahte_gecikme, self.zorla_sahte, self.gercek = sahte_gecikme, zorla_sahte, gercek
        self.kilit = threading.Lock()
        self.durum = None   # kurulum ekrani "Arenayi ac" ya da "Surdur" diyene kadar turnuva yok
        self.onayli = set()   # bu oturumda kullanicinin onayladigi (base_url, api_key_env) ciftleri
        # ekrandan girilen API anahtarlari: (baglanti adi, sohbet base_url'si) -> anahtar. YALNIZ bellekte: hicbir
        # dosyaya, yedege, gunluge, hata mesajina ya da HTTP yanitina yazilmaz; sunucu kapaninca unutulur.
        self.bellek = {}

    def anahtar_koy(self, govde):
        """Ekrandan girilen anahtari bellege koyar (anahtar "" ise siler). Anahtar yazildigi anda adresi ekranda
        gorunen baglantiya baglanir: dosya sonradan baska adres yazarsa (ad, adres) eslesmez, anahtar gitmez."""
        b = baglanti_dogrula(govde.get("baglanti"), anahtarli=True)
        anahtar = govde.get("anahtar")
        if not isinstance(anahtar, str) or (anahtar and not re.fullmatch(r"[\x21-\x7e]{8,500}", anahtar)):
            raise ValueError("anahtar: 8-500 karakter, bosluksuz yazdirilabilir ASCII olmali")
        with self.kilit:
            if anahtar:
                self.bellek[(b["ad"], cagri_url(b))] = anahtar
            else:
                self.bellek.pop((b["ad"], cagri_url(b)), None)
        return {"anahtarlar": self.anahtar_ozeti()}

    def anahtar_ozeti(self):
        """Yanitlara giden tek anahtar bilgisi: hangi baglantinin bellekte (ekrandan girilmis) anahtari var. Anahtarin
        hicbir karakteri yanitlara girmez; ortam degiskenli baglantida kaynak zaten degiskenin adidir."""
        return [{"ad": ad, "base_url": url, "kaynak": "ekran"} for (ad, url) in self.bellek]

    def gizle(self, metin):
        """Hata metinlerinden bellekteki ve ortam degiskenindeki anahtarlari siler (uzak sunucu anahtari hata
        mesajinda geri yansitabilir)."""
        envler = {u.get("api_key_env") for u in (self.ayar.get("arka_uclar") or []) if isinstance(u, dict)}
        envler |= {b.get("api_key_env") for b in (self.ayar.get("baglantilar") or []) if isinstance(b, dict)}
        gizliler = list(self.bellek.values()) + [os.environ.get(e, "") for e in envler if e]
        for k in sorted((k for k in gizliler if len(k) >= 4), key=len, reverse=True):
            metin = metin.replace(k, "[anahtar]")
        return metin

    def modeller(self, govde):
        """Kurulumdaki 'modelleri getir': baglantinin model listesi (sunucu tarafinda). Ortam degiskenli anahtar
        once onay ister (dosyadan gelen baglanti da bu uctan anahtar sizdiramasin); bellekteki anahtar ekranda,
        adresinin yaninda girildigi icin onayli sayilir. --sahte: ag yok, deneme listesi."""
        b = baglanti_dogrula(govde.get("baglanti"))
        if self.zorla_sahte:
            return {"modeller": [{"id": f"deneme-{x}", "bilgi": "deneme kipi (model çağrılmaz)",
                                  "fiyat": model_fiyati(b, {}, f"deneme-{x}")}   # secilen panelle ayni etiket
                                 for x in ("hizli", "dengeli", "dusunen")], "deneme": True}
        if b["api_key_env"]:
            u = {"ad": b["ad"], "base_url": cagri_url(b), "api_key_env": b["api_key_env"]}
            with self.kilit:
                eksik = self._onay_bekleyen({"arka_uclar": [u]}, govde.get("onay_anahtarlar"))
            if eksik:
                raise OnayGerek(eksik)
        return {"modeller": model_listesi(b, self.bellek.get((b["ad"], cagri_url(b))))}

    def yarim(self):
        """durum.json'da bitmemis turnuva var mi (kurulum ekranindaki 'surdur' dugmesi icin)."""
        try:
            with open(self.durum_yolu, encoding="utf-8") as f:
                d = json.load(f)
            return None if d.get("sampiyon") else {"gorev": d["gorev"][:200], "adim": d["adim"],
                                                    "toplam": turnuva.toplam_adim(d)}
        except (OSError, ValueError, KeyError):
            return None

    def _onay_bekleyen(self, ayar, onay=None):
        """Anahtar tasiyan ve bu oturumda onaylanmamis arka uclar. onay: sayfadan [[base_url, api_key_env], ...];
        yalniz bu ayarda gercekten istenen ciftler onayliya eklenir."""
        if self.zorla_sahte:   # --sahte: hicbir arka uca istek gitmez
            return []
        istenen = anahtar_hedefleri(ayar)
        ciftler = {(u["base_url"], u["api_key_env"]) for u in istenen}
        for x in onay if isinstance(onay, list) else []:
            if isinstance(x, list) and len(x) == 2 and tuple(x) in ciftler:
                self.onayli.add(tuple(x))
        return [u for u in istenen if (u["base_url"], u["api_key_env"]) not in self.onayli]

    def _yedekle(self):
        """Var olan durum.json zaman damgali kopyalanir; en yeni YEDEK_SAYISI yedek kalir."""
        if not os.path.exists(self.durum_yolu):
            return
        try:
            shutil.copy2(self.durum_yolu, f"{self.durum_yolu}.{datetime.now():%Y%m%d-%H%M%S-%f}.yedek")
            for eski in sorted(glob.glob(glob.escape(self.durum_yolu) + ".*.yedek"))[:-YEDEK_SAYISI]:
                os.remove(eski)
        except OSError as h:
            raise KayitHatasi(f"durum.json yedeklenemedi, yeni turnuva kurulmadi: {h}") from None

    def kur(self, govde):
        """Kurulum ekranindan: dogrula, onay iste (anahtar->adres, yarim turnuvanin ustune yazma), colosseum.json'a yaz,
        eski durumu yedekle, TAZE turnuva baslat. Onay eksikse OnayGerek (hicbir sey degismez)."""
        ayar = ayar_dogrula(govde)
        with self.kilit:
            eksik = self._onay_bekleyen(ayar, govde.get("onay_anahtarlar"))
            yarim = None if govde.get("ustune_yaz") is True else self.yarim()
            if eksik or yarim:
                raise OnayGerek(eksik, yarim)
            n = ayar["gladyator"]
            adlar = {"model": [], "uret": ad_uret(n, ayar["gorev"]),
                     "elle": ayar["gladyator_adlari"][:n]}[ayar["ad_kaynagi"]]
            if ayar["ad_kaynagi"] == "elle" and len(adlar) < n:   # eksik elle adlar uretecle tamamlanir
                adlar += [x for x in ad_uret(2 * n, ayar["gorev"]) if x not in adlar][:n - len(adlar)]
            r, imp = ayar["tema"]["roller"], ayar["tema"]["imparator"]
            d = turnuva.yeni_durum(ayar["gorev"], n, [k["ad"] for k in ayar["konsuller"]], ayar["soz_sayisi"],
                                   ayar["dil"], ayar["olcut"], adlar,
                                   {"gladyator": r["gladyator"], "konsul": r["konsul"], "imparator": r["imparator"],
                                    "imparator_adi": " ".join(x for x in (imp["unvan"], imp["ad"]) if x)},
                                   kurul=ayar["kurul"])
            d["ayar"] = ayar   # surdurmede ayni arka uclar ve gorunum kullanilsin
            if not self.zorla_sahte:   # --sahte: deneme modelleri kalici ayara yazilmasin (gercek calistirmada yoklar)
                ayar_kaydet(self.ayar_yolu, ayar)
            self._yedekle()
            self.kaydet(d)
            self.ayar, self.durum = ayar, d

    def surdur(self, onay=None):
        """durum.json'daki turnuvaya don. Icindeki ayar da guvenilmez dosyadir: ayni dogrulama ve ayni onay."""
        with self.kilit:
            with open(self.durum_yolu, encoding="utf-8") as f:
                d = json.load(f)
            if not isinstance(d, dict) or d.get("surum") != turnuva.SURUM or "ayar" not in d:
                raise ValueError("durum.json bu surumle uyumsuz")
            try:
                d["ayar"] = ayar_dogrula(d["ayar"])
            except ValueError as h:
                raise ValueError(f"durum.json ayari gecersiz: {h}") from None
            eksik = self._onay_bekleyen(d["ayar"], onay)
            if eksik:
                raise OnayGerek(eksik)
            self.durum = d

    def kaydet(self, d):
        """d'yi durum.json'a yazar. Hata: KayitHatasi (cagiran bellekteki durumu degistirmemis olur)."""
        gecici = self.durum_yolu + ".tmp"
        try:
            with open(gecici, "w", encoding="utf-8") as f:
                json.dump(d, f, ensure_ascii=False, indent=1)
            yerine_koy(gecici, self.durum_yolu)
        except OSError as h:
            raise KayitHatasi(f"durum.json yazilamadi, adim geri alindi: {h}") from None

    def ilerleme(self, d=None):
        d = d or self.durum
        return [d["adim"], turnuva.toplam_adim(d), d.get("gecersiz_oy", 0)]

    def _model(self, rol, mesajlar, adim):
        a = self.durum["ayar"]
        uc_ad = (a["gladyator_uclari"][rol[1] % len(a["gladyator_uclari"])] if rol[0] == "gladyator"
                 else a["konsuller"][rol[1]]["uc"])
        if self.zorla_sahte or uc_ad == SAHTE:
            time.sleep(self.sahte_gecikme)   # "dusunuyor" animasyonu gorunsun
            return sahte(adim)
        uc = next(u for u in a["arka_uclar"] if u["ad"] == uc_ad)
        if uc["api_key_env"] and (uc["base_url"], uc["api_key_env"]) not in self.onayli:   # kur/surdur onay ister
            raise ValueError(f"onaylanmamis anahtar gonderimi: {uc['api_key_env']} -> {uc['base_url']}")
        anahtar = None if uc["api_key_env"] else self.bellek.get((uc.get("baglanti"), uc["base_url"]))
        return self.gercek(uc, mesajlar, a["zaman_asimi"], anahtar)

    def adim(self, beklenen):
        """SIRADAKI tek adimi hesaplar (en cok bir model cagrisi), duruma isler, diske yazar.
        beklenen: istemcinin bildigi adim numarasi; uyusmazsa (yeniden deneme, ikinci sekme) model cagrilmaz."""
        with self.kilit:
            if self.durum is None:
                raise ValueError("turnuva kurulmadi")
            if isinstance(beklenen, bool) or beklenen != self.durum["adim"]:
                raise AdimUyusmaz(f"adim uyusmuyor: istenen {beklenen!r}, sunucuda {self.durum['adim']}")
            d = copy.deepcopy(self.durum)   # bellekteki durum ancak diske yazildiktan sonra degisir
            adim = turnuva.siradaki(d)
            if adim["tur"] == "bitti":
                return {"adim": adim, "siradaki": adim, "ilerleme": self.ilerleme()}
            rol, mesajlar = turnuva.istem(d, adim)
            sonuc = turnuva.uygula(d, adim, self._model(rol, mesajlar, adim) if mesajlar else None)
            self.kaydet(d)
            self.durum = d
            sonuc.update(siradaki=turnuva.siradaki(d), ilerleme=self.ilerleme())
            return sonuc

    def sec(self, ad):
        """Imparatorun son sozu: secilen cozum cikti/ altina yazilir."""
        with self.kilit:
            d = self.durum
            g = next((x for x in (d or {}).get("gladyatorler", []) if x["ad"] == ad), None)
            if not d or not d["sampiyon"] or not g:
                raise ValueError("turnuva bitmedi ya da boyle bir gladyator yok")
            os.makedirs(self.cikti_klasoru, exist_ok=True)
            temiz_ad = re.sub(r'[^\w-]+', '_', ad).strip('_') or 'cozum'
            dosya = f"{time.strftime('%Y%m%d-%H%M%S')}_{temiz_ad}.md"
            with open(os.path.join(self.cikti_klasoru, dosya), "w", encoding="utf-8") as f:
                f.write(f"# {ad}\n\n{d['gorev']}\n\n_{g['yaklasim']}_\n\n{g['cozum']}\n")
            d = {**d, "secilen": ad}
            self.kaydet(d)
            self.durum = d
            return {"dosya": f"cikti/{dosya}", "secilen": ad}

    def genel(self):
        d = self.durum   # tek okuma: adim() durumu yerinde degil, kopyalayip degistirir
        # saglayicilar iki yanitta da: "Yeni turnuva" kurulumu turnuva yanitiyla acar
        hazir = {k: {a: v[a] for a in ("ad", "url", "liste", "sik", "anahtar", "fiyat", "ucret", "tarih")}
                 for k, v in SAGLAYICILAR.items()}
        if d is None:
            return {"kurulum": True, "ayar": self.ayar, "yarim": self.yarim(), "sahte_zorla": self.zorla_sahte,
                    "saglayicilar": hazir, "anahtarlar": self.anahtar_ozeti()}
        return {"kurulum": False, "ayar": d["ayar"], "durum": d, "sahte_zorla": self.zorla_sahte, "saglayicilar": hazir,
                "tek_hakem": tek_hakem(d["ayar"]),
                "siradaki": turnuva.siradaki(d), "ilerleme": self.ilerleme(d), "anahtarlar": self.anahtar_ozeti()}


# --- HTTP ---

def istek_izinli(yontem, basliklar, port):
    """Host her istekte yerel olmali (DNS rebinding); durum degistiren POST'ta Origin de ayni yerel koken olmali."""
    yerel = {f"127.0.0.1:{port}", f"localhost:{port}"}
    if basliklar.get("Host") not in yerel:
        return False
    if yontem == "POST":
        return basliklar.get("Origin") in {f"http://{h}" for h in yerel}
    return True


GOVDE_SINIRI = 200_000   # bayt; sayfadan gelen tek istek


def isleyici_kur(arena, port):
    """Doner: (isleyici sinifi, belirtec). Belirtec her acilista yeni; sayfaya gomulur, her POST'ta X-Token olarak
    geri gelmeli (baska bir yerel surec/sekme Origin'i taklit etse bile sayfayi okuyamadan POST atamaz)."""
    belirtec = secrets.token_urlsafe(32)
    with open(os.path.join(KLASOR, "index.html"), "rb") as f:
        # CRLF -> LF: tarayici betigi LF ile ozetler; Windows git (autocrlf) CRLF cikarirsa CSP ozeti tutmaz, sayfa bos kalir
        sayfa = f.read().replace(b"\r\n", b"\n").replace(b"{{BELIRTEC}}", belirtec.encode())
    betikler = re.findall(rb"<script>(.*?)</script>", sayfa, re.S)
    ozler = " ".join(f"'sha256-{base64.b64encode(hashlib.sha256(b).digest()).decode()}'" for b in betikler)
    csp = (f"default-src 'none'; script-src {ozler}; style-src 'unsafe-inline'; img-src 'self' data: blob:; "
           "connect-src 'self'; base-uri 'none'; form-action 'none'; frame-ancestors 'none'")

    class Isleyici(BaseHTTPRequestHandler):
        timeout = 30   # bos/yavas soket bir is parcacigini en cok bu kadar tutar
        CSP = csp   # testler icin

        def _gonder(self, kod, govde, tur="application/json; charset=utf-8"):
            if not isinstance(govde, bytes):
                govde = json.dumps(govde, ensure_ascii=False).encode()
            self.send_response(kod)
            self.send_header("Content-Type", tur)
            self.send_header("Content-Length", str(len(govde)))
            self.send_header("Cache-Control", "no-store")
            self.send_header("X-Content-Type-Options", "nosniff")
            self.send_header("Content-Security-Policy", csp)
            self.end_headers()
            self.wfile.write(govde)

        def do_GET(self):
            if not istek_izinli("GET", self.headers, port):
                return self._gonder(403, {"hata": "izin yok"})
            if self.path in ("/", "/index.html"):
                return self._gonder(200, sayfa, "text/html; charset=utf-8")
            if self.path == "/durum":
                return self._gonder(200, arena.genel())
            self._gonder(404, {"hata": "yok"})

        def do_POST(self):
            if not istek_izinli("POST", self.headers, port) or not hmac.compare_digest(
                    self.headers.get("X-Token", "").encode(), belirtec.encode()):
                return self._gonder(403, {"hata": "izin yok"})
            uzunluk = self.headers.get("Content-Length")
            if uzunluk is None:
                return self._gonder(411, {"hata": "Content-Length gerekli"})
            if not re.fullmatch(r"[0-9]{1,9}", uzunluk):
                return self._gonder(400, {"hata": "gecersiz Content-Length"})
            if int(uzunluk) > GOVDE_SINIRI:
                return self._gonder(413, {"hata": "istek cok buyuk"})
            try:
                govde = json.loads(self.rfile.read(int(uzunluk)) or b"{}")
                if not isinstance(govde, dict):
                    raise ValueError("govde JSON nesnesi olmali")
                if self.path == "/kur":
                    arena.kur(govde)
                    return self._gonder(200, arena.genel())
                if self.path == "/tema":   # ice aktarilan tema: tek dogrulama kaynagi sunucu
                    return self._gonder(200, tema_dogrula(govde))
                if self.path == "/surdur":
                    arena.surdur(govde.get("onay_anahtarlar"))
                    return self._gonder(200, arena.genel())
                if self.path == "/adim":
                    return self._gonder(200, arena.adim(govde.get("adim")))
                if self.path == "/sec":
                    return self._gonder(200, arena.sec(str(govde.get("ad", ""))))
                if self.path == "/modeller":
                    return self._gonder(200, arena.modeller(govde))
                if self.path == "/anahtar":   # yanit yalniz "anahtar var" (karaktersiz)
                    return self._gonder(200, arena.anahtar_koy(govde))
            except AdimUyusmaz as h:
                # 200 + esitle: beklenen bir yaris, hata degil (tarayici konsolu 4xx'i hata diye yazar)
                return self._gonder(200, {"esitle": True, "hata": str(h), "genel": arena.genel()})
            except OnayGerek as h:   # hicbir sey degismedi; 200 + onay: sayfa sorar (konsola 4xx satiri dusmesin)
                return self._gonder(200, {"hata": str(h), "onay": {"anahtarlar": h.anahtarlar, "yarim": h.yarim}})
            except ValueError as h:
                return self._gonder(400, {"hata": arena.gizle(str(h))})
            except KayitHatasi as h:
                return self._gonder(500, {"hata": arena.gizle(str(h))})
            except Exception as h:   # model/ag hatasi: durum ilerlemedi, sayfa yeniden deneyebilir
                return self._gonder(502, {"hata": arena.gizle(f"{type(h).__name__}: {h}")})
            self._gonder(404, {"hata": "yok"})

        def log_message(self, *_):
            pass

    return Isleyici, belirtec


def sunucu_kur(arena, port):
    """Yalniz 127.0.0.1. Her baglanti kendi is parcaciginda (bos soket sunucuyu kilitlemez); adimlar Arena.kilit ile
    yine tek tek islenir."""
    sunucu = ThreadingHTTPServer(("127.0.0.1", port), None)
    sunucu.daemon_threads = True
    sunucu.RequestHandlerClass, sunucu.belirtec = isleyici_kur(arena, sunucu.server_address[1])
    return sunucu


# Terminal metinleri (dil arayuz dili ayarini izler; ayar yoksa tr). Arayuz metinleri index.html T sozlugunde.
TERMINAL = {
    "tr": {"ad": "Kolezyum", "aciklama": "Kolezyum: adaylari munazarayla yaristirip tek kazanan secer.",
           "ayar": "ayar dosyasi (varsayilan: colosseum.json)", "sahte": "butun roller sahte arka ucla (model yuku yok)",
           "surdur": "yarida kalan turnuvayi durum.json'dan hemen surdur", "tarayicisiz": "tarayiciyi acma",
           "onayla": "ayar/durum dosyasindaki anahtar->adres ciftlerini (terminalde gosterilir) bu oturum icin onayla",
           "gorev": "yaristirilacak gorev", "gladyator": "aday sayisi", "port": "yerel sunucu portu",
           "gonderilecek": "Su API anahtarlari su adreslere gonderilecek (ortam degiskeni -> adres):",
           "onaylandi": "  --onayla verildi: bu oturum icin onaylandi.",
           "onay_yok": "  Onay yok: adresleri kontrol edip --onayla ile yeniden calistirin.",
           "onay_ekranda": "  Ilk model cagrisindan once kurulum ekraninda onay istenecek (ya da --onayla).",
           "gecersiz": "uyari: ayar dosyasi gecersiz ({0})", "acik": "Kolezyum: {0}  (durdurmak icin Ctrl+C)"},
    "en": {"ad": "Colosseum", "aciklama": "Colosseum: pits candidates against each other in debate and picks one winner.",
           "ayar": "settings file (default: colosseum.json)", "sahte": "all roles use the fake backend (no model load)",
           "surdur": "resume the unfinished tournament from durum.json right away", "tarayicisiz": "do not open the browser",
           "onayla": "approve the key->address pairs in the settings/state file (shown in the terminal) for this session",
           "gorev": "task to compete on", "gladyator": "number of candidates", "port": "local server port",
           "gonderilecek": "These API keys will be sent to these addresses (environment variable -> address):",
           "onaylandi": "  --onayla given: approved for this session.",
           "onay_yok": "  Not approved: check the addresses and run again with --onayla.",
           "onay_ekranda": "  The setup screen will ask for approval before the first model call (or use --onayla).",
           "gecersiz": "warning: settings file is invalid ({0})", "acik": "Colosseum: {0}  (Ctrl+C to stop)"},
}


def terminal_onayi(arena, uclar, onayla, tarayicisiz, yaz=print, dil="tr"):
    """Dosyadan gelen anahtar->adres ciftlerini terminale yazar. --onayla varsa bu oturum icin onaylar.
    Doner: devam edilebilir mi (tarayicisiz ve onaysizsa hayir: onay verecek ekran yok)."""
    tekil = {(u["base_url"], u["api_key_env"]): u for u in uclar if (u["base_url"], u["api_key_env"]) not in arena.onayli}
    if not tekil:
        return True
    m = TERMINAL.get(dil, TERMINAL["tr"])
    yaz(m["gonderilecek"])
    for u in tekil.values():
        yaz(f"  {u['api_key_env']} -> {u['base_url']}  ({u['ad']})")
    if onayla:
        arena.onayli.update(tekil)
        yaz(m["onaylandi"])
        return True
    if tarayicisiz:
        yaz(m["onay_yok"])
        return False
    yaz(m["onay_ekranda"])
    return True


def ayar_yolu_bul(klasor):
    """Varsayilan ayar dosyasi colosseum.json; yalniz eski ad (arena.json) varsa sessizce yeni ada kopyalanir
    (eski dosya silinmez). Kopyalanamazsa eski dosya okunur."""
    yeni, eski = os.path.join(klasor, "colosseum.json"), os.path.join(klasor, "arena.json")
    if not os.path.exists(yeni) and os.path.exists(eski):
        try:
            shutil.copyfile(eski, yeni)
        except OSError:
            return eski
    return yeni


def main(argv=None):
    on = argparse.ArgumentParser(add_help=False)   # --help de arayuz dilinde: once ayar dosyasindan dil
    on.add_argument("--ayar")
    ayar_yolu = on.parse_known_args(argv)[0].ayar or ayar_yolu_bul(KLASOR)
    ayar = ayar_oku(ayar_yolu)
    dil = ayar.get("dil") if ayar.get("dil") in TERMINAL else "tr"
    m = TERMINAL[dil]
    p = argparse.ArgumentParser(prog="colosseum.py", description=m["aciklama"])
    p.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    p.add_argument("--gorev", help=m["gorev"])
    p.add_argument("--gladyator", type=int, help=m["gladyator"])
    p.add_argument("--port", type=int, help=m["port"])
    p.add_argument("--ayar", help=m["ayar"])
    p.add_argument("--sahte", action="store_true", help=m["sahte"])
    p.add_argument("--surdur", action="store_true", help=m["surdur"])
    p.add_argument("--tarayicisiz", action="store_true", help=m["tarayicisiz"])
    p.add_argument("--onayla", action="store_true", help=m["onayla"])
    a = p.parse_args(argv)
    ayar.update({k: v for k, v in {"gorev": a.gorev, "gladyator": a.gladyator, "port": a.port}.items() if v})
    # --sahte ayri durum dosyasi kullanir: gercek yarim turnuvanin ustune yazmaz, deneme turnuvasi gercekte surdurulmez
    durum_yolu = os.path.join(KLASOR, "durum.sahte.json" if a.sahte else "durum.json")
    arena = Arena(ayar, ayar_yolu, durum_yolu, os.path.join(KLASOR, "cikti"),
                  zorla_sahte=a.sahte)
    uclar, surdur_bekliyor = [], False
    if not a.sahte and os.path.exists(ayar_yolu):   # ilk acilista havuz bos: uyari degil, kurulum ekrani yonlendirir
        try:
            uclar = anahtar_hedefleri(ayar_dogrula({**ayar, "gorev": ayar.get("gorev") or "-"}))
        except ValueError as h:   # gecersiz dosya: kurulum ekrani zaten reddeder, istek gitmez
            print(m["gecersiz"].format(h), file=sys.stderr)
    if a.surdur:
        try:
            arena.surdur()
        except OnayGerek as h:
            uclar, surdur_bekliyor = uclar + h.anahtarlar, True
    if not terminal_onayi(arena, uclar, a.onayla, a.tarayicisiz, dil=dil):
        return 2
    if surdur_bekliyor and a.onayla:
        arena.surdur()
    sunucu = sunucu_kur(arena, int(ayar["port"]))
    adres = f"http://127.0.0.1:{sunucu.server_address[1]}/"
    print(m["acik"].format(adres), flush=True)
    if not a.tarayicisiz:
        threading.Timer(0.5, webbrowser.open, (adres,)).start()
    try:
        sunucu.serve_forever()
    except KeyboardInterrupt:
        pass


if __name__ == "__main__":
    sys.exit(main())
