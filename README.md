# STM32 ve Kamera Tabanlı QR Kodlu Akıllı Erişim Sistemi

Bu proje, Algoritma ve Programlama dersi kapsamında geliştirilmiş; görüntü işleme, gömülü sistem (STM32) haberleşmesi ve NoSQL veritabanı işlemlerini birleştiren bir erişim kontrol sistemidir.

## Proje Bileşenleri
* **Kamera & Görüntü İşleme (OpenCV):** Bilgisayar kamerasından canlı görüntü alınır ve QR kod tespiti yapılır.
* **NoSQL Veritabanı (TinyDB):** Yetkili kullanıcı bilgileri JSON tabanlı NoSQL veritabanından okunur; her giriş/red denemesi tarih ve saat bilgisiyle veritabanına kaydedilir.
* **STM32 (NUCLEO-F401RE):** Python ile UART (115200 baud) üzerinden çift yönlü haberleşir. Yetkili QR kodda dahili yeşil LED'i (PA5) 2 saniye yakıp onay mesajı döner; yetkisiz kodda LED'i 3 kez hızlıca yakıp söndürerek red mesajı döner.
* **Sanal Ortam:** Proje bağımlılıkları `venv` ve `requirements.txt` ile izole edilmiştir.

## Kurulum ve Çalıştırma

1. Sanal ortamı oluşturun ve aktif edin:
   ```bash
   python -m venv venv
   .\venv\Scripts\Activate.ps1