import cv2
import serial
import time
import veritabani as db
import oto_giris

# --- AYARLAR ---
COM_PORT = "COM3"
BAUD_RATE = 115200
BEKLEME_SURESI = 5.0


def stm32_baglan():
    try:
        ser = serial.Serial(COM_PORT, BAUD_RATE, timeout=2)
        time.sleep(1.5)
        ser.reset_input_buffer()
        print(f"[STM32] {COM_PORT} portuna başarıyla bağlandı.")
        return ser
    except Exception as hata:
        print(f"[HATA] STM32'ye bağlanılamadı ({COM_PORT}): {hata}")
        return None


def stm32_komut_gonder(ser, komut):
    if ser is None:
        return "BAGLANTI_YOK"

    ser.reset_input_buffer()
    ser.write(komut.encode("utf-8"))

    yanit = ser.readline().decode("utf-8", errors="ignore").strip()
    return yanit if yanit else "YANIT_ALINAMADI"


def main():
    db.varsayilan_yetkilileri_yukle()
    ser = stm32_baglan()

    kamera = cv2.VideoCapture(0)
    if not kamera.isOpened():
        print("[HATA] Kamera açılamadı!")
        if ser:
            ser.close()
        return

    qr_okuyucu = cv2.QRCodeDetector()

    son_okuma_zamani = 0
    ekran_mesaji = "QR Kod Bekleniyor..."
    ekran_rengi = (255, 255, 255)

    print("\n--- SİSTEM HAZIR ---")
    print("Yetkili QR okutulduğunda yeşil LED yanacak ve Chrome'da Giriş butonuna basılacak.")
    print("Son NoSQL kayıtları için 'k', çıkmak için 'q' tuşuna basın.\n")

    while True:
        basarili, kare = kamera.read()
        if not basarili:
            print("[HATA] Kameradan görüntü alınamadı.")
            break

        qr_metni, noktalar, _ = qr_okuyucu.detectAndDecode(kare)

        if noktalar is not None:
            noktalar = noktalar.astype(int)
            cv2.polylines(kare, [noktalar], True, ekran_rengi, 3)

        su_an = time.time()

        if qr_metni and (su_an - son_okuma_zamani > BEKLEME_SURESI):
            son_okuma_zamani = su_an
            print(f"\n[KAMERA] Okunan QR: {qr_metni}")

            kisi = db.yetki_kontrol_et(qr_metni)

            if kisi:
                ad_soyad = kisi["ad_soyad"]
                print(f"[NoSQL] Yetkili bulundu: {ad_soyad} ({kisi['rol']})")

                # 1) STM32'ye '1' gönder (Yeşil LED yanar)
                stm_cevap = stm32_komut_gonder(ser, "1")
                print(f"[STM32] Karttan gelen yanıt: {stm_cevap}")

                # 2) NoSQL'e kaydet
                db.giris_kaydi_ekle(qr_metni, "ONAYLANDI", ad_soyad, stm_cevap)

                ekran_mesaji = f"ONAYLANDI: {ad_soyad}"
                ekran_rengi = (0, 255, 0)

                # 3) Chrome'u öne getirip mavi Giriş butonuna bas
                oto_giris.ege_ders_giris_yap()
                son_okuma_zamani = time.time()
            else:
                print("[NoSQL] Kayıt bulunamadı -> YETKİSİZ ERİŞİM!")

                stm_cevap = stm32_komut_gonder(ser, "0")
                print(f"[STM32] Karttan gelen yanıt: {stm_cevap}")

                db.giris_kaydi_ekle(qr_metni, "REDDEDILDI", "Bilinmiyor", stm_cevap)

                ekran_mesaji = f"YETKISIZ QR: {qr_metni}"
                ekran_rengi = (0, 0, 255)

        if su_an - son_okuma_zamani > BEKLEME_SURESI:
            ekran_mesaji = "QR Kod Bekleniyor..."
            ekran_rengi = (255, 255, 255)

        cv2.rectangle(kare, (0, 0), (640, 45), (30, 30, 30), -1)
        cv2.putText(
            kare,
            ekran_mesaji,
            (15, 30),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.75,
            ekran_rengi,
            2
        )

        cv2.imshow("STM32 QR Erisim Sistemi (Cikis: Q | Kayitlar: K)", kare)

        tus = cv2.waitKey(1) & 0xFF
        if tus == ord("q"):
            break
        elif tus == ord("k"):
            print("\n--- NoSQL SON 5 GİRİŞ KAYDI ---")
            for kayit in db.son_kayitlari_oku(5):
                print(kayit)
            print("-------------------------------\n")

    kamera.release()
    cv2.destroyAllWindows()
    if ser:
        ser.close()
    print("[SİSTEM] Program güvenli şekilde kapatıldı.")


if __name__ == "__main__":
    main()