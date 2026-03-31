from .oyuncu import Oyuncu
from .strateji import KartSecmeStratejisi

class Bilgisayar(Oyuncu):
    def __init__(self, strateji: KartSecmeStratejisi):
        super().__init__("Bilgisayar")
        self.strateji = strateji

    def kart_sec(self, uygun_kartlar, brans, moral=70):
        return self.strateji.kart_sec(uygun_kartlar, brans, moral)
