# Kolezyum (Colosseum)

**Türkçe** | [English](README.en.md)

![Kolezyum: piksel-sanat arenada iki aday münazara ediyor, konsüller locada](docs/kapak.png)

Kolezyum, bir görev için yapay zekâ modellerinin ürettiği aday çözümleri tek elemeli bir münazara turnuvasında yarıştıran, hakem modellere oylatan ve son kararı size bırakan yerel bir araçtır.

## Hızlı başlangıç

Python 3.10+ yeterlidir; kurulacak paket yoktur. Depoyu indirin (`git clone https://github.com/fortifiednpc-a11y/colosseum` ya da ZIP), klasöre girin ve:

```bash
python colosseum.py --sahte    # 1) model olmadan, deneme verisiyle arayüzü görün
ollama pull qwen3:1.7b         # 2) yerel bir model indirin (Ollama kuruluysa; ya da bir API anahtarı kullanın)
python colosseum.py            # 3) gerçek turnuva: tarayıcıda kurulum ekranı açılır
```

![Kurulum ekranı: görev yazılır, modeller seçilir, sahne seçilir, kolezyum açılır](docs/giris.gif)

Kurulum dört adımdır (Görev, Modeller, Roller, Görünüm). "Kolezyumu aç" deyince tören başlar ve turnuva tarayıcıda canlı oynar.

## Neler yapabilir

**Hangi işlerde kullanılır.** Çıktısı metin olan ve "birçok seçenekten en iyisini seçmek" gereken her işte: bir ürün için sistem istemi (prompt) ya da kişilik metni seçmek, kısa bir kod çözümünü (fonksiyon, sorgu, düzenli ifade) yarıştırmak, bir ürüne/kafeye/projeye ad bulmak, slogan ya da kısa metin taslağı, bir sorun için strateji önerileri. Aday sayısı 2 ile 128 arasıdır; "100 fikir üret, birini seç" türü işler için tasarlandı. Kod çözümleri yalnız metin olarak yargılanır, hiçbir zaman çalıştırılmaz.

**Turnuva biçimi.** Her aday (gladyatör) önce modelden kendi çözümünü ve yaklaşımını alır; adını model verir, yerel üreteç üretir ya da siz yazarsınız. Tek elemeli ağaçta ikişer eşleşirler; aday sayısı 2'nin kuvveti değilse bazıları ilk turu "bay" geçer. Kura tohumla çekilir ve durum dosyasında saklanır. Puan ya da Elo yoktur.

**Münazaralı düellolar.** Eşleşen iki aday sırayla konuşur (söz sayısı 2-12, ayarlanabilir): her söz kendi çözümünü savunur ya da rakibini eleştirir. Sahnede konuşan silahıyla saldırır, rakibi kalkanıyla savunur; silaha göre hareket değişir (kılıç, mızrak, üç dişli çatal, balta, asa, topuz).

![Düello: iki gladyatör konuşuyor, konsüller görüş ve oy veriyor, kaybeden kenara çekiliyor](docs/dovus.gif)

**Konsül kurulu ve kör oylama.** 1, 3 ya da 5 hakem (konsül) vardır. Varsayılan "bağımsız" kipte her konsül görüşünü ötekileri görmeden yazar (kapalı zarf); sonra zarflar açılır ve herkes bütün görüşleri görerek oy verir. "Sıralı" kipte her konsül öncekilerin görüşünü görür. Oylarda adaylar A/B diye sunulur ve hangisinin A olduğu her maçta karıştırılır (sıralama etkisine karşı). Çoğunluk kazanır; eşitlikte başkonsül belirler. Bütün konsüller aynı modeli kullanıyorsa ekranda "pratikte tek hakem" uyarısı çıkar.

**İmparatorun son sözü.** Final bitince şampiyon seçili gelir, ama son karar sizindir: herhangi bir adayın çözümünü seçip `cikti/` klasörüne Markdown olarak kaydedebilir ya da panoya kopyalayabilirsiniz.

![Son söz ekranı: şampiyonun çözümü, kaydet ve kopyala düğmeleri](docs/son_soz.png)

