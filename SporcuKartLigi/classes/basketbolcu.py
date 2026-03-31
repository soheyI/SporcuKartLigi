from .sporcu import Sporcu

class Basketbolcu(Sporcu):
    def __init__(self, sporcu_id, sporcu_adi, sporcu_takim, dayaniklilik, enerji, ozel_yetenek,
                 ucluk, ikilik, serbest_atis):
        super().__init__(sporcu_id, sporcu_adi, sporcu_takim, dayaniklilik, enerji, ozel_yetenek,
                         ucluk=ucluk, ikilik=ikilik, serbest_atis=serbest_atis)

    def ozellik_degeri(self, secilen_ozellik):
        if secilen_ozellik == "Ucluk":
            return self.ucluk
        if secilen_ozellik == "Ikilik":
            return self.ikilik
        if secilen_ozellik == "SerbestAtis":
            return self.serbest_atis
        return 0
