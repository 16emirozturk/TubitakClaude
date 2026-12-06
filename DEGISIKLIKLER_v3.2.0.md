# Güvenli Okul v3.2.0 — Akıllı önceliklendirme, güvenli geri yükleme, çeviri düzeltmeleri

## Bulunan hatalar ve düzeltmeleri
| # | Hata | Düzeltme |
|---|---|---|
| 1 | Yedekten geri yükleme mevcut veritabanını kopyalamadan eziyordu; eski şemalı yedek yüklenince yeni bildirim, istatistik ve Etki Merkezi `OperationalError` veriyordu. | Üzerine yazmadan önce `*.pre-restore.bak` tam kopyası alınır; ardından şema göçü yeniden çalışır. Daha yeni şemalı yedek reddedilir. |
| 2 | Sütun/form içindeki `c1.metric`, `c2.selectbox` vb. çevrilmiyordu ("Toplam kayıt" İngilizcede Türkçe kalıyordu). | Çeviri katmanı Streamlit `DeltaGenerator` yöntemlerine de uygulanır. |
| 3 | KVKK saklama metni, Trend seçenekleri, Kurucu giriş açıklaması, test listesi, takvim, kenar çubuğu vb. Türkçe kalıyordu. | ~120 yeni çeviri girdisi (TR/EN/DE/FR/ES/AR/AZ). Kısa etiketler yalnızca tam eşleşmede çevrilir; uzun cümlelerin içinde yarım çeviri oluşmaz. |
| 4 | Bildirime sorumlu öğretmen/yetkili atanamıyordu. | `sorumlu_kisi` sütunu; kalıcı kayıt + işlem geçmişi. |
| 5 | "Bildirim türü" filtresi anonim/kimlikli ayrımını süzüyordu. | Olay türü filtresi eklendi; eski filtre "Kimlik durumu" adıyla korundu. |
| 6 | İstatistik ve PDF demo kayıtlarını ayırmıyordu. | Demo sayısı ekranda, istatistikte ve PDF'te açıkça belirtilir. |
| 7 | 24 saat SLA iki ekranda farklı hesaplanıyordu (`>` / `>=`). | Tek kural: `db.sla_gecikmis_mi()` (≥ 24 saat, "İnceleme bekliyor"). |
| 8 | Arapça PDF'te "Güvenli Okul" ve "·" görünmüyordu (Arapça fontta Latin glif yok). | Latin parçalar DejaVu ile yazılır; Arapça paragraflar sağa hizalı. |
| 9 | Dil seçicide dil adları seçili dile çevriliyordu. | Dil adları her zaman kendi dilinde gösterilir. |
| 10 | "Güvenli kullanım" sayfası olmayan `tools/parola_hash.py` dosyasını gösteriyordu. | `olustur_secrets.py` olarak düzeltildi. |
| 11 | Kurucu ekranında bireysel bildirim görmüyor ama DB yedeğinde açıklamalar var; bu belirtilmiyordu. | Yedekleme sayfasına açık uyarı eklendi. |

## Yeni: Akıllı önceliklendirme (`oncelik.py`)
- Seviyeler: **Kırmızı** (acil insan değerlendirmesi), **Turuncu** (yüksek), **Sarı** (öncelikli inceleme), **Mavi** (standart inceleme/destek). Yeşil öncelik olarak kullanılmaz.
- Girdiler birlikte değerlendirilir: olay türü, tekrar, devam durumu, tehdit, acil yetişkin desteği, metin sinyali.
- Fiziksel olay tek seferse otomatik Kırmızı olmaz (Sarı). Dijital zorbalık otomatik düşük sayılmaz.
- Eksik/"Emin değilim"/çelişkili bilgi → en az Sarı + "insan incelemesi önerilir" gerekçesi. Eski kayıtlar da en az Sarı.
- Her önerinin gerekçe listesi gösterilir. Öneri (`oncelik_onerisi`) ve yetkilinin nihai önceliği (`nihai_oncelik`) ayrı saklanır; her değişiklik işlem geçmişine yazılır.
- Hiçbir kayıt öneri yüzünden silinmez, gizlenmez veya kapatılmaz. Öğrenci ekranında öncelik gösterilmez.
- Bildirim formuna 2 isteğe bağlı soru: "Olay hâlâ devam ediyor mu?" ve "Şu anda bir yetişkinin acil desteğine ihtiyaç var mı?" (varsayılan: Emin değilim).
- Ek bilgi geldiğinde öneri yeniden hesaplanır ve değişiklik geçmişe yazılır.
- Mevcut olay türü değerleri değiştirilmedi; kurallar içinde eşlenir (Hakaret veya alay → sözel, Dışlama → sosyal, Fiziksel zorbalık şüphesi → fiziksel, Tehdit → tehdit/zorlama, Dijital zorbalık, Diğer).

## Yönetim paneli
- Öneri kartı (seviye + gerekçe + nihai karar), nihai öncelik seçimi, değişiklik gerekçesi, sorumlu kişi alanı.
- Filtreler: öncelik seviyesi, olay türü, tarih (mevcut), durum, birim, kimlik durumu, "yalnızca 24 saati aşanlar"; aramada sorumlu kişi.
- Günlük özet: açık Kırmızı/Turuncu, 24 saati aşan bekleyen, demo kayıt notu. Kayıt listesinde DEMO etiketi.
- İstatistik: öncelik seviyesi dağılımı + nihai önceliği belirlenen kayıt sayısı. Etki Merkezi ve diğer sayfalar korundu.
- Not: "Akıllı Yönetim Çalışma Alanı" adlı bir bölüm v3.1.7 kodunda yoktu; yeni ad altında ayrı sayfa açılmadı, özellikler mevcut "Bildirim inceleme" sayfasına eklendi.

## Veritabanı
- Şema sürümü 2 → 3. Yalnızca `ALTER TABLE ... ADD COLUMN` (sorumlu_kisi, devam_durumu, acil_destek, oncelik_onerisi, oncelik_gerekcesi, oncelik_kural_surumu, nihai_oncelik). Veri silinmez, tablo düşürülmez.
- `durum_ve_birim_guncelle()` eski çağrı biçimiyle uyumlu; yeni alanlar isteğe bağlı anahtar kelimeli parametre.

## Korunanlar
Mimari, sayfa adları, Yönetici/Kurucu ayrı girişleri ve rol matrisi, 30 dk zaman aşımı, 5 hatalı denemede 5 dk kilit, sistem geneli 15 dk/20 deneme sınırı, PBKDF2 Secrets, maskeleme, anonim kota, Etki Merkezi, PDF font yedekleri, logo ve tasarım.

## v3.2.1 — Secrets parola özeti düzeltmesi
- Yönetici/Kurucu `password_hash` değeri artık yapıştırma bozulmalarına toleranslı: görünmez karakterler, satır bölünmesi, boşluk, düz/akıllı tırnak, `password_hash =` öneki, sondaki virgül otomatik temizlenir.
- Hâlâ geçersizse giriş ekranı hangi bölümde ve NEDEN geçersiz olduğunu gösterir (yer tutucu, parola yazılmış, özet kesilmiş, `...` karışmış vb.). Özetin kendisi ekranda gösterilmez.
- 2 yeni test eklendi.
