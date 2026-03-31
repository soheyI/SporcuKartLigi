import os
from classes.oyunyonetici import OyunYonetici

os.chdir(os.path.dirname(os.path.abspath(__file__)))

oyun = OyunYonetici()
oyun.baslat()

print("\n=== İlk 8 Tur Testi ===\n")

for i in range(8):
    sonuc = oyun.tur_baslat()
    print(f"Tur {i+1}: {sonuc}")
    print(f"Skor → Kullanıcı: {oyun.kullanici.skor} | Bilgisayar: {oyun.bilgisayar.skor}")
    print(f"Moral → Kullanıcı: {oyun.kullanici.moral} | Bilgisayar: {oyun.bilgisayar.moral}\n")

print("Oyun durumu:", "Bitti" if oyun.oyun_bitti_mi() else "Devam ediyor...")