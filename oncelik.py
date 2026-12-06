"""Akıllı önceliklendirme: açıklanabilir, kural tabanlı ÖNERİ (karar değildir).

Streamlit'e bağımlı değildir; bağımsız test edilebilir.
- Yalnızca olay türüne bakmaz: tekrar, devam durumu, tehdit, acil destek ihtiyacı ve
  metin sinyali birlikte değerlendirilir.
- Eksik/çelişkili bilgi düşük risk sayılmaz; en az "Sarı" ve insan incelemesi önerilir.
- Hiçbir kaydı silmez, gizlemez veya kapatmaz. Yetkili kişi nihai önceliği ayrıca belirler.
"""
from __future__ import annotations

from dataclasses import dataclass, field

KURAL_SURUMU = "oncelik-1.0"

# Düşükten yükseğe. Yeşil bilerek kullanılmaz (yalnız süreç tamamlandı göstergesidir).
SEVIYELER = ("Mavi", "Sarı", "Turuncu", "Kırmızı")
SEVIYE_SIRASI = {s: i for i, s in enumerate(SEVIYELER)}
SEVIYE_ACIKLAMA = {
    "Kırmızı": "Acil insan değerlendirmesi",
    "Turuncu": "Yüksek öncelik",
    "Sarı": "Öncelikli inceleme",
    "Mavi": "Standart inceleme / destek",
}
SEVIYE_SINIF = {"Kırmızı": "pri-red", "Turuncu": "pri-orange", "Sarı": "pri-yellow", "Mavi": "pri-blue"}

EVET_HAYIR = ("Emin değilim", "Evet", "Hayır")  # form seçenekleri (ilk değer varsayılan)

# Mevcut veritabanı değerleri değiştirilmez; kurallar için gruba eşlenir.
TUR_GRUBU = {
    "Fiziksel zorbalık şüphesi": "fiziksel",
    "Hakaret veya alay": "sozel",
    "Dışlama": "sosyal",
    "Dijital zorbalık": "dijital",
    "Tehdit": "tehdit",
    "Diğer": "diger",
}
TEKRARLI = ("Birkaç kez oldu", "Sık sık / sürekli oluyor")

# Gerekçe metinleri sabittir (çeviri sözlüğünde karşılıkları vardır).
G_ACIL_DESTEK = "Bildirimde şu anda acil yetişkin desteği gerektiği belirtildi."
G_ACIL_SINYAL = "Metinde kendine zarar verme, silah veya ciddi tehlike sinyali var."
G_DEVAM_TEHDIT = "Tehdit veya fiziksel zarar içeren olayın hâlâ devam ettiği belirtildi."
G_FIZIKSEL_TEKRAR = "Fiziksel temas veya zorbalık tekrarlanıyor."
G_FIZIKSEL_DEVAM = "Fiziksel olayın hâlâ devam ettiği belirtildi."
G_FIZIKSEL_TEK = "Tek seferlik fiziksel olay bildirildi; otomatik olarak acil sayılmadı."
G_TEHDIT = "Tehdit veya zorlama bildirildi."
G_DIJITAL_CIDDI = "Dijital ortamda ifşa, hedef gösterme veya tehdit sinyali var."
G_TEKRAR = "Sözel, sosyal veya dijital zorbalık tekrarlanıyor."
G_DEVAM = "Olayın hâlâ devam ettiği belirtildi."
G_SINYAL_YUKSEK = "Metin sinyali yüksek; yetkili incelemesi gerekir."
G_SINYAL_ORTA = "Metin sinyali orta düzeyde."
G_EKSIK = "Bilgi eksik veya belirsiz; düşük risk varsayılmadı, insan incelemesi önerilir."
G_CELISKI = "Verilen bilgiler birbiriyle çelişiyor; insan incelemesi önerilir."
G_ESKI_KAYIT = "Eski kayıt: devam durumu ve acil destek bilgisi toplanmamış."
G_STANDART = "Belirgin risk göstergesi yok; standart inceleme ve destek önerilir. Bu, bildirimin önemsiz olduğu anlamına gelmez."

GEREKCELER = (G_ACIL_DESTEK, G_ACIL_SINYAL, G_DEVAM_TEHDIT, G_FIZIKSEL_TEKRAR, G_FIZIKSEL_DEVAM, G_FIZIKSEL_TEK,
              G_TEHDIT, G_DIJITAL_CIDDI, G_TEKRAR, G_DEVAM, G_SINYAL_YUKSEK, G_SINYAL_ORTA, G_EKSIK, G_CELISKI,
              G_ESKI_KAYIT, G_STANDART)


