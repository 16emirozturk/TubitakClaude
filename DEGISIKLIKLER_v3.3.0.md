# v3.3.0 — Risk puanı, otomatik özet ve 3 sekmeli yönetim paneli

**Önemli:** Bu özellikler yapay zekâ modeli DEĞİL, saf Python kural/anahtar kelime eşleştirmesidir. Dış servis, API anahtarı, ek kütüphane ve maliyet yoktur. Arayüz bunu açıkça belirtir. Altyapı Flask değil Streamlit olarak korunmuştur.

## Yeni
- `risk_analizi.py`: Risk puanı (1–10), kısa özet, spam/test tespiti, sekme ayırma. Kural sürümü `risk-1.0`.
- Puan: kritik ifadeler (intihar, bıçak, silah…) ≥9; yüksek (tehdit, dövme, şantaj, taciz…) ≥6; orta (zorbalık, alay, dışlama, yardım, acil…) ≥3. Olay türü, tekrar sıklığı, "devam ediyor", "acil destek" ve mevcut hakaret algılayıcısı puanı ayarlar.
- Özet: ilk cümle (kısaysa ikinci cümle eklenir, en fazla 180 karakter); yoksa anahtar kelimelerden.
- Kayıt sırasında puan, özet ve spam durumu veritabanına yazılır (şema v4: `risk_puani`, `ai_ozet`, `spam_durumu`, `spam_nedeni`). Eski kayıtlar açılışta bozulmadan taşınır; puanı olmayanlar için anlık hesaplanır.
- Yönetim paneli sekmeleri: **Acil / Öncelikli**, **Genel Bildirimler**, **Spam / Karantina** (+ Denetim kaydı, Dışa aktarım).
- Karantina yalnızca görünüm ayrımıdır: kayıt silinmez, kapatılmaz; yetkili tek tıkla "Genel bildirimlere taşı" veya "Karantinaya al" yapar; her işlem geçmişe yazılır.
- Güvenlik: risk ifadesi, acil destek, "devam ediyor", Tehdit/Fiziksel zorbalık türü veya sık tekrar varsa kayıt asla spam sayılmaz. Karantinadaki kayda ek bilgiyle anlamlı içerik gelirse otomatik serbest bırakılır.
- İstatistik ve PDF: "Filtrelenen veri (karantina)" sayısı, yüksek riskli açık kayıt, risk dağılımı grafiği (karantina hariç).
- 7 dilde yeni metin çevirileri.

## Değişen davranış
- Bildirim listesinde tarih filtresi varsayılanı artık "tüm kayıtlar" (acil kaydın gizlenmemesi için).
- Yeni sıralama: "Risk puanı (yüksekten)".

## Değişmeyenler
Otomatik silme yok; Yönetici/Kurucu girişleri ayrı; mimari aynı; kullanıcı metni çevrilmez; anonimlik korunur.

## Ek düzeltme
- Trend ve ortam sayfası, az sayıda (<20) kayıt varken `_tr` yerel değişken hatasıyla çöküyordu (v3.2.x'ten kalma); düzeltildi, testi eklendi.
- "Denetim kaydı" ve "Dışa aktarım ve saklama" sekme etiketleri DE/FR/ES/AR/AZ'de İngilizce kalıyordu; çevrildi.

## Test durumu
132 otomatik test geçti (AppTest ile arayüz dahil). Yapılmayanlar: gerçek tarayıcı/mobil görsel test, canlı Streamlit Cloud testi, gerçek veriyle test (kural gereği yapılmaz). Risk kuralları sentetik metinlerle denendi; gerçek öğrenci metinlerinde doğruluğu ölçülmedi.
