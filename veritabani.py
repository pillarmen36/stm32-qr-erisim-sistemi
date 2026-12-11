from tinydb import TinyDB, Query
from datetime import datetime

# NoSQL veritabanını açar (veritabani.json yoksa otomatik oluşturur)
db = TinyDB("veritabani.json", encoding="utf-8", indent=4, ensure_ascii=False)

# Veritabanı içinde 2 ayrı NoSQL koleksiyonu (tablosu) tanımlıyoruz
yetkililer_tablosu = db.table("yetkililer")
kayitlar_tablosu = db.table("giris_kayitlari")


def varsayilan_yetkilileri_yukle():
    """Veritabanı boşsa test için örnek yetkili kişileri ekler."""
    if len(yetkililer_tablosu) == 0:
        yetkililer_tablosu.insert({
            "qr_kod": "KART_001",
            "ad_soyad": "Yetkili Kullanici 1",
            "rol": "Yonetici"
        })
        yetkililer_tablosu.insert({
            "qr_kod": "KART_002",
            "ad_soyad": "Yetkili Kullanici 2",
            "rol": "Ogrenci"
        })
        print("[NoSQL] Örnek yetkili kullanıcılar veritabanına eklendi.")


def yetki_kontrol_et(qr_metni):
    """Verilen QR metnini NoSQL veritabanında arar (OKUMA işlemi)."""
    Kullanici = Query()
    sonuc = yetkililer_tablosu.search(Kullanici.qr_kod == qr_metni)
    if sonuc:
        return sonuc[0]  # Kişi bulunduysa bilgilerini döndür
    return None          # Bulunamadıysa None döndür


def giris_kaydi_ekle(qr_metni, durum, ad_soyad="Bilinmiyor", stm32_yaniti="-"):
    """Her QR okutma denemesini tarih/saat ile kaydeder (YAZMA işlemi)."""
    kayit = {
        "tarih_saat": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "qr_kod": qr_metni,
        "ad_soyad": ad_soyad,
        "durum": durum,
        "stm32_yaniti": stm32_yaniti
    }
    kayitlar_tablosu.insert(kayit)
    return kayit


def son_kayitlari_oku(adet=5):
    """Veritabanındaki son giriş denemelerini okur (OKUMA işlemi)."""
    tum_kayitlar = kayitlar_tablosu.all()
    return tum_kayitlar[-adet:]


# Bu dosya doğrudan çalıştırıldığında NoSQL'in çalıştığını test eder
if __name__ == "__main__":
    varsayilan_yetkilileri_yukle()

    # 1. Test: Yetkili QR sorgulama
    kisi = yetki_kontrol_et("KART_001")
    print("Yetkili sorgu sonucu:", kisi)

    # 2. Test: Örnek giriş kaydı yazma
    giris_kaydi_ekle("KART_001", "ONAYLANDI", kisi["ad_soyad"], "TEST_OK")

    # 3. Test: Kayıtları geri okuma
    print("Son kayıtlar:", son_kayitlari_oku())