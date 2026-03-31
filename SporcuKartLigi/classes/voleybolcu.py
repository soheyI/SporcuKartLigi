from .sporcu import Sporcu

class Voleybolcu(Sporcu):
    def __init__(self, sporcu_id, sporcu_adi, sporcu_takim, dayaniklilik, enerji, ozel_yetenek,
                 servis, blok, smac):
        super().__init__(sporcu_id, sporcu_adi, sporcu_takim, dayaniklilik, enerji, ozel_yetenek,
                         servis=servis, blok=blok, smac=smac)

    def ozellik_degeri(self, secilen_ozellik):
        if secilen_ozellik == "Servis":
            return self.servis
        if secilen_ozellik == "Blok":
            return self.blok
        if secilen_ozellik == "Smac":
            return self.smac
        return 0
