# GitHub sayfası için hazır metinler

Depo sayfası için tanıtım metinleri.

## "About" açıklaması

**Türkçe:**

> Yapay zekâ modellerinin ürettiği aday çözümleri tek elemeli bir münazara turnuvasında yarıştırır; hakem modeller kör oylar, son kararı siz verirsiniz. Ollama ve OpenAI uyumlu 14 sağlayıcı, tarayıcıda piksel-sanat arena, yalnız Python standart kütüphanesi.

**English:**

> Pits AI-generated candidate solutions against each other in a single-elimination debate tournament; judge models vote blind, you make the final call. Ollama plus 14 OpenAI-compatible providers, a pixel-art arena in the browser, Python standard library only.

## Konu etiketleri (topics)

`llm`, `ai`, `ollama`, `openai-compatible`, `llm-as-a-judge`, `prompt-engineering`, `tournament`, `debate`, `python`, `no-dependencies`, `pixel-art`, `local-first`

## v0.1.0 sürüm notu

**Başlık:** Kolezyum (Colosseum) 0.1.0

İlk herkese açık sürüm.

Kolezyum, bir görev için yapay zekâ modellerinin ürettiği aday çözümleri tek elemeli bir münazara turnuvasında yarıştırır: adaylar konuşur, konsüller (hakem modeller) kapalı zarfla görüş yazıp oy verir, son kararı siz verirsiniz. Tarayıcıda çalışan yerel bir arayüzü vardır; kurulacak paket yoktur.

- Kurulum: Python 3.10+, `python colosseum.py` (önce denemek için `python colosseum.py --sahte`).
- Modeller: yerel Ollama ve OpenAI uyumlu her uç; 14 hazır sağlayıcı, fiyat etiketleri.
- Güvenlik: yalnız `127.0.0.1`; ekrana girilen anahtar yalnız bellekte; ayar dosyasındaki anahtar→adres çiftleri onaysız kullanılmaz; çözümler çalıştırılmaz.
- Türkçe ve İngilizce arayüz.

Ayrıntılı değişiklik listesi: `CHANGELOG.md`. Bilinen sınırlar: README'deki "Bilinen sınırlar" bölümü.

Bu sürümün kodunun, testlerinin ve belgelerinin büyük bölümü bir yapay zekâ kodlama asistanıyla (Claude Code), proje sahibinin yönlendirmesi ve denetimiyle yazıldı (README'de "Yapay zekâ ile yapıldı" bölümüne bakın).

---

**Title:** Colosseum 0.1.0

First public release.

Colosseum pits AI-generated candidate solutions to one task against each other in a single-elimination debate tournament: candidates argue, consuls (judge models) write sealed views and vote, and you make the final call. It has a local browser interface; nothing to install.

- Setup: Python 3.10+, `python colosseum.py` (to try it first: `python colosseum.py --sahte`).
- Models: local Ollama and any OpenAI-compatible endpoint; 14 presets, price labels.
- Security: binds to `127.0.0.1` only; a key pasted on screen stays in memory; key→address pairs from a settings file are not used without approval; solutions are never executed.
- Turkish and English interface.

Full list of changes: `CHANGELOG.md`. Known limits: the "Known limits" section of the README.

Most of this release's code, tests and documentation were written with an AI coding assistant (Claude Code), under the owner's direction and review (see "Built with AI" in the README).