**Karışık model havuzu.** Yerel Ollama modelleri (kurulu modeller kendiliğinden listelenir) ile bulut modelleri aynı turnuvada kullanılabilir. 14 hazır sağlayıcı vardır (OpenAI, OpenRouter, Groq, Google AI Studio/Gemini, Anthropic, Cerebras, DeepInfra, DeepSeek, Fireworks AI, Hugging Face, Mistral, Moonshot, Together AI, xAI) ve OpenAI uyumlu her adres "Özel adres" ile eklenebilir. Model listesi sunucu tarafında çekilir; her modelde "Ücretsiz (yerel)", "Ücretsiz", "Ücretsiz katman (sınırlı)" (tahmini), "Ücretli" (OpenRouter'da 1M token fiyatıyla) ya da "Bilinmiyor" etiketi ve süzgeci vardır. Gladyatörlere birden çok model verilebilir (sırayla dağıtılır); her model için sıcaklık, en çok token ve düşünme düzeyi ayrı ayarlanır.

![Sağlayıcı kartları: anahtar alma ve fiyat bağlantıları, ücretsiz katman süzgeci](docs/saglayicilar.png)

**Kaldığı yerden devam.** Her adım diske yazılır. Tarayıcı kapanırsa ya da model hata verirse turnuva tutarlı kalır: sunucu çalışıyorsa sayfayı yeniden açmak yeter, kaldığı yerden sürer; sunucu yeniden başlatıldıysa kurulum ekranındaki "Yarım turnuvayı sürdür" (ya da `--surdur`) aynı kurayla devam eder. Hata veren adım "Tekrar dene" ile yeniden istenir.

**Görünüm.** Dört hazır sahne (Kolezyum, Buz, Gece-neon, Orman) ve "Özel" sahne; sahne düzenleyicide her öğe sürüklenir, eklenir, silinir, yeniden renklendirilir. Gladyatörlerin silahı, gövdesi ve renkleri; konsüllerin cüppesi ve aksesuarı; imparatorun adı, unvanı ve tacı ayarlanır. Rol adları (Gladyatör, Konsül, İmparator) değiştirilebilir ve model istemlerine de girer. Tema dışa/içe aktarılır. Arayüz açık/koyu temayı izler, elle de değişir. Animasyon hızı x1, x3 ya da "Atla".

| Sahne düzenleyici | Açık tema |
|---|---|
| ![Sahne düzenleyici: öğeler sürüklenir, palet, renk](docs/duzenleyici.png) | ![Açık tema, Buz sahnesi önizlemesi](docs/acik_tema.png) |

**Dil.** Arayüz, model istemleri ve komut satırı yardımı Türkçe ya da İngilizce.

**Deneme kipi.** `--sahte` ile bütün roller deterministik sahte bir arka uçla çalışır: model çağrısı ve ağ isteği yoktur, gerçek ayarlarınıza ve yarım turnuvanıza dokunulmaz.

**Güvenlik modeli.** Sunucu yalnız `127.0.0.1`'de dinler; Host, Origin ve oturum belirteci denetlenir. Ekrana yapıştırılan API anahtarı yalnız bellekte tutulur, hiçbir dosyaya ya da yanıta yazılmaz. Ayar dosyasından gelen anahtar→adres çiftleri onaysız kullanılmaz. Ayrıntı ve korumadıkları: [Güvenlik](#güvenlik).

**Sıfır bağımlılık.** Yalnız Python standart kütüphanesi ve tek bir HTML dosyası; dış CDN, yazı tipi ya da paket yok.

## Nasıl çalışır (kısaca)

```mermaid
flowchart LR
    G[Görev + ölçüt] --> A[Her aday çözüm yazar]
    A --> E[Tek elemeli eşleşme]
    E --> M[Münazara: sırayla söz]
    M --> Z[Konsüller kapalı zarfla görüş yazar]
    Z --> O[Zarflar açılır, A/B oylaması]
    O -->|kazanan üst tura| E
    O -->|final bitti| I[İmparator: son karar, kaydet]
```

![Tören: imparator ve konsüller adlarıyla yerini alır, gladyatörler sahneye çıkar](docs/toren.gif)

Ayrıntılı akış aşağıdaki [Ayrıntılı işleyiş](#ayrıntılı-işleyiş) bölümünde.

## Örnek senaryolar

**1. Bir ürün için sistem istemi seçmek (yerel, ücretsiz).** `python colosseum.py` → Görev: "Bir dil öğrenme uygulaması için kısa, sıcak ve net bir sistem istemi yaz." Ölçüt: "Netlik, ton, kısalık." Modeller adımında Ollama'dan iki üç küçük model seçin; Roller adımında gladyatörlere bir modeli, üç konsüle farklı modelleri verin; 8 aday, 4 söz. Ekranda önce sekiz adayın adı ve yaklaşımı akar, sonra yedi düello oynanır; anlatı panelinde her söz, her görüş ve "Konsül Cato → aday" oyları görünür. Final sonunda "Son söz" panelinde şampiyonun istemini kaydedersiniz.

**2. Kısa bir kod çözümünü yarıştırmak.** Görev: "Bir listedeki yinelenenleri sırayı koruyarak silen Python fonksiyonu yaz." Ölçüt: "Doğruluk, okunabilirlik, karmaşıklık." Konsüller kodu çalıştırmaz, metin olarak değerlendirir; görüşlerde O(n²), bellek, okunabilirlik gibi somut gerekçeler görülebilir. Kazanan kodu kendiniz test edin.

**3. Yerel adaylar, bulut hakemler.** Gladyatörler yerel Ollama modelinden (ücretsiz, çok çağrı), konsüller ise ücretsiz katmanı olan bir bulut sağlayıcıdan (ör. Groq ya da Gemini) gelir. "+ Arka uç ekle" → "API anahtarı" → sağlayıcı kartı → anahtarı yapıştırın (yalnız bu oturum) ya da ortam değişkeninin adını yazın. Ortam değişkenli anahtarda ilk kullanımda "şu anahtar şu adrese gönderilecek" onayı sorulur. Ücretli bir model seçerseniz turnuvanın yaklaşık kaç çağrı yapacağı gösterilir.

## SSS

**Kaç model çağrısı yapar?** n aday, s söz ve k konsülle yaklaşık `n + (n − 1) × (s + 2k)`. 8 aday, 4 söz, 3 konsül: 78 çağrı.

**İnternet gerekir mi?** Yalnız bulut sağlayıcı kullanırsanız. Ollama ile tamamen yerelde çalışır; `--sahte` hiç ağ kullanmaz.

**Anahtarım nereye yazılır?** Ekrana yapıştırılan anahtar hiçbir yere yazılmaz, Kolezyum kapanınca unutulur. Kalıcı istiyorsanız ortam değişkenine koyun; ayar dosyasında yalnız değişkenin adı durur.

**Çözümler çalıştırılıyor mu?** Hayır. Kod görevlerinde de yalnız metin olarak yargılanır.

**Sonuç güvenilir mi?** Bir karar desteğidir. Aynı modelden gelen hakemler çoğunlukla oybirliği yapar; ikna edici bir çözüm metni hakemi etkileyebilir. Bkz. [Bilinen sınırlar](#bilinen-sınırlar-ve-gözlemler).

**Tarayıcıyı kapatırsam?** Turnuva o adımda bekler. Sunucu hâlâ çalışıyorsa sayfayı yeniden açınca kaldığı yerden sürer. Sunucuyu da kapattıysanız yeniden başlatınca kurulum ekranında "Yarım turnuvayı sürdür" çıkar (ya da `--surdur`).

## Yapay zekâ ile yapıldı

Bu projenin kodunun, testlerinin ve belgelerinin büyük bölümü bir yapay zekâ kodlama asistanıyla (Claude Code / Anthropic Claude), proje sahibinin yönlendirmesi ve denetimiyle yazıldı. Tasarım fikri, kurallar ve ürün kararları proje sahibine aittir.

Yapay zekâ çıktısı insan tarafından satır satır denetlenmemiş olabilir; hata bulursanız lütfen bildirin. Yapılan doğrulamaların hepsini de yapay zekâ asistanı yaptı: otomatik testler (`testler/`, ağsız; turnuva durum makinesi, ayar/tema doğrulama, anahtar saklama ve sızıntı kuralları, istek denetimi, HTTP istemcisi sahte sunucuyla), arayüzün tarayıcıda deneme kipinde (tarayıcı otomasyonuyla) denenmesi, küçük yerel modellerle (Ollama) gerçek bir turnuva ve sunucu uçlarıyla sayfanın DOM'a yazma yollarının bir kod okumasıyla gözden geçirilmesi. Testler GitHub Actions'ta Windows, Linux (Ubuntu) ve macOS üzerinde, Python 3.10 ve en yeni kararlı sürümle koşuyor ve geçiyor. Gerçek bir bulut sağlayıcıyla uçtan uca turnuva doğrulanmadı. Bağımsız bir güvenlik denetimi yapılmadı. Testlerin kapsamadığı yerler: arayüz kodu (yalnız metin denetimleri var), gerçek bulut sağlayıcılarla uçtan uca çalışma. Bilinen zayıflıklar için [Bilinen sınırlar](#bilinen-sınırlar-ve-gözlemler).

## Ayrıntılı işleyiş

| Kurulum | Tören |
|---|---|
| ![Kurulum: model havuzu ve seçilen modeller](docs/kurulum.png) | ![Tören: gladyatörler sahneye çıkıyor](docs/toren.png) |
| **Düello** | **Şampiyon** |
| ![Düello anı: konuşan gladyatör saldırıyor, rakibi savunuyor](docs/arena.png) | ![Şampiyon ortada, elenenler sol kenarda](docs/sampiyon.png) |

![Kalabalık turnuva: 30 aday, kenarda elenenler ve bekleyenler ("+N")](docs/kalabalik.png)

Turnuvada üç tür rol vardır. Varsayılan adlar Latince/Roma temalıdır, ama hepsi kurulum ekranından ya da ayar dosyasından değiştirilebilir:

- **İmparator (Marcus):** Turnuvanın sahibidir. Final bittiğinde şampiyonu seçer; seçilen çözüm `cikti/` klasörüne kaydedilebilir.
- **Konsül (Cato, Cicero, Brutus vb.):** Hakemlerdir. Her düellodan sonra oy verir. Konsül sayısı 1, 3 veya 5 olabilir; listedeki sıra oturma ve konuşma sırasıdır.
- **Gladyatör:** Adaylardır. Aday sayısı 2 ile 128 arasında seçilebilir.

### Bir düellonun akışı

1. İki gladyatör eşleşir. İlk sözü, eşleşmede önce yazılan aday alır.
2. Adaylar `soz_sayisi` kadar söz sırayla konuşur (a, b, a, b...). Her söz kendi çözümünü savunur ya da diğerini eleştirir.
3. Her konsül kısa bir görüş bildirir. Varsayılan `kurul: bagimsiz` kipinde görüşler kapalı zarfla yazılır: her konsül yalnız görevi, ölçütü, iki çözümü ve münazarayı görür, öteki konsüllerin görüşünü görmez. `sirali` kipinde her konsül öncekilerin görüşünü görerek yazar. Sahnede konsüller iki kipte de tek tek konuşur.
4. Bütün görüşler açılır ve her konsül sırayla, bütün görüşleri görerek oy verir. Oylar A/B etiketiyle sunulur; konsüle hangi adayın A, hangisinin B olduğu maç başına karıştırılmış bir sırayla gösterilir.
5. Çoğunluk kazanır. Oylar eşitse konsül sırasında ilk geçerli oyu veren (başkonsül) belirler. Hiç geçerli oy yoksa eşleşmede önce yazılan aday kazanır.

### Tek eleme ve "kimse ölmez"

Turnuva tek elemelidir; puan ya da Elo yoktur. Kaybeden aday ekrandan düşmez: kalkar ve sol kenardaki "elenenler" alanına çekilir. Kazanan aday sağ kenarda sıradaki maçını bekler. İlk turun eşleşmeleri `durum.json` içindeki `tohum` değeriyle çekilir; aynı durum dosyasından sürdürülen turnuva aynı kurayı kullanır.

### Kilitli adım

Arayüz her seferinde tek bir adımı ister. Sunucu bu adımı (en çok bir model çağrısı) hesaplar, `durum.json` dosyasına yazar ve ancak yazım başarılı olursa bellekteki durumu değiştirir. Animasyon bitmeden yeni adım istenmez. Bu yüzden arka planda toplu model çağrısı yapılmaz; tarayıcı sekmesi kapanırsa turnuva o noktada durur. Yarıda kesilen tek bir adım kaybolur, ama durum tutarlı kalır ve "Yarım turnuvayı sürdür" ile devam edilebilir.

## Kurulum ve çalıştırma

Gereksinim: Python 3.10 veya üzeri. Yalnızca standart kütüphane kullanılır; `pip install` gerekmez. Modern bir tarayıcı gerekir.

```bash
python colosseum.py
```

Tarayıcıda `http://127.0.0.1:8642/` açılır ve kurulum ekranı gelir. Kurulum dört adımdır: Görev, Modeller, Roller, Görünüm. "Kolezyumu aç" düğmesine basınca ayarlar `colosseum.json` dosyasına yazılır ve turnuva başlar.

Önce arayüzü model olmadan denemek için:

```bash
python colosseum.py --sahte
```

Bu modda bütün roller sahte (deterministik) bir arka uçla çalışır; hiçbir model çağrısı ve ağ isteği yapılmaz. Model listesi yerine uydurma bir deneme listesi gelir ve başlıkta "Deneme kipi" rozeti görünür. "Sahte" arka uç kurulum ekranında seçenek olarak yoktur; yalnız bu bayrakla (ve testlerde) kullanılır. Deneme kipi `colosseum.json`'a yazmaz ve turnuvayı ayrı bir dosyada (`durum.sahte.json`) tutar; gerçek ayarlarınız ve yarım turnuvanız etkilenmez.

### Ollama ile yerel kullanım

Ollama'yı kurup bir model indirin (örneğin `ollama pull qwen3:8b`). Kurulum ekranının "Modeller" adımında "+ Arka uç ekle" deyip "Yerel (Ollama)" seçin. Kolezyum, Ollama'da kurulu modellerin listesini kendisi çeker (adres varsayılan `http://127.0.0.1:11434`, değiştirilebilir); model adını elle yazmazsınız, listeden tıklayarak seçersiniz. Ollama çalışmıyorsa anlaşılır bir hata ve "Yeniden dene" düğmesi görünür.

Listeden seçilen Ollama modelleri düşünme `kapalı (hızlı)` (`dusunme: none`) ile gelir; düşünen modellerde bu çok daha hızlıdır. Düşünme istenirse seçili modelin satırındaki "Düşünme" seçeneğinden açılır; ayrıntı aşağıdaki "Bilinen sınırlar" bölümünde. API modellerinde varsayılan `model varsayılanı`dır (alan gönderilmez).

### OpenAI uyumlu uç nokta ile kullanım

"+ Arka uç ekle" deyip "API anahtarı" seçin. Hazır adreslerden birini ya da "Özel" ile kendi OpenAI uyumlu adresinizi seçin. Hazır seçenekler (adresler 2026-12-10'da resmî belgelerden doğrulandı; hepsinde model listesi kendiliğinden gelir, her API bağlantısında elle model ekleme de vardır):

| Sağlayıcı | base_url |
|---|---|
| OpenAI | `https://api.openai.com/v1` |
| OpenRouter | `https://openrouter.ai/api/v1` |
| Groq | `https://api.groq.com/openai/v1` |
| Google AI Studio (Gemini) | `https://generativelanguage.googleapis.com/v1beta/openai` |
| Anthropic (Claude) | `https://api.anthropic.com/v1` |
| Cerebras | `https://api.cerebras.ai/v1` |
| DeepInfra | `https://api.deepinfra.com/v1/openai` |
| DeepSeek | `https://api.deepseek.com` |
| Fireworks AI | `https://api.fireworks.ai/inference/v1` |
| Hugging Face (Inference Providers) | `https://router.huggingface.co/v1` |
| Mistral | `https://api.mistral.ai/v1` |
| Moonshot (Kimi) | `https://api.moonshot.ai/v1` |
| Together AI | `https://api.together.ai/v1` |
| xAI (Grok) | `https://api.x.ai/v1` |

Sağlayıcı listesi aranabilir, "yalnız ücretsiz katmanı olanlar" ile süzülebilir; sık kullanılanlar (OpenAI, OpenRouter, Groq, Gemini, Anthropic) başta, "Özel adres" sonda. Anthropic'in OpenAI uyumlu ucu yeni Claude modellerinde 1'den küçük sıcaklığı reddeder; o modellerde sıcaklığı 1 yapın.

"API anahtarı" seçilince hazır sağlayıcılar kart olarak gelir: her kartta kısa bir ücretsiz katman notu (tahmini), "Anahtar al" (anahtar oluşturma sayfası) ve "Fiyat / limitler" (resmî fiyat ya da limit sayfası) bağlantıları vardır; ikisi yeni sekmede açılır ve eklenmiş bağlantının başlığında da görünür. Ücretsiz katmanların varlığı ve sınırları sağlayıcıya ve hesabınıza bağlıdır.

#### Ücretsiz katmanı olan sağlayıcılar

| Sağlayıcı | Anahtar sayfası | Not |
|---|---|---|
| Groq | https://console.groq.com/keys | Ücretsiz plan var, sınırları düşük; hangi modellerin dahil olduğu hesabın limit sayfasında görünür. |
| Google AI Studio (Gemini) | https://aistudio.google.com/apikey | Birçok Gemini modeli ücretsiz katmanda; bazıları (ör. pro-preview, görsel modelleri) yalnız ücretli. |
| OpenRouter | https://openrouter.ai/keys | Bazı modeller ücretsiz (`:free` ya da fiyatı 0); Kolezyum bunu listeden kesin okur. |

Resmî sayfalardan 2026-11-17'de doğrulandı. Cerebras'ta kalıcı ücretsiz katman yok (deneme kredisi var); Mistral'in ücretsiz katmanı resmî belgede doğrulanamadı. Anahtarın gideceği adres, anahtar alanının hemen altında yazar. Anahtar için iki yol vardır:

- **Buraya yapıştır (yalnız bu oturum):** Anahtar yalnızca Kolezyum sunucusunun belleğinde tutulur; `colosseum.json`, `durum.json`, yedekler, günlük, hata mesajları ve sunucunun hiçbir yanıtına yazılmaz (ekranda yalnızca "anahtar var" görünür; anahtarın hiçbir karakteri gösterilmez). Kolezyum kapanınca unutulur.
- **Ortam değişkeni adı (kalıcı):** Anahtar bilgisayarınızdaki bir ortam değişkeninde durur, ayar dosyasında yalnızca değişkenin adı bulunur (`api_key_env`):

```bash
export OPENAI_API_KEY="..."        # Linux / macOS
$env:OPENAI_API_KEY = "..."        # Windows PowerShell
```

"Modelleri getir" deyince o anahtarın kullanabildiği modeller, sunucu tarafında OpenAI uyumlu `/models` ucundan çekilir. Anahtarlı uçlar uzak adrese yalnızca `https://` ile bağlanır. Ortam değişkenli anahtar ilk kullanımda bir onay ister (aşağıdaki güvenlik bölümüne bakın).

Örnek ayar dosyası için `colosseum.ornek.json` dosyasını `colosseum.json` olarak kopyalayıp düzenleyebilirsiniz. Eski sürümlerin ayar dosyaları (`arena.json` ya da eski biçimli `colosseum.json`) açılışta kendiliğinden yeni biçime taşınır; eski dosya silinmez.

### Komut satırı bayrakları

| Bayrak | Anlamı |
|---|---|
| `--gorev "..."` | Görevi komut satırından verir |
| `--gladyator N` | Aday sayısı |
| `--port P` | Yerel sunucu portu (varsayılan 8642) |
| `--ayar dosya.json` | Ayar dosyası (varsayılan `colosseum.json`) |
| `--sahte` | Bütün roller sahte arka uçla çalışır |
| `--surdur` | Yarım kalan turnuvaya doğrudan döner (`durum.json`'dan) |
| `--tarayicisiz` | Tarayıcıyı açmaz; anahtar onayı terminalden istenir |
| `--onayla` | Ayar/durum dosyasındaki anahtar→adres çiftlerini bu oturum için onaylar |
| `--version` | Sürümü yazar |

`--help` aynı bilgiyi özetler.

## Özelleştirme

### Kurulum ekranındaki ayarlar

- **Görev:** Yarıştırılacak görev (1-20000 karakter).
- **Ölçüt:** Hakemlerin neye göre yargılayacağı (isteğe bağlı; adaylar da görür).
- **Sayılar:** Aday sayısı, söz sayısı ve model bekleme süresi (`zaman_asimi`, tek model çağrısı için 10-3600 saniye).
- **Model havuzu:** Solda eklenen her arka uç (yerel Ollama ve her API) bir sekmedir; sağda o sekmenin kullanabildiği modellerin tablosu durur (uzun listede arama kutusu). Kullanmak istediğiniz modellere tıklayın: seçilen satır yeşil olur ve bir onay işareti alır. Seçilen modeller havuzu oluşturur ve `colosseum.json`'a kaydedilir (anahtar hariç).
- **Fiyat etiketi:** Model tablosunda her modelin "Fiyat" sütunu ve üstünde "Hepsi / Ücretsiz / Ücretli" süzgeci vardır. Ollama modelleri "Ücretsiz (yerel)"; OpenRouter modelleri listenin kendi fiyat alanlarından kesin olarak (ücretliyse 1M token başına istem/tamamlama fiyatıyla) etiketlenir. Fiyat vermeyen hazır sağlayıcılarda etiket, sağlayıcının yayınladığı plana göre elle tutulan bir tablodan gelir ve "tahmini" diye işaretlenir; hesabınızın planına bağlıdır. Özel adreslerde "Bilinmiyor" yazar. Ücretli bir model seçilince turnuvanın yaklaşık kaç çağrı yapacağı gösterilir (engellenmez).
- **Seçilen modeller:** Modeller ve Roller adımlarında, sağda önizlemenin altında bütün bağlantılardan seçilen modeller bir arada listelenir (bağlantı, fiyat etiketi, "Çıkar" düğmesi).
- **Roller:** Gladyatörler ve konsüller arka uç değil model seçer; listelerde yalnızca havuzdaki modeller görünür, arka uç seçilen modelden kendiliğinden belirlenir. Gladyatörler için birden çok model seçilirse adaylara sırayla dağıtılır. Havuz boşken kurulum önce model seçmeye yönlendirir.
- **Düşünme, sıcaklık, en çok token:** Havuzdaki her model için ayrı, seçili satırda. Düşünme seçenekleri `model varsayılanı`, `kapalı (hızlı)`, `az`, `orta`, `çok`; OpenAI uyumlu `reasoning_effort` olarak gönderilir. Ollama modellerinde `kapalı (hızlı)`, API modellerinde `model varsayılanı` seçili gelir.
- **Görüşler (`kurul`):** `bagimsiz` (varsayılan; kapalı zarf, oylamadan önce hepsi açılır) ya da `sirali` (her konsül öncekilerin görüşünü görür). Bu alanı olmayan eski bir `durum.json` sürdürülürse eski davranışla (`sirali`) devam eder.

Ayar dosyasında daha fazlası vardır: `dil` (tr/en), `hiz` (0 atla, 1, 3), `ad_kaynagi` (`model`, `uret`, `elle`) ve `gladyator_adlari`. `ad_kaynagi` değeri `elle` ise eksik adlar yerel üreteçle tamamlanır.

Havuzdaki her model için `max_tokens` (16-200000, varsayılan 4096) ve `sicaklik` (0-2) ayarlanabilir. Ayar dosyasında bağlantılar `baglantilar`, seçilen modeller `arka_uclar` alanındadır.

### Sahneler ve görünüm

Tema ayar dosyasında `tema` nesnesi olarak tutulur ve kurulum ekranındaki "Önizleme" alanında canlı görülür. Sahne 320×180 piksellik bir piksel-sanat tuvalidir; münazarada konuşan gladyatör silahıyla saldırır, rakibi konuşmadan kalkanla savunur (azaltılmış hareket tercihinde hareketler sadeleşir).

- `sahne`: `koloseum`, `buz`, `neon`, `orman`, `ozel`. Hazır bir sahne seçmek o sahnenin renklerini ve yerleşimini uygular; "Özel" renkleri değiştirmez.
- `seyirci`: `yok`, `az`, `cok`
- `renk`: `zemin`, `tribun`, `duvar`, `sancak`, `altin` (`#rrggbb`)
- `imparator`: `ad`, `unvan`, `pelerin`, `tac_rengi`, `tac` (`tac`, `defne`, `migfer`, `yok`), `loca`
- `konsuller[]`: her konsül için `cuppe` rengi ve `aksesuar` (`defne`, `baslik`, `yok`)
- `gladyatorler[]`: her gladyatör için `zirh`, `tuy`, `ten`, `kalkan`, `silah` (`kilic`, `mizrak`, `yaba`, `balta`, `asa`, `topuz`), `govde` (`ince`, `iri`, `kisa`). Boş alanlar addan türetilir.

### Sahne düzenleyici

"Özel" sahnede "Sahneyi düzenle" düğmesi önizlemeyi tam genişlikte bir düzenleyiciye büyütür. Sahnedeki her öğe (imparator ve hakem locaları, sancaklar, seyirci blokları, kapı, süs öğeleri, gladyatör başlangıç noktaları, bekleme kenarları) sürüklenerek ya da seçilip ok tuşlarıyla taşınabilir. Paletten öteki sahnelerin öğeleri (sütun, meşale, buz sarkıtı, neon tabela, ağaç ve diğerleri) eklenebilir; öğeler silinebilir, öne ya da arkaya alınabilir, rengi değiştirilebilir; "Geri al" ve "Sıfırla" vardır. Konum belirten öğeler (localar, kapı, başlangıç ve bekleme noktaları) silinemez, yalnızca taşınır. Bir öğe dövüş alanının üstüne binerse uyarı görünür ama engellenmez.

Sonuç temanın içinde `duzen` olarak saklanır (`{"ogeler": [{"tur", "x", "y", "renk"}]}`) ve tema dışa/içe aktarmayla taşınır. İçe aktarılan düzen sunucuda doğrulanır: yalnızca bilinen öğe türleri, tuval içinde tamsayı konumlar, en çok 80 öğe ve `#rrggbb` renkler kabul edilir.

### Açık ve koyu görünüm

Arayüz (sahne dışındaki her şey) sistemin açık/koyu tercihini izler; sağ üstteki "Koyu tema" düğmesiyle elle değiştirilebilir ve seçim tarayıcıda hatırlanır. Sahne kendi temasının renklerini kullanır, bu tercihten etkilenmez; sahne renkleri de arayüzün renklerini değiştirmez.

### Rol adları

`tema.roller` içindeki `gladyator`, `gladyatorler`, `konsul`, `konsuller`, `imparator` alanları arayüzde ve model istemlerinde kullanılan adları belirler. Görev dili `dil` ile seçilir.

### Tema dışa ve içe aktarma

"Temayı dışa aktar" düğmesi temayı bir dosyaya verir; "Temayı içe aktar" düğmesi bir tema dosyasını yükler. İçe aktarılan tema sunucuda da doğrulanır.

## Güvenlik

Ayrıntılı model için `NOTLAR.md` dosyasına bakın. Kısaca:

**Neye karşı korur**

- **Başka web siteleri ve tarayıcı sekmeleri:** Sunucu yalnızca `127.0.0.1` üzerinde dinler. Her istekte `Host` yerel olmalı; durum değiştiren her POST'ta `Origin` aynı yerel köken olmalı ve `X-Token` belirteci bulunmalıdır. Belirteç her açılışta rastgele üretilir ve sayfaya gömülür.
- **Ekrandan girilen API anahtarı:** Yalnızca sunucunun belleğinde, yazıldığı bağlantının adresine bağlı tutulur; hiçbir dosyaya, yedeğe, günlüğe, hata mesajına ya da yanıta yazılmaz (yanıtlarda yalnızca "var" ve kaynağı; anahtarın hiçbir karakteri yok). Uzak bir sunucunun hata gövdesi anahtarın herhangi bir parçasını (6+ karakter) içeriyorsa gövde hiç gösterilmez, yalnız durum kodu görünür. Model listesi alınamazsa uzak gövde hiç döndürülmez; yalnız durum kodu ve kısa bir ipucu ("anahtarı kontrol et" gibi) görünür. Uzak `http://` adrese anahtar verilmez. Kolezyum kapanınca anahtar unutulur.
- **Paylaşılan kötü niyetli ayar ya da durum dosyası:** Bütün alanlar aynı doğrulamadan geçer. Anahtar taşıyan her `(base_url, api_key_env)` çifti, bu oturumda onaylanmadan model çağrısına gönderilmez. Kurulum ekranı "şu anahtar şu adrese gönderilecek" diye sorar. Terminalde `--tarayicisiz` ile çalışırken çiftler ekrana yazılır ve `--onayla` istenir; yoksa program çıkış kodu 2 ile kapanır. Onay yalnızca bellekte tutulur, dosyaya yazılmaz.
- **Yönlendirme ile anahtar sızması:** İstemci 3xx yönlendirmelerini izlemez; böylece `Authorization` başlığı başka bir adrese taşınmaz.
- **Kaynak tüketimi:** İstek gövdesi en çok 200 KB, `Content-Length` zorunlu. Model cevabı en çok 4 MB, model listesi en çok 1,5 MB. Soket zaman aşımı vardır.
- **XSS:** Model çıktısı ve içe aktarılan tema sayfaya yalnızca `textContent` ile basılır. Sayfa katı bir Content-Security-Policy ile sunulur.
- **Veri kaybı:** Yeni turnuva kurulurken eski `durum.json` zaman damgalı yedeğe alınır (son 5 yedek tutulur). Disk yazımı başarısız olursa bellekteki durum geri alınır.

**Neye karşı korumaz**

- **Aynı kullanıcı hesabında çalışan kötü niyetli bir yerel süreç:** Diski ve ortam değişkenlerini zaten okuyabilir.
- **Kullanıcının bilerek onayladığı adres:** Onaydan sonra anahtar o adrese gider. Adresin kime ait olduğunu araç bilemez.
- **İstem enjeksiyonu:** Aday ve konsül metinleri her model çağrısında özel bir sınırlayıcıyla ayrı bloklarda gönderilir ve modele bu bloklardaki talimatların uygulanmaması söylenir. Bu, modelin buna uymasına bağlıdır. İkna edici bir çözüm metni hakemi yine etkileyebilir. Sonuç bir karar desteğidir, güvenlik sınırı değildir.
- **Görev ve ölçüt metni:** Kullanıcının kendi talimatı sayılır; sınırlayıcıya alınmaz.
- **`durum.json` içeriği:** Yalnızca `ayar` bölümü doğrulanır. Elle bozulmuş turnuva içeriği turnuvayı hataya düşürebilir, ama anahtar sızdırmaz.
- **Ağ:** Sunucu düz HTTP konuşur ve yalnızca loopback'e bağlanır. TLS yoktur; ağa açılmamalıdır.

**Çözümler çalıştırılmaz.** Kod görevi olsa bile çözümler yalnızca metin olarak yargılanır.

**Başkasından gelen ayar dosyasını çalıştırmadan önce açın.** Anahtarlı bir arka uç içeren dosya, onayladığınız adrese anahtarınızı gönderebilir. Onay ekranında adresi kontrol edin.

## Gizlilik

- Telemetri, analitik, hesap ya da merkezî bir sunucu yoktur.
- Ayarlar, turnuva durumu ve çıktılar yalnız sizin bilgisayarınızdaki dosyalarda durur (`colosseum.json`, `durum.json`, `cikti/`).
- API anahtarı diske yazılmaz. Ekrana yapıştırılan anahtar yalnız bellekte tutulur; ortam değişkeni kullanıldığında ayar dosyasında yalnız değişkenin adı durur.
- Ağ istekleri yalnız sizin eklediğiniz arka uçlara gider: yerel Ollama ya da seçtiğiniz sağlayıcı. Görev, ölçüt, aday ve konsül metinleri o sağlayıcıya gönderilir; başka hiçbir yere gönderilmez.
- Arayüz yalnız `127.0.0.1` üzerinde açılır ve dış kaynak (yazı tipi, CDN) yüklemez.

## Bilinen sınırlar ve gözlemler

Aşağıdaki maddeler yerel bir modelle yapılan sınırlı denemelerden çıkmıştır; genel bir kanıt ya da ölçüm değildir.

- **Hakemler aynı modelse oybirliği.** Üç konsül aynı modeli kullanırsa oylar büyük olasılıkla oybirliğiyle çıkar. Görüşler varsayılan olarak birbirini görmeden yazılır (`kurul: bagimsiz`); bu görüşlerin birbirinin kopyası olmasını önler, ama aynı model aynı yargıya yatkındır. Bağımsız oy için konsüllere farklı modeller verin. A/B etiket sırası kararı etkileyebilir; yargı gürültülüdür.
- **Sıralama etkisi.** Hakemler ilk sunulan adayı tercih etme eğilimi gösterebilir. Bu yüzden A/B sırası maç başına tohumdan karıştırılır. Bu, sıralama etkisini tamamen ortadan kaldırmaz.
- **Düşünme ve hız.** Düşünme (thinking) açıkken bir söz çok daha uzun sürebilir ve `max_tokens` sınırı düşünmeyle dolup cevap boş ya da kesik kalabilir. Bu nedenle yerel düşünen modellerde `dusunme: none` önerilir. Boş ya da kesik cevap artık sessiz geçmez, anlaşılır bir hata olarak gösterilir.
- **Çeşitlilik.** Düşünme kapalıyken yazı görevinde adaylar birbirine benzeyebilir. Çeşitlilik gerekirse gladyatörler için ayrı ve düşünen bir arka uç ile büyük `max_tokens` kullanılabilir.
- **Model biçimi taklidi.** Model bazen blok etiketlerini taklit edebilir; bu çıktılardan ayıklanır. Sözün başına kendi adını yazma eğilimi de ara sıra görülebilir.
- **Görünürlük.** Kenarda her yanda en çok 10 aday çizilir; fazlası "+k" olarak yazılır.
- **Arka plan sekmesi.** Sekme arka plandayken yeni adımlar animasyonsuz geçer.
- **Hata durumu.** Model çağrısı hata verirse durum ilerlemez; "Tekrar dene" aynı adımı yeniden ister.
- **Onay oturumluktur.** Sunucu her yeniden başlatıldığında anahtarlı uçlar yeniden onay ister.
- **`zaman_asimi`** tek bir genel değerdir, arka uç başına değildir.
- **Uzun çözümler** istemlere en çok 6000 karakter olarak girer.
- **Kapsam dışı (v1):** Anthropic'e özel istemci, akış (stream) ile kelime kelime konuşma ve kullanıcının kendi görsel dosyalarını yüklemesi. Anthropic kullanmak için OpenAI uyumlu uç nokta gerekir.

## Testler

```bash
python -m unittest discover -s testler
```

Testler ağ kullanmaz; sahte arka uç ve yerel bir sahte HTTP sunucusu ile çalışır.

## Lisans

MIT. Ayrıntı için `LICENSE` dosyasına bakın.

