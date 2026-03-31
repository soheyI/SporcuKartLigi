from abc import ABC

class Oyuncu(ABC):
    def __init__(self, oyuncu_adi):
        self.oyuncu_adi = oyuncu_adi
        self.skor = 0
        self.moral = 70
        self.kart_listesi = []
        self.galibiyet_serisi = 0
        self.kaybetme_serisi = 0
        self.toplam_galibiyet = 0
        self.galibiyet_serisi_sayisi = 0
        self.aktif_galibiyet_serisi_sayildi = False
        self.ozel_yetenekli_galibiyet_sayisi = 0
        self.beraberlik_sayisi = 0
        self.son_kaybedilen_brans = None
        self.ayni_brans_kayip_serisi = 0
