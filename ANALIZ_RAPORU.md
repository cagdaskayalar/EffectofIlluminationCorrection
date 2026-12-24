# Proje ve Makale Analiz Raporu

**Makale:** Gölgeli Telefon Fotoğraflarında Aydınlatma Düzeltmesinin OCR Karakter Hata Oranına Etkisi: Keşfedici Bir Deney
**İncelenen sürüm:** Bölüm 1–8: `87e4b2e`; Bölüm 9: `c518476`
**İnceleme tarihi:** 24.12.2026

---

## 1. Yönetici Özeti

| Alan | Durum | Not |
|:-----|:-----:|:----|
| Sayısal tutarlılık (metin ↔ CSV) | ✅ | Metindeki tüm ortalama, SS, ortanca, fark, GA ve *p* değerleri CSV'lerle birebir eşleşiyor. |
| İstatistiklerin yeniden üretilmesi | ✅ | `short_statistical_tests.csv`, `run_short_stats.py` ile birebir aynı üretildi. |
| OCR'ın yeniden üretilmesi | ✅ | S03 belirgin gölge örneği yeniden çalıştırıldı: Gauss AD + Otsu %0,38, Otsu %46,54, gri düzey %44,92 (makaledeki değerlerle aynı). |
| Şekil 3 eşikleri | ✅ | Ham Otsu *T* = 143, normalize Otsu *T* = 109 doğrulandı. |
| Yazılım sürümleri | ✅ | Python 3.12 ortamında OpenCV 5.0.0, NumPy 2.5.4, Pandas 3.1.0, Matplotlib 3.11.2, Pillow 13.0.0, Tesseract 5.4.0 doğrulandı. |
| Quarto → Typst derlemesi | ✅ | Hatasız derleniyor (12 sayfa); çapraz referanslar ve kaynakça çözülüyor. |
| Kaynakça DOI'leri | ✅ | 25 DOI'nin tamamı Crossref'te çözülüyor; atıf yapılmamış veya eksik kaynak yok (28/28). |
| Word (İngilizce) ↔ Quarto (Türkçe) senkronu | ✅ | Temel sayılar, özet ve beyanlar eşleşiyor. |
| Teslim öncesi düzeltme gerektiren noktalar | ⚠️ | Bkz. Bölüm 6 (çoğu küçük; bir adet yeniden üretilebilirlik açığı). |

**Genel değerlendirme:** Çalışma metodolojik olarak dürüst ve ihtiyatlı bir dille yazılmış; birincil/ikincil hipotez ayrımı, Bonferroni düzeltmesi, kesin Wilcoxon testi, Hodges–Lehmann ve bootstrap GA kullanımı küçük örneklem (n = 8) için uygundur. Sınırlılıklar kapsamlı biçimde açıklanmıştır. Bulgular verilerle tutarlıdır. Teslim öncesi yalnızca küçük biçimsel düzeltmeler, README'deki bir yeniden üretilebilirlik eksiği ve dergiye özgü gereksinimlerin (özet uzunluğu, ORCID vb.) tamamlanması gerekmektedir.

---

## 2. Proje Yapısı

| Bileşen | İçerik | Değerlendirme |
|:--------|:-------|:--------------|
| `makale_kisa.qmd` | Türkçe ana metin (Quarto + Typst) | Tablolar CSV'den dinamik üretiliyor; metin içi sayılar sabit yazılmış ama doğru. |
| `scripts/build_kisaversion_dergiword.py` | İngilizce dergi Word çıktısı | Gövde metni betik içinde ayrıca tutuluyor (iki kaynak → senkron riski). |
| `data/images/` | 30 ham fotoğraf (10 sayfa × 3 koşul) | Eksiksiz. |
| `data/aligned/`, `data/masks/` | Hizalanmış görüntüler, geliştirme maskeleri, QC | Eksiksiz. |
| `data/*.csv` | 9 CSV | Hepsi kısa makalede veya üretim hattında kullanılıyor ve her birinin üretici betiği var (Bölüm 6.2). |
| `figures_kisa/`, `figures_kisa_en/` | TR ve EN şekiller | Güncel. |
| `test_sayfalari/` | Typst kaynakları ve basılı sayfa PDF'leri | Eksiksiz. |

### Deney Tasarımı

- **Veri:** 10 A4 sayfa (S01–S10), 3 aydınlatma koşulu (dengeli, yumuşak gölge, belirgin yarı sayfa gölgesi) → 30 görüntü, iPhone 11, sabit dik düzenek.
- **Bölme:** S01–S02 geliştirme (parametre seçimi), S03–S10 test (n = 8).
- **Girdiler:** Doğrudan gri düzey, düzeltmesiz Otsu, Gauss AD + Otsu (σ = 100), Morfolojik AD + Otsu (r = 20), yerel ortalama ve Sauvola (betimleyici).
- **OCR:** Tesseract 5.4.0, `--oem 1 --psm 6`, sözlük kapalı.
- **Ölçüt:** Boşluk normalizasyonlu Levenshtein CER.
- **İstatistik:** İki birincil test (her gölge koşulu için Gauss AD + Otsu − gri düzey), iki yönlü kesin Wilcoxon, Bonferroni α = 0,025; HL tahmini ve 10.000 yeniden örneklemeli bootstrap GA (seed = 42).

---

## 3. Sonuçların Doğrulanması

### 3.1 Ortalama CER (%) — Tek Görüntü Hattı, S03–S10

| Koşul | Gri Düzey | Otsu | Yerel | Sauvola | Gauss AD + Otsu | Morf. AD + Otsu |
|:------|----------:|-----:|------:|--------:|----------------:|----------------:|
| Yumuşak gölge | 57,93 ± 25,07 | 64,29 ± 26,70 | 2,85 | 3,69 | **1,96 ± 2,63** | 2,98 ± 3,20 |
| Belirgin gölge | 44,92 ± 1,47 | 46,35 ± 1,60 | 2,57 | 2,98 | **2,50 ± 3,28** | 3,16 ± 4,28 |
| Dengeli ışık | 6,13 ± 6,00 | 6,01 ± 8,56 | — | — | **1,74 ± 3,27** | 1,94 ± 2,58 |

