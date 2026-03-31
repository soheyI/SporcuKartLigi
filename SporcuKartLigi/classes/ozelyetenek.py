from abc import ABC, abstractmethod


def varsayilan_etki():
    return {
        "puan_bonusu": 0,
        "moral_etkisi": 0,
        "temel_carpan": 1.0,
        "rakip_yetenek_carpani": 1.0,
        "aktif_kullanildi": False,
        "etkili": False,
    }


class OzelYetenek(ABC):
    def __init__(self, ad):
        self.ad = ad

    @abstractmethod
    def uygula(self, kart, rakip_kart, oyun_durumu):
        pass

    def __str__(self):
        return self.ad


class ClutchPlayer(OzelYetenek):
    def __init__(self):
        super().__init__("Clutch Player")

    def uygula(self, kart, rakip_kart, oyun_durumu):
        etki = varsayilan_etki()
        if oyun_durumu.get("kalan_tur_sayisi", 0) <= 3:
            etki["puan_bonusu"] = 10
            etki["etkili"] = True
        return etki


class Captain(OzelYetenek):
    def __init__(self):
        super().__init__("Captain")

    def uygula(self, kart, rakip_kart, oyun_durumu):
        etki = varsayilan_etki()
        etki["moral_etkisi"] = 5
        etki["etkili"] = True
        return etki


class Legend(OzelYetenek):
    def __init__(self):
        super().__init__("Legend")

    def uygula(self, kart, rakip_kart, oyun_durumu):
        etki = varsayilan_etki()
        if not getattr(kart, "legend_kullanildi", False):
            kart.legend_kullanildi = True
            etki["temel_carpan"] = 2.0
            etki["aktif_kullanildi"] = True
            etki["etkili"] = True
        return etki


class Defender(OzelYetenek):
    def __init__(self):
        super().__init__("Defender")

    def uygula(self, kart, rakip_kart, oyun_durumu):
        etki = varsayilan_etki()
        etki["rakip_yetenek_carpani"] = 0.5
        etki["etkili"] = True
        return etki


class Veteran(OzelYetenek):
    def __init__(self):
        super().__init__("Veteran")

    def uygula(self, kart, rakip_kart, oyun_durumu):
        return varsayilan_etki()


class Finisher(OzelYetenek):
    def __init__(self):
        super().__init__("Finisher")

    def uygula(self, kart, rakip_kart, oyun_durumu):
        etki = varsayilan_etki()
        if kart.enerji < 40:
            etki["puan_bonusu"] = 8
            etki["etkili"] = True
        return etki
