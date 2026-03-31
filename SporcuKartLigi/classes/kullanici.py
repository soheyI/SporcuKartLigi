from .oyuncu import Oyuncu

class Kullanici(Oyuncu):
    def __init__(self):
        super().__init__("Kullanıcı")

    def kart_sec(self, uygun_kartlar):
        """UI'dan seçim yapılacak. Şimdilik basit seçim için placeholder"""
        if not uygun_kartlar:
            return None
        # In real UI we will show buttons and let user choose
        # For console testing we return first card
        return uygun_kartlar[0]