Metindeki tüm değerler (ortancalar, en düşük–en yüksek, S05 hariç ortalamalar: gri 4,39 / Otsu 3,61 / Gauss 1,99 / morfolojik 2,21) CSV ile birebir eşleşmektedir.

### 3.2 Birincil Testler

| Karşılaştırma | İyileşme | Ort. fark (yp) | HL (yp) | %95 GA | Kesin *p* |
|:--------------|:--------:|---------------:|--------:|:-------|----------:|
| Yumuşak: Gauss AD + Otsu − Gri | 8/8 | −55,97 | −54,96 | [−71,84; −38,50] | 0,0078 |
| Belirgin: Gauss AD + Otsu − Gri | 8/8 | −42,42 | −43,13 | [−44,85; −39,39] | 0,0078 |

- *p* = 0,0078 = 2/2⁸, n = 8 için ulaşılabilecek en küçük iki yönlü kesin değerdir; metinde doğru biçimde belirtilmiştir.
- Altı ikincil karşılaştırmanın tamamı da 8/8 ve *p* = 0,0078'dir.

### 3.3 Diğer Kontroller

| İddia | Doğrulama |
|:------|:----------|
| σ = 100 → OpenCV çekirdeği 601 × 601 | ✅ uint8 için `2·3σ+1` = 601 |
| r = 20 → 41 × 41 eliptik eleman | ✅ |
| Orta bölge 2419 × 2822 piksel | ✅ 3024·0,8 ve 4032·0,7 |
| ISO 12,5–20 kat, pozlama 5–6 kat artışı | ✅ 800/64, 1000/50; (1/17)/(1/100), (1/20)/(1/100) |
| Dengeli ışık AP oranı 1,49–1,61 | ✅ |
| 36 Walsh ortalaması (n = 8) | ✅ 8·9/2 |
| Dengeli ışıkta Gauss < gri: 7/8 sayfa; S09 ve S10'da Otsu < Gauss | ✅ |
| Hizalanmış hat (sınırlılıklar): Otsu 10,16 / Gauss 2,26; S05 hariç 1,52 / 2,58 | ✅ |
| Yerel–Gauss farkı 0,89 / 0,07; Sauvola–Gauss 1,72 / 0,48 yp | ✅ |
| Parametre seçimi σ = 100, r = 20 (ROI F1 en yüksek) | ✅ `.qmd` içindeki `assert` ile de güvence altında |

---

## 4. Metodolojik Değerlendirme

### Güçlü Yönler

1. **Ön kayıt mantığına yakın tasarım:** Tek birincil hipotez, çoklu karşılaştırma düzeltmesi ve ikincil analizlerin açıkça "keşfedici" etiketlenmesi.
2. **Veri sızıntısı önlenmiş:** Parametreler yalnızca S01–S02'de, OCR CER yerine vekil piksel F1 ile seçilmiş; test setinde değiştirilmemiş.
3. **Referanssız test hattı:** Testte hizalama veya dengeli ışık referansı kullanılmıyor; pratik uygulanabilirliği artırıyor.
4. **Küçük örnekleme uygun istatistik:** Kesin Wilcoxon, HL, bootstrap ve bootstrap'in küçük *n*'deki sınırlılığına atıf (@hesterberg2015).
5. **Dürüst yorum:** Karşılaştırmanın "iki tam hat" farkı olduğu, eğim döndürme sırasının karıştırıcı olduğu, ablasyon yapılmadığı ve dengeli ışıkta kesin sonuç çıkarılamadığı açıkça yazılmış.
6. **Tam açık veri ve kod.**

### Hakemlerin Sorabileceği Noktalar (metinde çoğu zaten kabul edilmiş)

| # | Olası eleştiri | Metindeki durum | Öneri |
|:-:|:---------------|:----------------|:------|
| 1 | n = 8 ve tek çekim | Sınırlılıklarda var | Yeterli. |
| 2 | Yumuşak gölgede ISO/gürültü karışıklığı | Yöntem ve sınırlılıklarda var | Yeterli. |
| 3 | Birincil karşılaştırmada döndürme sırası farkı | Giriş, tartışma ve sonuçta var | Yeterli. |
| 4 | σ seçiminde F1 eğrisi çok düz (σ = 80/100/130 arası fark < 0,001) | Belirtilmemiş | İsteğe bağlı: "F1, σ ≥ 60 için neredeyse sabittir" cümlesi eklenebilir; sonuçların σ'ya duyarsız olduğunu destekler. |
| 5 | Yerel ortalama/Sauvola parametreleri ayarlanmamış | Yöntemde açıkça belirtilmiş | Yeterli. |
| 6 | WER raporlanmamış | CSV'de mevcut (ör. yumuşak gölgede gri 96,8 %, Gauss 4,9 %) | İsteğe bağlı: Ek tablo veya tek cümle. |
| 7 | Çalışma süresi | Kapsam dışı olarak belirtilmiş (`runtime_stats.csv` mevcut: Gauss 544 ms, Otsu 4 ms) | İsteğe bağlı. |
| 8 | Yapay (Lorem ipsum) metin, yalnızca İngilizce model | Sınırlılıklarda var | Yeterli. |

---

## 5. Metin ve Biçim İncelemesi

Aşağıdaki satır numaraları ilk incelemedeki `makale_kisa.qmd` sürümüne aittir. Tüm maddeler düzeltilmiştir.

