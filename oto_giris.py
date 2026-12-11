import os
import time
import subprocess
import webbrowser
import pyautogui
import pygetwindow as gw

# Açılacak giriş adresi
SITE_URL = "https://kimlik.ege.edu.tr/Identity/Account/Login"

# Chrome açılıp sayfa + kayıtlı şifre yüklenene kadar bekleme süresi (saniye)
# İnternet yavaşsa veya sayfa geç açılıyorsa bunu 6.0 yapabilirsin
YUKLENME_SURESI = 4.5

MANUEL_X = None
MANUEL_Y = None


def chrome_ac(url):
    """Masaüstünden senin kendi Chrome'unu (kayıtlı şifrelerinle) tam ekran açar."""
    olasi_yollar = [
        r"C:\Program Files\Google\Chrome\Application\chrome.exe",
        r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
        os.path.expandvars(r"%LOCALAPPDATA%\Google\Chrome\Application\chrome.exe"),
    ]
    for yol in olasi_yollar:
        if os.path.exists(yol):
            subprocess.Popen([yol, "--start-maximized", url])
            return
    webbrowser.open(url)


def ege_ders_giris_yap():
    """Chrome'u açar, kimlik.ege.edu.tr'ye gider ve kayıtlı bilgilerle Giriş'e basar."""
    try:
        print(f"[WEB] Chrome açılıyor: {SITE_URL}")
        chrome_ac(SITE_URL)

        # Chrome'un açılması ve sayfanın şifreyi otomatik doldurması için bekle
        time.sleep(YUKLENME_SURESI)

        # Açılan Chrome penceresini bul
        pencere = None
        for _ in range(10):
            pencereler = gw.getWindowsWithTitle("Tek şifre")
            if not pencereler:
                pencereler = gw.getWindowsWithTitle("Chrome")
            if pencereler:
                pencere = pencereler[0]
                break
            time.sleep(0.5)

        if not pencere:
            print("[WEB HATA] Chrome penceresi bulunamadı!")
            return

        # Chrome'u OpenCV kamera penceresinin önüne getir ve tam ekran yap
        pyautogui.press("alt")
        time.sleep(0.1)

        if pencere.isMinimized:
            pencere.restore()
            time.sleep(0.2)

        try:
            pencere.activate()
        except Exception:
            pencere.minimize()
            time.sleep(0.2)
            pencere.restore()

        if not pencere.isMaximized:
            pencere.maximize()

        time.sleep(0.6)

        # Mavi 'Giriş' butonuna git ve tıkla
        if MANUEL_X is not None and MANUEL_Y is not None:
            buton_x, buton_y = MANUEL_X, MANUEL_Y
        else:
            genislik, yukseklik = pyautogui.size()
            buton_x = int(genislik * 0.885)
            buton_y = int(yukseklik * 0.665)

        print(f"[WEB] Mavi Giriş butonuna tıklanıyor (X={buton_x}, Y={buton_y})...")
        pyautogui.moveTo(buton_x, buton_y, duration=0.4)
        pyautogui.click()
        print("[WEB] Giriş butonuna basıldı!")

    except Exception as hata:
        print(f"[WEB HATA] Otomatik giriş sırasında hata: {hata}")


if __name__ == "__main__":
    ege_ders_giris_yap()