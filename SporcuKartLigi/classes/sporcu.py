from abc import ABC, abstractmethod
from .ozelyetenek import Captain, ClutchPlayer, Defender, Finisher, Legend, Veteran, varsayilan_etki

class Sporcu(ABC):
    def __init__(self, sporcu_id, sporcu_adi, sporcu_takim, dayaniklilik, enerji,
                 ozel_yetenek, penalti=0, serbest_vurus=0, kaleci_karsi_karsiya=0,
                 ucluk=0, ikilik=0, serbest_atis=0,
                 servis=0, blok=0, smac=0):
        self.sporcu_id = sporcu_id
        self.sporcu_adi = sporcu_adi
        self.sporcu_takim = sporcu_takim
        self.dayaniklilik = dayaniklilik
        self.enerji = enerji
        self.max_enerji = enerji
        self.seviye = 1
        self.deneyim_puani = 0
        self.kart_kullanildi_mi = False
        self.ozel_yetenek = ozel_yetenek
        self.kazanma_sayisi = 0
        self.kaybetme_sayisi = 0
        self.ilk_seviye_sonrasi_galibiyet_bonus_hazir = False
        self.legend_kullanildi = False
        
        # Branch specific stats
        self.penalti = penalti
        self.serbest_vurus = serbest_vurus
        self.kaleci_karsi_karsiya = kaleci_karsi_karsiya
        self.ucluk = ucluk
        self.ikilik = ikilik
        self.serbest_atis = serbest_atis
        self.servis = servis
        self.blok = blok
        self.smac = smac

    @abstractmethod
    def ozellik_degeri(self, secilen_ozellik):
        pass

    def performans_hesapla(self, secilen_ozellik, moral=70, yetenek_detayi=None):
        temel = self.ozellik_degeri(secilen_ozellik)
        if self.enerji <= 0:
            return 0

        yetenek_detayi = yetenek_detayi or varsayilan_etki()
        etkili_moral = moral + yetenek_detayi.get("moral_etkisi", 0)
        moral_bonus = self._moral_bonusu_hesapla(etkili_moral)
        seviye_bonus = self._seviye_bonusu_hesapla()
        temel_carpan = yetenek_detayi.get("temel_carpan", 1.0)
        guncel_temel = int(round(temel * temel_carpan))
        enerji_cezasi = self._enerji_cezasi_hesapla(guncel_temel)
        ozel_bonus = yetenek_detayi.get("puan_bonusu", 0)

        guncel_puan = guncel_temel + moral_bonus + ozel_bonus - enerji_cezasi + seviye_bonus
        return max(0, int(guncel_puan))

    def enerji_guncelle(self, sonuc, aktif_yetenek_kullanildi=False):
        if sonuc == "kazandi":
            kayip = 5
        elif sonuc == "kaybetti":
            kayip = 10
        else:  # beraberlik
            kayip = 3

        if aktif_yetenek_kullanildi:
            kayip += 5

        if self.ozel_yetenek == "Veteran":
            kayip = max(1, int(round(kayip * 0.5)))

        self.enerji -= kayip
        if self.enerji < 0:
            self.enerji = 0

    def seviye_atla_kontrol(self):
        if self.seviye >= 3:
            return False

        hedefler = {
            1: {"kazanma": 2, "deneyim": 4, "yeni_seviye": 2},
            2: {"kazanma": 4, "deneyim": 8, "yeni_seviye": 3},
        }
        hedef = hedefler.get(self.seviye)
        if hedef is None:
            return False

        if self.kazanma_sayisi >= hedef["kazanma"] or self.deneyim_puani >= hedef["deneyim"]:
            self.seviye = hedef["yeni_seviye"]
            self.dayaniklilik += 5
            self.max_enerji += 10
            self.ilk_seviye_sonrasi_galibiyet_bonus_hazir = True
            # Increase all branch stats by 5
            for attr in ['penalti', 'serbest_vurus', 'kaleci_karsi_karsiya',
                         'ucluk', 'ikilik', 'serbest_atis', 'servis', 'blok', 'smac']:
                if hasattr(self, attr):
                    setattr(self, attr, getattr(self, attr) + 5)
            print(f"🎉 {self.sporcu_adi} seviye atladı! Yeni seviye: {self.seviye}")
            return True
        return False
    
    def ozel_yetenek_uygula(self, rakip_kart, tur_sonucu):
        if not self.ozel_yetenek or self.ozel_yetenek == "Yok":
            return varsayilan_etki()
        yetenek_map = {
            "Clutch Player": ClutchPlayer(),
            "Captain": Captain(),
            "Legend": Legend(),
            "Defender": Defender(),
            "Veteran": Veteran(),
            "Finisher": Finisher(),
        }
        yetenek = yetenek_map.get(self.ozel_yetenek)
        if yetenek:
            return yetenek.uygula(self, rakip_kart, tur_sonucu)
        return varsayilan_etki()

    def _moral_bonusu_hesapla(self, moral):
        return 10 if moral >= 90 else 5 if moral >= 80 else -5 if moral < 50 else 0

    def _seviye_bonusu_hesapla(self):
        return 0 if self.seviye == 1 else 5 if self.seviye == 2 else 10

    def _enerji_cezasi_hesapla(self, temel):
        if self.enerji > 70:
            return 0
        if 40 <= self.enerji <= 70:
            return int(temel * 0.10)
        if 0 < self.enerji < 40:
            return int(temel * 0.20)
        return temel

    def kart_bilgisi_yazdir(self):
        return f"{self.sporcu_adi} ({type(self).__name__}) - {self.sporcu_takim} | Seviye: {self.seviye} | Enerji: {self.enerji}/{self.max_enerji}"