| Konum | Sorun | Uygulanan düzeltme | Durum |
|:------|:------|:-------------------|:-----:|
| Satır 257 | `@tbl-istatistik 'te` → PDF'te "Tablo 3 ’te" (fazladan boşluk) | `@tbl-istatistik’te` | ✅ |
| Satır 137 | Yumuşak gölge koşulunu anlatan cümlenin yapısı bozuk | "Bu nedenle yumuşak gölge koşulunda, belirgin gölge koşulundaki gibi konumu sabit keskin bir gölge sınırı bulunmamaktadır." | ✅ |
| Satır 295 | Paragrafın son cümlesi ilk cümleyi tekrar ediyor | Tekrar eden cümle silindi (İngilizce karşılığı da) | ✅ |
| Satır 137, 291, 310, 316 | "Tablo 1", "Şekil 3", "Tablo 3", "bkz. 3.3" elle yazılmış | `@tbl-veri`, `@fig-nitel`, `@tbl-istatistik`, `@sec-degerlendirme` çapraz referansları | ✅ |
| Çeşitli | Sayfa kimlikleri ve kırpma boyutu bazen kod biçiminde (`` `S03–S10` ``) | Düz metne çevrildi | ✅ |
| Word betiği | "Recent ... (Burie et al., 2015)" | "Studies on smartphone document capture and OCR also highlight..." | ✅ |
| `references_kisa.bib` | `tesseract2024` girdisinde erişim tarihi yok; anahtar adı yanıltıcı | `urldate` eklendi (kaynakçada "Geliş tarihi / Retrieved 24 Aralık 2026"); anahtar `tesseractmanual` olarak değiştirildi. Belgede yayın yılı bulunmadığından APA 7'ye göre "t.y./n.d." korunmuştur. | ✅ |
| Özet uzunluğu | TR ≈ 391, EN ≈ 442 kelime | SRC kuralına göre tek paragraf: TR 259, EN 283 kelime | ✅ |
| Ana metin | ≈ 4.250 kelime | SRC şablonu ana metin için kelime sınırı belirtmiyor; değişiklik gerekmedi | ✅ |

---

## 6. Yeniden Üretilebilirlik ve Depo Bulguları

Bu bölümdeki tüm maddeler düzeltilmiştir.

| # | Bulgu | Uygulanan düzeltme | Durum |
|:-:|:------|:-------------------|:-----:|
| 6.1 | README'deki yeniden üretim sırasında `run_ocr_eval.py` yoktu; oysa `data/ocr_gt.csv` (kaynak metinler) ve Sınırlılıklarda atıf yapılan `data/ocr_results.csv` yalnızca bu betikle üretiliyor | Adım `run_dev_parameter_grid.py` sonrasına eklendi ve ürettiği dosyalar README'de açıklandı | ✅ |
| 6.2 | Önceki uzun sürümden kalan, kısa makalede kullanılmayan ve depoda üreticisi olmayan 8 CSV (`alignment_sensitivity`, `alignment_stats`, `pixel_metrics`, `pixel_metrics_4b`, `roi_otsu_diagnostics`, `runtime_stats`, `sigma_sensitivity`, `statistical_tests`) | Depodan kaldırıldı. README'ye her CSV'yi üreten betiği gösteren tablo eklendi; `data/` içindeki tüm CSV'lerin artık bir üreticisi var | ✅ |
| 6.3 | Varsayılan `py` Python 3.14 ve `pytesseract` içermiyor | README komutları `py -3.12 ...` olarak yazıldı | ✅ |
| 6.3 | `run_ocr_eval.py` yorumu eski `makale.qmd` adına işaret ediyordu | `makale_kisa.qmd` olarak düzeltildi | ✅ |
| 6.3 | Çalışma kopyasındaki commit edilmemiş EN özet girintisi | Commit edildi | ✅ |
| 6.3 | Kalıcı arşiv için Zenodo DOI önerisi | Yazarlar tarafından şimdilik uygulanmaması kararlaştırıldı; veri erişilebilirliği GitHub deposu üzerinden sağlanıyor | — |

---

## 7. Dergi Teslimi İçin Kontrol Listesi

| Öğe | Durum |
|:----|:-----:|
| Başlık (TR/EN) | ✅ |
| Özet TR + EN (SRC: tek paragraf, 150–300 kelime) | ✅ (TR 259, EN 283 kelime) |
| Anahtar kelimeler (5) | ✅ |
| Yazar bilgileri ve kurum | ✅ |
| ORCID numaraları | ⏳ Yazarlar ORCID aldıktan sonra eklenecek |
| Etik, finansman, çıkar çatışması beyanları | ✅ |
| Yazar katkıları | ✅ (dergi CRediT istiyorsa uyarlanmalı) |
| Veri ve kod erişilebilirliği | ✅ (GitHub deposu) |
| Yapay zekâ kullanım beyanı | ✅ |
| Kaynakça (APA 7) | ✅ |
| Şekiller 300 dpi | ✅ |
| Received/Accepted/Published alanları | Dergi tarafından doldurulacak |
| Hedef dergi yazım kuralları | ✅ Scientific Research Communications (SRC) şablonu uygulandı |
| Kapak mektubu (cover letter) | — Yazarların kararıyla hazırlanmayacak |
| Benzerlik (iThenticate) kontrolü | ❓ Teslim öncesi önerilir |

---

## 8. Uygulanan Düzeltmeler (24.12.2026)

Hedef dergi: **Scientific Research Communications (SRC)** — şablon `SRC Manuscript_Template_2025-OTH.docx`.

