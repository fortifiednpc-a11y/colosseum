# Değişiklik günlüğü

Bu dosya [Keep a Changelog](https://keepachangelog.com/tr-TR/1.1.0/) biçimini, sürüm numaraları [Anlamsal Sürümleme](https://semver.org/lang/tr/)'yi izler.

## [0.1.0] - 2026-12-10

İlk herkese açık sürüm.

### Eklendi

- Bir görev için birçok aday çözümü tek elemeli bir münazara turnuvasında yarıştırma: adaylar konuşur, hakemler (konsüller) görüş yazıp oy verir, son kararı siz verirsiniz. Seçilen çözüm `cikti/` klasörüne kaydedilir.
- Tarayıcıda çalışan yerel arayüz: dört adımlı kurulum (Görev, Modeller, Roller, Görünüm) ve turnuvanın canlı oynadığı 320×180 piksel-sanat sahnesi.
- Yerel modeller (Ollama; kurulu modeller kendiliğinden listelenir) ve OpenAI uyumlu her API. 14 hazır sağlayıcı, model listesi, fiyat etiketi ve "yalnız ücretsiz katmanı olanlar" süzgeci.
- Hakemler için iki kip: bağımsız (kapalı zarf, varsayılan) ve sıralı. A/B sırası her maçta karıştırılır.
- Konsüllerin hepsi aynı modeli kullanıyorsa "pratikte tek hakem" uyarısı.
- Kilitli adım: her adım diske yazılır; yarım kalan turnuva sürdürülebilir.
- Tema: dört hazır sahne, özel renkler, sahne düzenleyici, rol adları, tema dışa/içe aktarma, açık/koyu arayüz.
- Türkçe ve İngilizce arayüz.
- `--sahte` deneme kipi: model çağrısı ve ağ isteği yok; gerçek ayarlara ve yarım turnuvaya dokunmaz.
- Kurulum ekranında model bekleme süresi (`zaman_asimi`).
- `--version` bayrağı.
- Yalnızca Python standart kütüphanesi; kurulacak paket yok.

### Güvenlik

- Sunucu yalnız `127.0.0.1` üzerinde dinler; her istekte `Host`, durum değiştiren isteklerde `Origin` ve oturuma özel `X-Token` denetlenir.
- Ekrandan girilen API anahtarı yalnız bellekte tutulur; hiçbir dosyaya, günlüğe, hata iletisine ya da yanıta yazılmaz.
- Ayar ya da durum dosyasından gelen anahtar→adres çiftleri, bu oturumda onaylanmadan kullanılmaz.
- Anahtarlı uçlar uzak adrese yalnız `https://` ile bağlanır; yönlendirmeler izlenmez.
- Model çıktısı sayfaya yalnız metin olarak basılır; sayfa katı bir Content-Security-Policy ile sunulur.
- Çözümler hiçbir zaman çalıştırılmaz.

### Bilinen sınırlar

- Aynı modeli kullanan hakemler çoğunlukla oybirliğiyle karar verir; bağımsız oy için farklı modeller gerekir.
- Hakemlerde sıralama etkisi tamamen ortadan kalkmaz; yargı gürültülüdür. Sonuç bir karar desteğidir.
- İstem enjeksiyonuna karşı koruma kısmidir; ikna edici bir çözüm metni hakemi etkileyebilir.
- Kenarda her yanda en çok 10 aday çizilir, fazlası "+N" olarak yazılır.
- Tarayıcı sekmesi kapanırsa turnuva durur (arka planda toplu model çağrısı yapılmaz).
- `zaman_asimi` arka uç başına değil, tek bir genel değerdir.
- Anthropic'e özel istemci ve akışla (stream) kelime kelime konuşma yok.