@dataclass
class Oneri:
    seviye: str = "Mavi"
    gerekceler: list[str] = field(default_factory=list)
    surum: str = KURAL_SURUMU

    def yukselt(self, seviye: str, gerekce: str) -> None:
        if SEVIYE_SIRASI[seviye] > SEVIYE_SIRASI[self.seviye]:
            self.seviye = seviye
        if gerekce not in self.gerekceler:
            self.gerekceler.append(gerekce)

    @property
    def gerekce_metni(self) -> str:
        return " | ".join(self.gerekceler)


def _kat_kumesi(kategoriler) -> set[str]:
    if isinstance(kategoriler, str):
        return {k.strip() for k in kategoriler.split(",") if k.strip()}
    return {str(k).strip() for k in (kategoriler or ()) if str(k).strip()}


def oncelik_oner(*, olay_turu: str, tekrar_durumu: str = "", devam_durumu: str = "", acil_destek: str = "",
                 metin_sinyali: str = "Sinyal yok", kategoriler=()) -> Oneri:
    """Kural tabanlı öncelik önerisi ve gerekçeleri. Karar değil, insan değerlendirmesine destektir."""
    o = Oneri()
    grup = TUR_GRUBU.get(olay_turu, "diger")
    kat = _kat_kumesi(kategoriler)
    tekrarli = tekrar_durumu in TEKRARLI
    devam = devam_durumu == "Evet"
    tehdit_var = grup == "tehdit" or "tehdit" in kat
    eski_kayit = not devam_durumu and not acil_destek

    # --- Kırmızı: devam eden ciddi güvenlik riski / acil yetişkin desteği
    if acil_destek == "Evet":
        o.yukselt("Kırmızı", G_ACIL_DESTEK)
    if "acil" in kat or metin_sinyali == "Acil":
        o.yukselt("Kırmızı", G_ACIL_SINYAL)
    if devam and (tehdit_var or (grup == "fiziksel" and tekrarli)):
        o.yukselt("Kırmızı", G_DEVAM_TEHDIT)

    # --- Turuncu: tekrarlanan fiziksel temas, ciddi tehdit, ciddi dijital hedef gösterme
    if grup == "fiziksel":
        if tekrarli:
            o.yukselt("Turuncu", G_FIZIKSEL_TEKRAR)
        elif devam:
            o.yukselt("Turuncu", G_FIZIKSEL_DEVAM)
        else:
            o.yukselt("Sarı", G_FIZIKSEL_TEK)
    if tehdit_var:
        o.yukselt("Turuncu", G_TEHDIT)
    if grup == "dijital" and ("dijital" in kat or tehdit_var):
        o.yukselt("Turuncu", G_DIJITAL_CIDDI)
    if metin_sinyali == "Yüksek":
        o.yukselt("Turuncu", G_SINYAL_YUKSEK)

    # --- Sarı: tekrarlayan sözel/sosyal/dijital zorbalık
    if grup in ("sozel", "sosyal", "dijital", "diger") and tekrarli:
        o.yukselt("Sarı", G_TEKRAR)
    if devam:
        o.yukselt("Sarı", G_DEVAM)
    if metin_sinyali == "Orta":
        o.yukselt("Sarı", G_SINYAL_ORTA)

    # --- Eksik / çelişkili bilgi: düşük risk varsayma
    if eski_kayit:
        o.yukselt("Sarı", G_ESKI_KAYIT)
    elif "Emin değilim" in (devam_durumu, acil_destek) or tekrar_durumu == "Emin değilim" or grup == "diger":
        o.yukselt("Sarı", G_EKSIK)
    if devam and tekrar_durumu == "Bir kez oldu" and acil_destek != "Evet":
        o.yukselt("Sarı", G_CELISKI)

    if not o.gerekceler:
        o.gerekceler.append(G_STANDART)
    return o


def kayit_icin_oneri(k: dict) -> Oneri:
    """Veritabanı satırından öneri üretir (eski kayıtlar için ekranda hesaplanır, DB'ye yazılmaz)."""
    return oncelik_oner(
        olay_turu=k.get("olay_turu", ""), tekrar_durumu=k.get("tekrar_durumu", ""),
        devam_durumu=k.get("devam_durumu", "") or "", acil_destek=k.get("acil_destek", "") or "",
        metin_sinyali=k.get("oncelik", "Sinyal yok") or "Sinyal yok", kategoriler=k.get("kategoriler", ""),
    )


def etkin_oncelik(k: dict) -> str:
    """Yetkilinin nihai önceliği varsa onu, yoksa güncel alanlardan hesaplanan öneriyi döndürür."""
    nihai = k.get("nihai_oncelik") or ""
    if nihai in SEVIYE_SIRASI:
        return nihai
    return kayit_icin_oneri(k).seviye