| # | Düzeltme | Durum |
|:-:|:---------|:-----:|
| 1 | Bölüm 5'teki metin düzeltmeleri (satır 137 cümlesi, `Tablo 3 ’te` boşluğu, tekrar eden cümle, "Recent" ifadesi, elle yazılmış tablo/şekil numaraları → çapraz referans) | ✅ |
| 2 | SIFT, RANSAC, ECC ve İngilizce metinde IC kısaltmalarının ilk kullanımda açılması (şablon kuralı) | ✅ |
| 3 | Denklemlere metin içi atıf (TR: Eşitlik 1–4; EN: Eq. 1–4) | ✅ |
| 4 | Özetler şablon kuralına göre etiketsiz tek paragraf ve 150–300 kelime (TR 259, EN 283); betikte 300 kelime denetimi | ✅ |
| 5 | `tesseract2024` için erişim tarihi (TR: "Geliş tarihi", EN: "Retrieved") | ✅ |
| 6 | Word çıktısı SRC şablonuna göre: başlık ve özet yerleşimi, şekil/tablo başlıkları 11 pt (önce 0, sonra 6 pt), tablo metni 10 pt, kaynakça 11 pt ve 1,3 cm asılı girinti | ✅ |
| 7 | Arka bölüm başlıkları şablon sırasına göre: Authorship Contribution Statement, Conflict of Interest, Ethical Statement, Acknowledgments, Data Availability, Declaration of Generative AI Use | ✅ |
| 8 | ORCID: betikte yapılandırılabilir; boşken simge gösterilmiyor (yazarlar ORCID aldıktan sonra eklenecek) | ✅ |
| 9 | Şekil 3'te kesik görünen lejant metinleri düzeltildi (TR ve EN) | ✅ |
| 10 | README: `run_ocr_eval.py` adımı, `py -3.12`, şablon yolu ve CSV–betik eşleşme tablosu | ✅ |
| 11 | Kısa makalede kullanılmayan ve üreticisi olmayan 8 CSV depodan kaldırıldı | ✅ |

### Teslimden Önce Kalan İşler

- Yazarların ORCID numaralarını `scripts/build_kisaversion_dergiword.py` başındaki `ORCID_*` değişkenlerine girip Word çıktısını yeniden üretmek.
- iThenticate benzerlik kontrolü (dergi sıfır tolerans uyguluyor).

---

## 9. Ayrıntılı Akademik İnceleme (24.12.2026, `c518476`)

**Kapsam:** `makale_kisa.qmd` (Türkçe ana metin) ve İngilizce özet baştan sona satır satır okunmuştur. İnceleme ölçütleri: kritik hatalar, mantık hataları, yazım kuralları, noktalama, dil bilgisi, akış ve yapı, tekrar (redundancy), eksik atıflar, sonuçların bulgularla desteklenmesi.

**Yöntem:** Sayısal iddialar CSV'lerden yeniden hesaplanmış; literatürle karşılaştırmadaki sayılar birincil kaynaklardan (Michalak & Okarma 2020, Tablo 1; Bloechle vd. 2024, WEZUT tablosu), kaynakça meta verileri Crossref'ten, Tesseract davranışı resmî kılavuz ve geliştirici açıklamalarından doğrulanmıştır.

**Önem dereceleri:** 🔴 Kritik (hakem reddi veya yanlış bilgi riski) · 🟠 Önemli (hakemin büyük olasılıkla soracağı) · 🟡 Küçük (dil, biçim, tutarlılık) · ✅ Doğrulandı (sorun yok)

**Durum sütunu:** Tüm açık maddeler Türkçe ana metne, İngilizce Word üretim betiğine ve ilgili kaynakçaya uygulanmış; ardından PDF ve Word çıktılarından yeniden kontrol edilerek `✅ Düzeltildi` olarak işaretlenmiştir.

### 9.1 Kritik ve Mantık Hataları

