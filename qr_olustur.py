import qrcode

# 1. Veritabanında kayıtlı YETKİLİ QR kod
qr_yetkili = qrcode.make("KART_001")
qr_yetkili.save("qr_yetkili.png")

# 2. Veritabanında kayıtlı OLMAYAN (YETKİSİZ) QR kod
qr_yetkisiz = qrcode.make("KART_999")
qr_yetkisiz.save("qr_yetkisiz.png")

print("Test QR kodlari olusturuldu: qr_yetkili.png ve qr_yetkisiz.png")