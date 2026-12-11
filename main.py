import cv2
import serial
import time
import veritabani as db

# --- AYARLAR ---
COM_PORT = "COM3"
BAUD_RATE = 115200
BEKLEME_SURESI = 3.5  # Aynı QR kodu üst üste okumamak için saniye cinsinden bekleme


def stm32_baglan():
    """STM32 ile UART (Seri Port) bağlantısını açar."""
    try:
        ser = serial.Serial(COM_PORT, BAUD_RATE, timeout=2)
        time.sleep(1.5)  # Bağlantının oturması için kısa bekleme
        ser.reset_input_buffer()
        print(f"[STM32] {COM_PORT} portuna başarıyla bağlandı.")
        return ser
    except Exception as hata:
        print(f"[HATA] STM32'ye bağlanılamadı ({COM_PORT}): {hata}")
        print("Kontrol et: Kart USB ile takılı mı? Başka bir program COM3'ü kullanıyor mu?")
        return None


def stm32_komut_gonder(ser, komut):
    """STM32'ye '1' veya '0' gönderir ve karttan gelen cevabı okur."""
    if ser is None:
        return "BAGLANTI_YOK"

    ser.reset_input_buffer()
    ser.write(komut.encode("utf-8"))  # STM32'ye veriyi gönder

    # STM32'den geri gelen onay/red mesajını oku
    yanit = ser.readline().decode("utf-8", errors="ignore").strip()
    return yanit if yanit else "YANIT_ALINAMADI"


def main():
    # 1. NoSQL veritabanını hazırla
    db.varsayilan_yetkilileri_yukle()

    # 2. STM32 bağlantısını başlat
    ser = stm32_baglan()

    # 3. Bilgisayar kamerasını aç (0 = varsayılan kamera)
    kamera = cv2.VideoCapture(0)
    if not kamera.isOpened():
        print("[HATA] Kamera açılamadı!")
        if ser:
            ser.close()
        return

    qr_okuyucu = cv2.QRCodeDetector()

    son_okuma_zamani = 0
    ekran_mesaji = "QR Kod Bekleniyor..."
    ekran_rengi = (255, 255, 255)  # Beyaz

    print("\n--- SİSTEM HAZIR ---")
    print("Kameraya QR kod gösterin.")
    print("Son NoSQL kayıtlarını görmek için 'k' tuşuna, çıkmak için 'q' tuşuna basın.\n")

    while True:
        basarili, kare = kamera.read()
        if not basarili:
            print("[HATA] Kameradan görüntü alınamadı.")
            break

        # Görüntü içinde QR kod ara
        qr_metni, noktalar, _ = qr_okuyucu.detectAndDecode(kare)

        # QR kodun etrafına kutu çiz
        if noktalar is not None:
            noktalar = noktalar.astype(int)
            cv2.polylines(kare, [noktalar], True, ekran_rengi, 3)

        su_an = time.time()

        # QR metni okunduysa ve bekleme süresi dolduysa işlem yap
        if qr_metni and (su_an - son_okuma_zamani > BEKLEME_SURESI):
            son_okuma_zamani = su_an
            print(f"\n[KAMERA] Okunan QR: {qr_metni}")

            # 1) NoSQL veritabanından OKUMA yap
            kisi = db.yetki_kontrol_et(qr_metni)

            if kisi:
                # YETKİLİ KİŞİ
                ad_soyad = kisi["ad_soyad"]
                print(f"[NoSQL] Yetkili bulundu: {ad_soyad} ({kisi['rol']})")

                # 2) STM32'ye '1' gönder ve cevabını al
                stm_cevap = stm32_komut_gonder(ser, "1")
                print(f"[STM32] Karttan gelen yanıt: {stm_cevap}")

                # 3) NoSQL veritabanına YAZMA yap
                db.giris_kaydi_ekle(qr_metni, "ONAYLANDI", ad_soyad, stm_cevap)

                ekran_mesaji = f"ONAYLANDI: {ad_soyad}"
                ekran_rengi = (0, 255, 0)  # Yeşil
            else:
                # YETKİSİZ KİŞİ
                print("[NoSQL] Kayıt bulunamadı -> YETKİSİZ ERİŞİM!")

                # 2) STM32'ye '0' gönder ve cevabını al
                stm_cevap = stm32_komut_gonder(ser, "0")
                print(f"[STM32] Karttan gelen yanıt: {stm_cevap}")

                # 3) NoSQL veritabanına YAZMA yap
                db.giris_kaydi_ekle(qr_metni, "REDDEDILDI", "Bilinmiyor", stm_cevap)

                ekran_mesaji = f"YETKISIZ QR: {qr_metni}"
                ekran_rengi = (0, 0, 255)  # Kırmızı

        # 3.5 saniye geçince ekrandaki yazıyı normale döndür
        if su_an - son_okuma_zamani > BEKLEME_SURESI:
            ekran_mesaji = "QR Kod Bekleniyor..."
            ekran_rengi = (255, 255, 255)

        # Kamera penceresinin üstüne durum yazısı ekle
        cv2.rectangle(kare, (0, 0), (640, 45), (30, 30, 30), -1)
        cv2.putText(
            kare,
            ekran_mesaji,
            (15, 30),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.8,
            ekran_rengi,
            2
        )

        cv2.imshow("STM32 QR Erisim Sistemi (Cikis: Q | Kayitlar: K)", kare)

        tus = cv2.waitKey(1) & 0xFF
        if tus == ord("q"):
            break
        elif tus == ord("k"):
            # Sınıfta hocaya NoSQL okumasını canlı göstermek için kısayol
            print("\n--- NoSQL SON 5 GİRİŞ KAYDI ---")
            for kayit in db.son_kayitlari_oku(5):
                print(kayit)
            print("-------------------------------\n")

    # Kapanırken kamera ve seri portu temizce serbest bırak
    kamera.release()
    cv2.destroyAllWindows()
    if ser:
        ser.close()
    print("[SİSTEM] Program güvenli şekilde kapatıldı.")


if __name__ == "__main__":
    main()