# classes/veriokuyucu.py
import os
from classes.futbolcu import Futbolcu
from classes.basketbolcu import Basketbolcu
from classes.voleybolcu import Voleybolcu
import random

class VeriOkuyucu:
    def __init__(self):
        self.tum_kartlar = []

    def dosyadan_oku(self, dosya_adi="sporcular.txt"):
        self.tum_kartlar.clear()
        try:
            with open(dosya_adi, "r", encoding="utf-8") as dosya:
                satir_numarasi = 0
                for satir in dosya:
                    satir_numarasi += 1
                    satir = satir.strip()
                    if not satir or satir.startswith("#"):
                        continue
                    
                    parcalar = satir.split(";")
                    if len(parcalar) < 8:
                        print(f"Hata: Satır {satir_numarasi} eksik veri içeriyor.")
                        continue
                    
                    tur = parcalar[0].strip()
                    ad = parcalar[1].strip()
                    takim = parcalar[2].strip()
                    oz1 = int(parcalar[3])
                    oz2 = int(parcalar[4])
                    oz3 = int(parcalar[5])
                    dayaniklilik = int(parcalar[6])
                    enerji = int(parcalar[7])
                    ozel_yetenek = parcalar[8].strip() if len(parcalar) > 8 else "Yok"

                    if tur == "Futbolcu":
                        kart = Futbolcu(satir_numarasi, ad, takim, dayaniklilik, enerji, 
                                      ozel_yetenek, penalti=oz1, serbest_vurus=oz2, 
                                      kaleci_karsi_karsiya=oz3)
                    elif tur == "Basketbolcu":
                        kart = Basketbolcu(satir_numarasi, ad, takim, dayaniklilik, enerji, 
                                         ozel_yetenek, ucluk=oz1, ikilik=oz2, serbest_atis=oz3)
                    elif tur == "Voleybolcu":
                        kart = Voleybolcu(satir_numarasi, ad, takim, dayaniklilik, enerji, 
                                        ozel_yetenek, servis=oz1, blok=oz2, smac=oz3)
                    else:
                        print(f"Hata: Bilinmeyen tür {tur} - Satır {satir_numarasi}")
                        continue
                    
                    self.tum_kartlar.append(kart)

            print(f"Başarıyla {len(self.tum_kartlar)} kart yüklendi.")
            return self.tum_kartlar

        except FileNotFoundError:
            print(f"Hata: {dosya_adi} dosyası bulunamadı! Mevcut dizin: {os.getcwd()}")
            return []
        except Exception as e:
            print(f"Dosya okuma hatası: {e}")
            return []

    def kartlari_karistir_ve_dagit(self):
        random.shuffle(self.tum_kartlar)
        # Simple distribution - 12 to each player
        kullanici_kartlari = self.tum_kartlar[:12]
        bilgisayar_kartlari = self.tum_kartlar[12:]
        return kullanici_kartlari, bilgisayar_kartlari