| # | Önem | Konum | Bulgu | Kanıt | Öneri | Durum |
|:-:|:----:|:------|:------|:------|:------|:-----:|
| K1 | 🔴 | Satır 291, 303; Tartışma | Metin, gri düzey girdinin yüksek hatasını "Tesseract'ın küresel Otsu kullanmasıyla uyumlu" diye açıklıyor. Tesseract 4+ sürümlerinde LSTM tanıyıcı **gri düzey görüntüyü** kullanır; ikili maske yalnızca sayfa düzeni (satır/blok) analizinde kullanılır. Mekanizma yanlış veya eksik tarif edilmiş olabilir. | Tesseract geliştirici açıklaması (tesseract-ocr/tesseract#3083): "Since Tesseract 4.0, recognition does not … use that binarized image, but uses the greyscale-converted raw image … the binarized image is still needed for all segmentation and layout analysis." Ayrıca gri düzey hattında OCR çıktı uzunluğu kaynak metnin yalnızca %54,5–59,5'i (belirgin gölge); hataların ≥%96'sı silme → gölgeli bölge **hiç okunmuyor**, yani sorun büyük olasılıkla tanımada değil sayfa düzeni/satır bulmada. | Mekanizma cümlesini "Tesseract'ın dahili Otsu ikili maskesi sayfa düzeni analizinde kullanıldığından gölgeli bölgedeki satırlar bulunamamış olabilir" biçiminde düzeltin; çıktı uzunluğu bulgusunu (gri düzey çıktısı kaynak metnin ~%56'sı) bir cümleyle ekleyin. Kaynak olarak Tesseract belgesi yeterli; mekanizma yine "doğrulanmamış" olarak kalmalı. | ✅ Düzeltildi |
| K2 | 🔴 | Satır 249 | "Her iki birincil testte de … **etki büyüklükleri çok geniştir**." Bu çalışmada standartlaştırılmış etki büyüklüğü (ör. eşleştirilmiş sıra-iki-serili korelasyon *r*) hesaplanmamış; "çok geniş" nitelemesi tanımlanmamış bir ölçüte dayanıyor. Ayrıca Türkçede "geniş etki" yerine "büyük etki" kullanılır. | Metinde yalnızca ham farklar, HL ve bootstrap GA var. *n* = 8 ve 8/8 aynı yönde olduğunda eşleştirilmiş sıra-iki-serili korelasyon *r* = 1,00'dır. | "etki büyüklükleri çok geniştir" ifadesini kaldırın ya da "ortalama farklar büyüktür (−55,97 ve −42,42 yp)" yazın; isteğe bağlı olarak eşleştirilmiş sıra-iki-serili korelasyonu (*r* = 1,00) raporlayın. | ✅ Düzeltildi |
| K3 | 🟠 | Satır 259 | "Bu sonuç, gözlenen büyük OCR iyileşmesinin **tek bir süzgeç seçimine özgü olmadığını desteklemektedir**." Morfolojik kestirim de σ = 100 ile aynı geliştirme ölçütüyle seçilmiş tek bir alternatiftir; iki kestiriciyle genelleme iddiası güçlüdür. Satır 291'de ise aynı bulgu için "aynı mekanizmanın işlediğini göstermez" deniyor; iki cümle birbirini kısmen geri çekiyor. | Satır 259 ve 291 karşılaştırması. | "…iyileşmenin, incelenen iki arka plan kestiricisinde de benzer büyüklükte gözlendiğini göstermektedir" gibi betimleyici bir ifade kullanın. | ✅ Düzeltildi |
| K4 | 🟠 | Satır 247 (Bulgular) ve 249 | Birincil sonuç paragraflarında anlamlılık kararı açıkça yazılmamış ("H₀ reddedilmiştir" / "anlamlıdır"). Yalnızca "_p_ = 0,0078 < 0,025" var. Hakem, birincil hipotezin desteklenip desteklenmediğinin açık cümlesini bekler. | Satır 247–249. | Her paragrafın sonuna "Fark, Bonferroni düzeltmeli eşikte istatistiksel olarak anlamlıdır." ekleyin. | ✅ Düzeltildi |
| K5 | 🟠 | Satır 281 ve 295–297 | Dengeli ışıkta "S05 dışındaki yedi sayfada" ortalamalar raporlanıyor ve Gauss hattının daha düşük CER verdiği vurgulanıyor. Ancak **S04 de** uç değerdir (Otsu %15,68). S04 ve S05 birlikte çıkarıldığında Otsu ortalaması %1,60, Gauss %2,21 → **sıralama tersine dönüyor**. Mevcut metin yalnızca S05'i çıkararak seçici bir duyarlılık analizi sunuyor. | `ocr_single_image_balanced.csv`: S04+S05 hariç: gri 3,57 · Otsu 1,60 · Gauss 2,21 · morfolojik 2,31. | Dengeli ışık paragrafına "S04 ve S05 birlikte dışarıda bırakıldığında düzeltmesiz Otsu'nun ortalaması (%1,60) Gauss AD + Otsu'dan (%2,21) düşüktür" cümlesini ekleyin; bu, "kesin sonuca ulaşılamamıştır" yargısını güçlendirir. | ✅ Düzeltildi |
| K6 | 🟠 | Satır 137, 318, 326; Sınırlılıklar | Koşullar sabit sırada çekilmiş: dengeli 14:59–15:03, belirgin 15:06–15:09, yumuşak 15:14–15:17 (EXIF). Koşul sırası ile zaman (lamba ısınması, kâğıdın kıvrılması, odak) karışmış olabilir. Sınırlılıklarda belirtilmemiş. | `dataset_manifest.csv` `captured_at` sütunu. | Sınırlılıklara bir cümle ekleyin: "Koşullar rastgele sırada değil, dengeli → belirgin → yumuşak sırasıyla yaklaşık 20 dakika içinde çekilmiştir." | ✅ Düzeltildi |
| K7 | 🟡 | Satır 189 ve Sınırlılıklar | σ seçimi: ROI piksel F1 eğrisi σ ≥ 60 için neredeyse düzdür (0,9261–0,9270; fark < 0,001); r için tüm ızgarada fark 0,0007. Seçimin "en yüksek F1" ile yapılması doğru ama hakem "σ = 100 kritik mi?" diye sorabilir. | `dev_parameter_grid.csv` ortalamaları. | Bir cümle: "ROI F1, σ ≥ 60 ve tüm r değerleri için 0,001'den az değişmiştir; bu nedenle seçim bu aralıkta kritik değildir." | ✅ Düzeltildi |
| K8 | 🟡 | Satır 291 | "parlaklık profilleri, düzeltme öncesinde gölgeli bölgedeki **kâğıt yoğunlukları** ile aydınlık bölgedeki **harf yoğunluklarının** örtüştüğünü göstermektedir." "Yoğunluk" (density) yanlış terim; kastedilen "gri düzey/parlaklık değerleri". İddia veriyle doğru: gölgeli kâğıt (p90 ≈ 92) aydınlık harf aralığının (p5 ≈ 115) altında. | Şekil 3 kesiti yeniden ölçüldü. | "kâğıt yoğunlukları" → "kâğıt gri düzeyleri", "harf yoğunluklarının" → "harf gri düzeylerinin". | ✅ Düzeltildi |
| ✅ | ✅ | Tüm metin | Özet, Bulgular, Tartışma ve Sonuç'taki tüm sayılar CSV'lerle eşleşiyor; *p* = 0,0078 = 2/2⁸ doğru; Bonferroni yalnızca birincil testlere uygulanmış; birincil/ikincil ayrımı tutarlı. | Bölüm 3'teki doğrulamalar yeniden çalıştırıldı. | — | ✅ |
| ✅ | ✅ | Satır 301 | Literatür sayıları birincil kaynaklarla doğrulandı: Michalak & Okarma (2020) Tablo 1, Tesseract: Otsu F = 0,6808, Sauvola F = 0,9428, 176 görüntü, Tesseract 4; Bloechle vd. (2024) WEZUT: Otsu 73,48, Sauvola 99,86, ZigZag 99,93 (karakter F-skoru). | Yayın tabloları. | — | ✅ |

### 9.2 Sonuçların Bulgularla Desteklenmesi

| # | Önem | İddia (konum) | Destekleniyor mu? | Not / Öneri | Durum |
|:-:|:----:|:--------------|:-----------------:|:------------|:-----:|
| S1 | ✅ | Gauss AD + Otsu, iki gölge koşulunda gri düzeyden daha düşük CER üretmiştir (Sonuç ¶1) | Evet | 8/8 sayfa, *p* = 0,0078 < 0,025, GA sıfırı içermiyor. | ✅ |
| S2 | ✅ | Fark iki tam hattın toplam farkıdır; adımların katkısı ayrıştırılmamıştır | Evet | Tasarım sınırlılığı doğru ve tutarlı biçimde belirtilmiş. | ✅ |
| S3 | ✅ | Dengeli ışıkta kesin sonuca ulaşılamamıştır | Evet (K5 ile daha da güçlenir) | S04+S05 hariç sıralamanın tersine dönmesi bu yargıyı destekler. | ✅ |
| S4 | 🟠 | "gözlenen büyük OCR iyileşmesinin tek bir süzgeç seçimine özgü olmadığını desteklemektedir" (satır 259) | Kısmen | Bkz. K3: yalnızca iki kestirici denenmiş. | ✅ Düzeltildi |
| S5 | 🟠 | "aydınlatma düzeltmesi veya yerel eşikleme içeren bir ön işlem uygulanmasının yararlı olabileceğini düşündürmektedir" (satır 303) | Evet, ihtiyatlı dille | Uygun; K1 düzeltildiğinde mekanizma cümlesiyle tutarlı hale gelir. | ✅ Düzeltildi |
| S6 | 🟡 | Özet: "Bulgu, iki tamamlanmış işlem hattının toplam farkını yansıtmaktadır" | Evet | Özetteki "Bulgu" tekil; önceki cümlelerde birden çok bulgu var. "Bu fark" daha açık. | ✅ Düzeltildi |

### 9.3 Eksik veya Eksik Bağlanmış Atıflar

| # | Önem | Konum | Atıfsız iddia | Önerilen kaynak | Durum |
|:-:|:----:|:------|:--------------|:----------------|:-----:|
| A1 | 🟠 | Satır 193 | Eğim açısının yatay projeksiyon profili varyansıyla kestirilmesi (standart bir yöntem) | Hull, J. J. (1998). Document image skew detection: Survey and annotated bibliography. In *Document Analysis Systems II* (pp. 40–64). World Scientific. https://doi.org/10.1142/9789812797704_0003 | ✅ Düzeltildi |
| A2 | 🟠 | Satır 195 | CER'in OCR değerlendirme ölçütü olarak kullanımı; yalnızca Levenshtein için Navarro (2001) var | Neudecker, C., Baierer, K., Gerber, M., Clausner, C., Antonacopoulos, A., & Pletschacher, S. (2021). A survey of OCR evaluation tools and metrics. In *Proceedings of the 6th International Workshop on Historical Document Imaging and Processing (HIP '21)* (pp. 13–18). ACM. https://doi.org/10.1145/3476887.3476888 | ✅ Düzeltildi |
| A3 | 🟡 | Satır 201 | Bonferroni düzeltmesi atıfsız | Dunn, O. J. (1961). Multiple comparisons among means. *JASA, 56*(293), 52–64. https://doi.org/10.1080/01621459.1961.10482090 | ✅ Düzeltildi |
| A4 | 🟡 | Satır 105 | Derin öğrenme tabanlı gölge giderme için güncel ve doğrudan ilgili bir örnek yok (yalnızca binarizasyon ağları atıflanmış) | Lin, Y.-H., Chen, W.-C., & Chuang, Y.-Y. (2020). BEDSR-Net: A deep shadow removal network from a single document image. In *CVPR 2020* (pp. 12902–12911). https://doi.org/10.1109/CVPR42600.2020.01292 | ✅ Düzeltildi |
| A5 | 🟡 | Satır 93 | "Gölge düştüğünde koyulaşan beyaz kâğıt piksellerinin gri düzeyleri, aydınlık bölgedeki siyah harflerin gri düzeyine yaklaşmakta…" — @gonzalez2018 genel bir ders kitabı; iddia bu çalışmanın Şekil 3'üyle de doğrudan gösteriliyor. | Cümlenin sonuna "(bkz. @fig-nitel)" eklenebilir. | ✅ Düzeltildi |
| A6 | ✅ | Satır 137 | HEIC → JPEG dönüşümünün sıkıştırma kaybı için @gonzalez2018 genel kaynak; kabul edilebilir. | Değişiklik gerekmez. | ✅ |
| A7 | 🟡 | Satır 176 | Gauss arka plan kestirimi için @lu2010 atıfı: Lu vd. polinom yüzey uydurma kullanır, Gauss süzgeci değil. Atıf "arka plan kestirimi + bölme" fikri için uygun ama cümlede Gauss süzgecine bağlanmış. | Atfı cümlenin sonuna taşıyın: "…kestirilmiştir [@gonzalez2018]. Bu bölme tabanlı arka plan dengeleme yaklaşımı @lu2010 ve @bako2017'deki fikirlere dayanır." | ✅ Düzeltildi |

