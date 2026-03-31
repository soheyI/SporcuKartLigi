from .sporcu import Sporcu

class Futbolcu(Sporcu):
    def __init__(self, sporcu_id, sporcu_adi, sporcu_takim, dayaniklilik, enerji, ozel_yetenek,
                 penalti, serbest_vurus, kaleci_karsi_karsiya):
        super().__init__(sporcu_id, sporcu_adi, sporcu_takim, dayaniklilik, enerji, ozel_yetenek,
                         penalti=penalti, serbest_vurus=serbest_vurus, kaleci_karsi_karsiya=kaleci_karsi_karsiya)

    def ozellik_degeri(self, secilen_ozellik):
        if secilen_ozellik == "Penalti":
            return self.penalti
        if secilen_ozellik == "SerbestVurus":
            return self.serbest_vurus
        if secilen_ozellik == "KaleciKarsiKarsiya":
            return self.kaleci_karsi_karsiya
        return 0
