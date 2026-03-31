from abc import ABC, abstractmethod
import random

class KartSecmeStratejisi(ABC):
    @abstractmethod
    def kart_sec(self, kartlar, brans, moral=70):
        pass

class KolayStrateji(KartSecmeStratejisi):
    def kart_sec(self, kartlar, brans, moral=70):
        uygun_kartlar = [k for k in kartlar 
                        if k.enerji > 0 
                        and type(k).__name__ == brans + "cu"]   # Futbolcu, Basketbolcu, Voleybolcu
        if not uygun_kartlar:
            return None
        return random.choice(uygun_kartlar)

class OrtaStrateji(KartSecmeStratejisi):
    BRANS_OZELLIKLERI = {
        "Futbol": ["Penalti", "SerbestVurus", "KaleciKarsiKarsiya"],
        "Basketbol": ["Ucluk", "Ikilik", "SerbestAtis"],
        "Voleybol": ["Servis", "Blok", "Smac"],
    }

    def kart_sec(self, kartlar, brans, moral=70):
        uygun_kartlar = [k for k in kartlar 
                        if k.enerji > 0 
                        and type(k).__name__ == brans + "cu"]
        if not uygun_kartlar:
            return None

        ozellikler = self.BRANS_OZELLIKLERI.get(brans, [])

        def ortalama_performans(kart):
            if not ozellikler:
                return 0
            toplam = sum(kart.performans_hesapla(ozellik, moral) for ozellik in ozellikler)
            return toplam / len(ozellikler)

        return max(uygun_kartlar, key=ortalama_performans)