### 9.4 Kaynakça Doğruluğu

| # | Önem | Kaynak | Bulgu | Öneri | Durum |
|:-:|:----:|:-------|:------|:------|:-----:|
| R1 | 🟡 | `niblack1986` | ISBN 978-0-13-480600-6 yanlış; doğru ISBN 978-0-13-480674-7 (0-13-480674-3). | ISBN'i düzeltin (APA 7 ISBN istemez; kaldırılması da uygundur). | ✅ Düzeltildi |
| R2 | 🟡 | `chaves2025` | Üçüncü yazarın adı Crossref'te "de F. P e Silva, G.", bib'de "Pereira e Silva, Gabriel de F." olarak geçiyor; kaynaklar arasında tutarsızlık var. | Yazar adını ACM Digital Library'deki yayın sayfasıyla karşılaştırıp onaylayın. | ✅ Düzeltildi |
| R3 | 🟡 | `gonzalez2018`, `niblack1986` | Kaynakçada ISBN gösteriliyor; APA 7 kitaplar için ISBN istemez. Diğer girdilerle tutarsız. | ISBN alanlarını kaldırın. | ✅ Düzeltildi |
| R4 | ✅ | `mckinney2010` | APA 7'ye göre bildiri kitabı adı ve sayfa doğru; "SciPy 2010" tekrarı var ("Proceedings of the 9th Python in Science Conference (SciPy 2010)"). | Kabul edilebilir; değişiklik isteğe bağlı. | ✅ |
| ✅ | ✅ | Diğer 24 kaynak | DOI, yıl, cilt ve sayfalar Crossref ile eşleşiyor; Bako (LNCS 10113, s. 173–183) ve Jung (LNCS 11361, s. 398–414) doğrulandı. Metindeki tüm atıflar kaynakçada, kaynakçadaki tüm girdiler metinde. | — | ✅ |

