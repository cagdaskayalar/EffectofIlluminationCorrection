# Proje ve Makale Analiz Raporu

**Makale:** Gölgeli Telefon Fotoğraflarında Aydınlatma Düzeltmesinin OCR Karakter Hata Oranına Etkisi: Keşfedici Bir Deney
**İncelenen sürüm:** `87e4b2e` + çalışma kopyasındaki tek değişiklik (İngilizce özette 2 boşluk girinti düzeltmesi)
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
| `data/*.csv` | 17 CSV | 9'u kısa makalede kullanılıyor; 8'i eski/uzun sürümden kalma (Bölüm 6.2). |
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

--------------------------|:------|:------------------|
| Satır 257 | `@tbl-istatistik 'te` → PDF'te "Tablo 3 ’te" (fazladan boşluk) | `@tbl-istatistik’te` |
| Satır 137 | "Bu nedenle yumuşak koşul deney düzeneğinin belirgin koşul kadar yeri sabit bir sert gölge sınırı yoktur" — cümle yapısı bozuk | "Bu nedenle yumuşak gölge koşulunda, belirgin gölge koşulundaki gibi konumu sabit keskin bir gölge sınırı bulunmamaktadır." |
| Satır 295 | Paragrafın son cümlesi ilk cümleyi tekrar ediyor ("Bu örneklemde yerel eşikleme yöntemleri de düşük ortalama CER değerleri üretmiştir.") | Son cümle silinebilir. |
| Satır 137, 291, 310, 316 | "Tablo 1", "Şekil 3", "Tablo 3", "bkz. 3.3" elle yazılmış | Doğru; ancak tutarlılık için `@tbl-veri`, `@fig-nitel`, `@tbl-istatistik`, `@sec-...` kullanılabilir. |
| Çeşitli | Sayfa kimlikleri bazen kod biçiminde (`` `S03–S10` ``), bazen düz metin | Tek biçime getirilmesi önerilir (düz metin). |
| Word betiği | İngilizce literatür paragrafı "Recent smartphone-document and OCR studies ... (Burie et al., 2015)" — 2015 için "recent" uygun değil; Türkçe metinde bu ifade yok | "Smartphone-document and OCR studies also highlight..." |
| `references_kisa.bib` | `tesseract2024` girdisinde yıl/erişim tarihi yok → kaynakçada "t.y./n.d." | `urldate` ve (varsa) `year` eklenmeli; anahtar adı da yanıltıcı. |
| Özet uzunluğu | TR özet ≈ 391, EN özet ≈ 442 kelime | Çoğu dergi 150–300 kelime sınırı koyar; dergi kuralına göre kısaltılmalı. |
| Ana metin | ≈ 4.250 kelime (özet, tablo ve kaynakça hariç) | Kısa makale sınırına göre kontrol edilmeli. |

---

## 6. Yeniden Üretilebilirlik ve Depo Bulguları

### 6.1 README'de Eksik Adım (Önemli)

README'deki yeniden üretim sırası `run_ocr_eval.py` betiğini içermiyor. Ancak:
- `data/ocr_gt.csv` (kaynak metinler) yalnızca bu betik tarafından üretiliyor ve `run_single_image_ocr.py` ile `run_short_stats.py` buna bağımlı.
- Sınırlılıklarda atıf yapılan `data/ocr_results.csv` de bu betikle üretiliyor.

**Öneri:** `py scripts/run_ocr_eval.py` adımı `run_dev_parameter_grid.py` sonrasına eklenmeli.

### 6.2 Kısa Makalede Kullanılmayan / Üreticisi Olmayan CSV'ler

Aşağıdaki dosyaları depodaki hiçbir betik üretmiyor ve kısa makale kullanmıyor (uzun sürümden kalma):

`alignment_sensitivity.csv`, `alignment_stats.csv`, `pixel_metrics.csv`, `pixel_metrics_4b.csv`, `roi_otsu_diagnostics.csv`, `runtime_stats.csv`, `sigma_sensitivity.csv`, `statistical_tests.csv`

Hakem depoyu incelediğinde "bu dosyalar nasıl üretildi?" sorusu doğabilir. **Öneri:** Ya kaldırılmalı ya da README'de "önceki genişletilmiş analizden ek çıktılar; kısa makalede kullanılmamıştır" notuyla belgelenmeli.

### 6.3 Küçük Notlar

- Sistemde varsayılan `py` Python 3.14'tür ve `pytesseract` içermiyor; README'deki komutlar `py -3.12 ...` olarak yazılırsa belirsizlik ortadan kalkar.
- `run_ocr_eval.py` içindeki "identical to makale.qmd" yorumu eski dosya adına işaret ediyor.
- Çalışma kopyasındaki tek değişiklik (EN özet girintisi) zararsızdır; commit edilebilir.
- Kalıcı arşiv için GitHub deposunun Zenodo ile DOI alınması, veri erişilebilirliği beyanını güçlendirir (birçok dergi kalıcı tanımlayıcı istemektedir).

---

## 7. Dergi Teslimi İçin Kontrol Listesi

| Öğe | Durum |
|:----|:-----:|
| Başlık (TR/EN) | ✅ |
| Yapılandırılmış özet (Amaç/Yöntem/Bulgular/Sonuç) TR + EN | ✅ (uzunluk dergiye göre kontrol edilmeli) |
| Anahtar kelimeler (5) | ✅ |
| Yazar bilgileri ve kurum | ✅ |
| ORCID numaraları | ❌ Word çıktısında yok |
| Etik, finansman, çıkar çatışması beyanları | ✅ |
| Yazar katkıları | ✅ (dergi CRediT istiyorsa uyarlanmalı) |
| Veri ve kod erişilebilirliği | ✅ (Zenodo DOI önerilir) |
| Yapay zekâ kullanım beyanı | ✅ |
| Kaynakça (APA 7) | ✅ (`tesseract2024` erişim tarihi eksik) |
| Şekiller 300 dpi | ✅ |
| Received/Accepted/Published alanları | Dergi tarafından doldurulacak |
| Hedef dergi yazım kuralları (kelime sınırı, dil, şablon) | ❓ Bilgi gerekli |
| Kapak mektubu (cover letter) | ❌ Henüz yok |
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
| 10 | README: `run_ocr_eval.py` adımı, `py -3.12`, şablon yolu ve kullanılmayan CSV'lerin açıklaması | ✅ |

### Teslimden Önce Kalan İşler

- Yazarların ORCID numaralarını `scripts/build_kisaversion_dergiword.py` başındaki `ORCID_*` değişkenlerine girip Word çıktısını yeniden üretmek.
- iThenticate benzerlik kontrolü (dergi sıfır tolerans uyguluyor).