### 9.5 Yazım, Noktalama ve Dil Bilgisi

| # | Önem | Satır | Mevcut | Önerilen | Gerekçe | Durum |
|:-:|:----:|:-----:|:-------|:---------|:--------|:-----:|
| Y1 | 🟡 | 93 | "yaklaşmakta hatta altına inebilmektedir" | "yaklaşmakta, hatta altına inebilmektedir" | "hatta" bağlacından önce virgül | ✅ Düzeltildi |
| Y2 | 🟡 | 93 | "Tekdüze aydınlatılmış yüksek kontrastlı sayfalarda" | "Tekdüze aydınlatılmış, yüksek kontrastlı sayfalarda" | Sıralı sıfatlar arasında virgül | ✅ Düzeltildi |
| Y3 | 🟡 | 247 | "sekiz test sayfasının **8/8**’inde" | "sekiz test sayfasının tamamında (8/8)" | "8/8’inde" okunuşu belirsiz ve gereksiz tekrar | ✅ Düzeltildi |
| Y4 | ✅ | 139, 209, 257, 291 | Çapraz referans ekleri ("Şekil 1’de", "Tablo 2’de", "Tablo 3’te", "Şekil 3’te") | — | PDF çıktısında ekler doğru | ✅ |
| Y5 | 🟡 | 201 | "ham medyan fark" ve tabloda "Medyan"; metnin geri kalanında "ortanca" (8 kez) | Tümünde "ortanca" | Terim tutarlılığı | ✅ Düzeltildi |
| Y6 | 🟡 | 99, 103, 105, 107 | "binarizasyon" (5) ve "ikilileştirme" (15) karışık | Anahtar kelime dışında "ikilileştirme" | Terim tutarlılığı; ilk kullanımda "ikilileştirme (binarizasyon)" yeterli | ✅ Düzeltildi |
| Y7 | 🟡 | 203, 257 | "Morfolojik AD + Otsu’nun" (cümle içinde büyük harf) | "morfolojik AD + Otsu’nun" | Cümle içinde özel ad değil | ✅ Düzeltildi |
| Y8 | 🟡 | 172, 176, 180, 195 | "(@eq-otsu) [@otsu1979]" → çıktıda "(Eşitlik 1) (Otsu, 1979)": iki ayrı parantez art arda | "[@eq-otsu; @otsu1979]" yerine metin: "…sınıflandırılmıştır [@otsu1979]. Eşitlik 1:" ya da "(Eşitlik 1; Otsu, 1979)" | APA'da art arda parantezden kaçınılır | ✅ Düzeltildi |
| Y9 | 🟡 | 103 | "Niblack [@niblack1986]" → çıktı "Niblack (Niblack, 1986)" | "@niblack1986" (anlatı atfı) → "Niblack (1986)" | Yazar adı tekrarı | ✅ Düzeltildi |
| Y10 | 🟡 | 103 | "Sauvola ve Pietikäinen [@sauvola2000]" → "Sauvola ve Pietikäinen (Sauvola & Pietikäinen, 2000)" | "@sauvola2000" → "Sauvola ve Pietikäinen (2000)" | Yazar adı tekrarı | ✅ Düzeltildi |
| Y11 | 🟡 | 303 | "kapsamlı çalışmalar [@chaves2025] yanında" | "kapsamlı çalışmalarla [@chaves2025] karşılaştırıldığında" | "…yanında" anlamı belirsiz | ✅ Düzeltildi |
| Y12 | 🟡 | 137 | EXIF kısaltması açılmamış | İlk kullanımda "değiştirilebilir görüntü dosyası biçimi (EXIF)" | SRC: kısaltmalar ilk geçtiği yerde tanımlanmalı | ✅ Düzeltildi |
| Y13 | 🟡 | 139 | "AD" kısaltması ana metinde tanımlanmadan kullanılıyor (yalnızca özette ve Şekil 1 başlığında tanımlı) | Satır 139'da ilk kullanımda "aydınlatma düzeltmesi (AD)" | Özet ana metinden bağımsız okunur | ✅ Düzeltildi |
| Y14 | 🟡 | 291 | "kâğıt yoğunlukları … harf yoğunluklarının" | "gri düzeyleri" | Terim hatası (bkz. K8) | ✅ Düzeltildi |
| Y15 | 🟡 | 283 | "harf–kâğıt ayrımını korumuş" | "harf–kâğıt ayrımını sağlamış" | Düzeltme öncesinde ayrım yoktu; "korumak" mantıksal olarak yanlış | ✅ Düzeltildi |
| Y16 | 🟡 | 135 | "Serif / Sans-Serif" | "serifli / serifsiz" | Türkçe metinde Türkçe terim; eğik çizgi çevresinde boşluk gereksiz | ✅ Düzeltildi |
| Y17 | 🟡 | 249 | "etki büyüklükleri çok geniştir" | Bkz. K2 | "geniş" yanlış sözcük | ✅ Düzeltildi |

### 9.6 Akış, Yapı ve Tekrar

| # | Önem | Konum | Bulgu | Öneri | Durum |
|:-:|:----:|:------|:------|:------|:-----:|
| T1 | 🟠 | Tartışma ¶1 (291), Sonuç ¶1 (322) | Bulgular bölümündeki ortalama CER değerleri (%57,93/%44,92/%1,96/%2,50) Tartışma ve Sonuç'ta aynen tekrarlanıyor (metinde 3, özetle 4 kez). SRC şablonu: "Do not repeat all the data … summarize or highlight". | Tartışma'nın ilk iki cümlesini "Birincil karşılaştırmada Gauss AD + Otsu hattı, her iki gölge koşulunda CER'i yaklaşık 42–56 yp düşürmüştür" gibi bir özetle değiştirin. | ✅ Düzeltildi |
| T2 | 🟠 | 291, 303 | Tesseract'ın varsayılan Otsu kullanması ve "mekanizma doğrudan doğrulanmamıştır" cümlesi iki kez (Tartışma ¶1 ve Literatürle Karşılaştırma ¶2) neredeyse aynı sözcüklerle tekrar ediyor. | Tek bir yerde (K1 düzeltmesiyle birlikte) bırakın. | ✅ Düzeltildi |
| T3 | 🟠 | 291 ve 293 | "iki tamamlanmış işlem hattının toplam performans farkı" fikri Tartışma'da arka arkaya iki paragrafta, ayrıca Giriş, Özet ve Sonuç'ta tekrarlanıyor (toplam 4 kez). | Tartışma ¶1'deki cümleyi silin; ¶2 bu konuyu ayrıntılı ele alıyor. | ✅ Düzeltildi |
| T4 | 🟡 | 251, 295, 310, 324 | "yerel yöntemlerle üstünlük sınaması yapılmamıştır" bilgisi 5 kez tekrarlanıyor (Bulgular, Tartışma, Sınırlılıklar, Sonuç, tablo başlığı). | Bulgular ve Sınırlılıklarda bırakın; Tartışma ve Sonuç'ta kısaltın. | ✅ Düzeltildi |
| T5 | 🟡 | 318 ve 326 | "Gelecek çalışmalar" önerisi hem Sınırlılıklar sonunda hem Sonuç'ta tekrar ediyor. | Sınırlılıklar sonundaki paragrafı silin; Sonuç'ta bırakın. | ✅ Düzeltildi |
| T6 | 🟡 | 316 | "Görüntü işleme hattına duyarlılık" maddesi ~230 kelime; madde işaretli listede orantısız uzun ve sayısal ayrıntı yoğun. | Ayrıntıları bir paragrafa veya ek tabloya taşıyın; maddede 2–3 cümlelik özet bırakın. | ✅ Düzeltildi |
| T7 | 🟡 | 189 | Hizalama ve ROI paragrafı "Karşılaştırılan Girdiler" alt bölümünde; konu parametre seçimi. | "Parametre Seçimi" başlıklı ayrı bir alt bölüm (2.3) açın veya paragrafı Değerlendirme bölümünün başına taşıyın. | ✅ Düzeltildi |
| T8 | 🟡 | 107 | "görece eski kaynakların … bilinçli olarak seçilmiştir" cümlesi hakeme yönelik savunma tonunda; makale metninde alışılmış değil. | Cümleyi silin ya da kısaltın. | ✅ Düzeltildi |
| T9 | 🟡 | 281 | "Küresel Otsu’nun dengeli ışık koşulundaki hata oranları sayfalar arasında değişmektedir" cümlesi hemen önceki cümlelerin söylediğini tekrar ediyor. | Silin. | ✅ Düzeltildi |

### 9.7 Özet Tablo

| Kategori | 🔴 Kritik | 🟠 Önemli | 🟡 Küçük | ✅ Sorunsuz |
|:---------|:--------:|:---------:|:--------:|:-----------:|
| Kritik ve mantık hataları | 2 | 4 | 2 | 2 |
| Sonuçların desteklenmesi | 0 | 2 | 1 | 3 |
| Eksik atıflar | 0 | 2 | 4 | 1 |
| Kaynakça doğruluğu | 0 | 0 | 3 | 2 |
| Yazım, noktalama, dil bilgisi | 0 | 0 | 16 | 1 |
| Akış, yapı, tekrar | 0 | 3 | 6 | 0 |
| **Toplam** | **2** | **11** | **32** | **9** |

**Genel değerlendirme (ilk inceleme):** Sayısal doğruluk, istatistiksel tasarım ve literatürle karşılaştırma doğrudur. İki kritik madde (K1 Tesseract mekanizması, K2 tanımlanmamış "etki büyüklüğü" nitelemesi), önemli maddeler (K3–K6, A1–A2, T1–T3) ve tüm dil/biçim tekrarları düzeltme gerektiriyordu.

**Uygulama ve yeniden doğrulama (24.12.2026):** Bölüm 9'daki tüm maddeler Türkçe metne ve İngilizce Word üretim betiğine uygulandı. Quarto PDF'si hatasız derlendi; Word özet söz sayısı 283 ile SRC'nin 150–300 sınırı içinde kaldı. PDF ve Word'da çözülmemiş çapraz atıf bulunmadı; K1–K8, S6, A1–A5/A7, R1–R3, Y1–Y17 ve T1–T9 içeriklerinin her ikisinde de bulunduğu otomatik olarak doğrulandı. Birincil CER ortalamaları CSV'lerle aynı kaldı (2,5021/44,9217 belirgin; 1,9650/57,9335 yumuşak).
