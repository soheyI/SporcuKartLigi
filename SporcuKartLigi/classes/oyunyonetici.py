import random
from classes.veriokuyucu import VeriOkuyucu
from classes.kullanici import Kullanici
from classes.bilgisayar import Bilgisayar
from classes.strateji import KolayStrateji, OrtaStrateji
from classes.ozelyetenek import varsayilan_etki


class OyunYonetici:
    ZORLUK_STRATEJILERI = {
        "Kolay": KolayStrateji,
        "Orta": OrtaStrateji,
    }

    def __init__(self, zorluk="Kolay"):
        self.kullanici = Kullanici()
        self.bilgisayar = Bilgisayar(KolayStrateji())
        self.zorluk = "Kolay"
        self.tur_sirasi = ["Futbol", "Basketbol", "Voleybol"] * 5
        self.mevcut_tur = 0
        self.tur_sonuclari = []
        self.ozel_yetenek_kullanildi = False
        self.son_tur_detayi = None
        self.zorluk_ayarla(zorluk)

    def zorluk_ayarla(self, zorluk):
        secilen = zorluk if zorluk in self.ZORLUK_STRATEJILERI else "Kolay"
        self.zorluk = secilen
        self.bilgisayar.strateji = self.ZORLUK_STRATEJILERI[secilen]()

    def _oyuncu_durumunu_sifirla(self, oyuncu):
        oyuncu.skor = 0
        oyuncu.moral = 70
        oyuncu.galibiyet_serisi = 0
        oyuncu.kaybetme_serisi = 0
        oyuncu.toplam_galibiyet = 0
        oyuncu.galibiyet_serisi_sayisi = 0
        oyuncu.aktif_galibiyet_serisi_sayildi = False
        oyuncu.ozel_yetenekli_galibiyet_sayisi = 0
        oyuncu.beraberlik_sayisi = 0
        oyuncu.son_kaybedilen_brans = None
        oyuncu.ayni_brans_kayip_serisi = 0

    def baslat(self):
        """Oyunu başlatır ve kartları dağıtır"""
        self.mevcut_tur = 0
        self.tur_sonuclari = []
        self.ozel_yetenek_kullanildi = False
        self.son_tur_detayi = None
        self._oyuncu_durumunu_sifirla(self.kullanici)
        self._oyuncu_durumunu_sifirla(self.bilgisayar)

        verio = VeriOkuyucu()
        tum_kartlar = verio.dosyadan_oku("sporcular.txt")
        self.kullanici.kart_listesi, self.bilgisayar.kart_listesi = verio.kartlari_karistir_ve_dagit()
        
        print("✅ Oyun başlatıldı! Kartlar dağıtıldı.")
        print(f"Kullanıcı: {len(self.kullanici.kart_listesi)} kart")
        print(f"Bilgisayar: {len(self.bilgisayar.kart_listesi)} kart\n")

    def _aktif_kartlar(self, oyuncu):
        return [k for k in oyuncu.kart_listesi if k.enerji > 0]

    def _aktif_branslar(self, oyuncu):
        return {type(k).__name__.replace("cu", "") for k in self._aktif_kartlar(oyuncu)}

    def oynanabilir_branslar(self):
        return self._aktif_branslar(self.kullanici) & self._aktif_branslar(self.bilgisayar)

    def _oyuncu_sonucunu_isle(self, oyuncu, sonuc, brans):
        if sonuc == "galibiyet":
            oyuncu.galibiyet_serisi += 1
            oyuncu.kaybetme_serisi = 0
            oyuncu.toplam_galibiyet += 1
            oyuncu.son_kaybedilen_brans = None
            oyuncu.ayni_brans_kayip_serisi = 0

            if oyuncu.galibiyet_serisi >= 2 and not oyuncu.aktif_galibiyet_serisi_sayildi:
                oyuncu.galibiyet_serisi_sayisi += 1
                oyuncu.aktif_galibiyet_serisi_sayildi = True

            if oyuncu.galibiyet_serisi == 2:
                oyuncu.moral = min(100, oyuncu.moral + 10)
            elif oyuncu.galibiyet_serisi == 3:
                oyuncu.moral = min(100, oyuncu.moral + 15)
            return

        if sonuc == "maglubiyet":
            oyuncu.galibiyet_serisi = 0
            oyuncu.kaybetme_serisi += 1
            oyuncu.aktif_galibiyet_serisi_sayildi = False

            if oyuncu.kaybetme_serisi == 2:
                oyuncu.moral = max(0, oyuncu.moral - 10)

            if oyuncu.son_kaybedilen_brans == brans:
                oyuncu.ayni_brans_kayip_serisi += 1
            else:
                oyuncu.son_kaybedilen_brans = brans
                oyuncu.ayni_brans_kayip_serisi = 1

            if oyuncu.ayni_brans_kayip_serisi == 2:
                oyuncu.moral = max(0, oyuncu.moral - 5)
            return

        oyuncu.beraberlik_sayisi += 1
        oyuncu.galibiyet_serisi = 0
        oyuncu.kaybetme_serisi = 0
        oyuncu.aktif_galibiyet_serisi_sayildi = False
        oyuncu.son_kaybedilen_brans = None
        oyuncu.ayni_brans_kayip_serisi = 0

    def _galibiyet_puani_hesapla(self, taban_puan, kazanan, kazanan_kart, yetenek_detayi=None):
        puan = taban_puan
        bonuslar = []

        if taban_puan == 10 and kazanan_kart is not None and yetenek_detayi and yetenek_detayi.get("etkili"):
            puan = 15
            bonuslar.append("özel yetenek galibiyeti +5")

        if kazanan.galibiyet_serisi == 3:
            puan += 10
            bonuslar.append("3 galibiyet serisi +10")
        elif kazanan.galibiyet_serisi == 5:
            puan += 20
            bonuslar.append("5 galibiyet serisi +20")

        if kazanan_kart is not None and kazanan_kart.enerji < 30:
            puan += 5
            bonuslar.append("düşük enerji galibiyeti +5")

        if kazanan_kart is not None and kazanan_kart.ilk_seviye_sonrasi_galibiyet_bonus_hazir:
            puan += 5
            kazanan_kart.ilk_seviye_sonrasi_galibiyet_bonus_hazir = False
            bonuslar.append("seviye sonrası ilk galibiyet +5")

        if (
            kazanan_kart is not None
            and kazanan_kart.ozel_yetenek == "Clutch Player"
            and yetenek_detayi
            and yetenek_detayi.get("etkili")
        ):
            puan += 5
            bonuslar.append("son 3 tur clutch +5")

        return puan, bonuslar

    def _yetenek_etkili_mi(self, detay):
        return (
            detay.get("puan_bonusu", 0) != 0
            or detay.get("moral_etkisi", 0) != 0
            or abs(detay.get("temel_carpan", 1.0) - 1.0) > 1e-9
        )

    def _yetenek_detayini_olcekle(self, detay, carpani):
        guncel = dict(detay or varsayilan_etki())
        guncel["puan_bonusu"] = int(round(guncel.get("puan_bonusu", 0) * carpani))
        guncel["moral_etkisi"] = int(round(guncel.get("moral_etkisi", 0) * carpani))
        guncel["temel_carpan"] = 1 + ((guncel.get("temel_carpan", 1.0) - 1.0) * carpani)
        guncel["etkili"] = self._yetenek_etkili_mi(guncel)
        return guncel

    def _oyun_durumu_olustur(self, brans, secilen_ozellik):
        return {
            "brans": brans,
            "secilen_ozellik": secilen_ozellik,
            "kalan_tur_sayisi": len(self.tur_sirasi) - self.mevcut_tur,
            "mevcut_tur": self.mevcut_tur,
        }

    def _toplam_enerji(self, oyuncu):
        return sum(kart.enerji for kart in oyuncu.kart_listesi)

    def _en_yuksek_seviyeli_kart_sayisi(self, oyuncu):
        return sum(1 for kart in oyuncu.kart_listesi if kart.seviye == 3)

    def oyun_sonu_ozeti(self):
        if not self.oyun_bitti_mi():
            return None

        kriterler = [
            ("puan", "Toplam puan", self.kullanici.skor, self.bilgisayar.skor, False),
            ("galibiyet", "Kazanılan tur", self.kullanici.toplam_galibiyet, self.bilgisayar.toplam_galibiyet, False),
            ("seri", "Galibiyet serisi sayısı", self.kullanici.galibiyet_serisi_sayisi, self.bilgisayar.galibiyet_serisi_sayisi, False),
            ("enerji", "Kalan toplam enerji", self._toplam_enerji(self.kullanici), self._toplam_enerji(self.bilgisayar), False),
            ("seviye", "En yüksek seviyeli kart", self._en_yuksek_seviyeli_kart_sayisi(self.kullanici), self._en_yuksek_seviyeli_kart_sayisi(self.bilgisayar), False),
            ("ozel_yetenek", "Özel yetenek galibiyeti", self.kullanici.ozel_yetenekli_galibiyet_sayisi, self.bilgisayar.ozel_yetenekli_galibiyet_sayisi, False),
            ("beraberlik", "Daha az beraberlik", self.kullanici.beraberlik_sayisi, self.bilgisayar.beraberlik_sayisi, True),
        ]

        for kod, etiket, kullanici_deger, bilgisayar_deger, kucuk_olan_iyi in kriterler:
            if kullanici_deger == bilgisayar_deger:
                continue

            if kucuk_olan_iyi:
                kazanan = "kullanici" if kullanici_deger < bilgisayar_deger else "bilgisayar"
            else:
                kazanan = "kullanici" if kullanici_deger > bilgisayar_deger else "bilgisayar"

            return {
                "kazanan": kazanan,
                "kriter_kodu": kod,
                "kriter_etiketi": etiket,
                "kullanici_deger": kullanici_deger,
                "bilgisayar_deger": bilgisayar_deger,
                "bitis_nedeni": self.oyun_bitis_nedeni(),
            }

        return {
            "kazanan": "berabere",
            "kriter_kodu": "tam_esitlik",
            "kriter_etiketi": "Tüm eşitlik kriterleri",
            "kullanici_deger": None,
            "bilgisayar_deger": None,
            "bitis_nedeni": self.oyun_bitis_nedeni(),
        }

    def oyun_bitis_nedeni(self):
        if self.mevcut_tur >= len(self.tur_sirasi):
            return "turler_tamamlandi"

        kullanici_kaldi = bool(self._aktif_kartlar(self.kullanici))
        bilgisayar_kaldi = bool(self._aktif_kartlar(self.bilgisayar))

        if not kullanici_kaldi and not bilgisayar_kaldi:
            return "kartlar_bitti"
        if not kullanici_kaldi:
            return "kullanici_karti_bitti"
        if not bilgisayar_kaldi:
            return "bilgisayar_karti_bitti"
        if not self.oynanabilir_branslar():
            return "eslesme_yok"
        return None

    def sonraki_brans(self):
        if self.oyun_bitis_nedeni() is not None:
            return None
        return self.tur_sirasi[self.mevcut_tur]

    def tur_baslat(self, secilen_kart=None):
        self.son_tur_detayi = None

        bitis_nedeni = self.oyun_bitis_nedeni()
        if bitis_nedeni is not None:
            if bitis_nedeni == "eslesme_yok":
                mesaj = "Her iki tarafta da eşleşen spor kartı kalmadı. Oyun bitti."
            else:
                mesaj = "Oyun bitti"
            self.son_tur_detayi = {
                "gecerli": False,
                "kartlar_masada": False,
                "durum": "oyun_bitti",
                "bitis_nedeni": bitis_nedeni,
                "mesaj": mesaj,
            }
            return mesaj

        brans = self.tur_sirasi[self.mevcut_tur]

        kullanici_uygun = [k for k in self.kullanici.kart_listesi
                           if k.enerji > 0
                           and type(k).__name__ == brans + "cu"]

        bilgisayar_uygun = [k for k in self.bilgisayar.kart_listesi
                            if k.enerji > 0
                            and type(k).__name__ == brans + "cu"]

        if not kullanici_uygun and not bilgisayar_uygun:
            self.mevcut_tur += 1
            mesaj = f"{brans} turu atlandı (her iki tarafta da kart yok)"
            self.tur_sonuclari.append(mesaj)
            self.son_tur_detayi = {
                "gecerli": True,
                "kartlar_masada": False,
                "durum": "atlandi",
                "brans": brans,
                "mesaj": mesaj,
            }
            return mesaj

        if not kullanici_uygun:
            self._oyuncu_sonucunu_isle(self.bilgisayar, "galibiyet", brans)
            self._oyuncu_sonucunu_isle(self.kullanici, "maglubiyet", brans)
            tur_puani, bonuslar = self._galibiyet_puani_hesapla(8, self.bilgisayar, None)
            self.bilgisayar.skor += tur_puani
            self.mevcut_tur += 1
            bonus_metin = f" | Bonus: {', '.join(bonuslar)}" if bonuslar else ""
            mesaj = f"{brans} turu → Kullanıcı kartı yok! Bilgisayar hükmen kazandı (+{tur_puani} puan){bonus_metin}"
            self.tur_sonuclari.append(mesaj)
            self.son_tur_detayi = {
                "gecerli": True,
                "kartlar_masada": False,
                "durum": "bilgisayar_hukmen",
                "brans": brans,
                "mesaj": mesaj,
            }
            return mesaj

        if not bilgisayar_uygun:
            self._oyuncu_sonucunu_isle(self.kullanici, "galibiyet", brans)
            self._oyuncu_sonucunu_isle(self.bilgisayar, "maglubiyet", brans)
            tur_puani, bonuslar = self._galibiyet_puani_hesapla(8, self.kullanici, None)
            self.kullanici.skor += tur_puani
            self.mevcut_tur += 1
            bonus_metin = f" | Bonus: {', '.join(bonuslar)}" if bonuslar else ""
            mesaj = f"{brans} turu → Bilgisayar kartı yok! Kullanıcı hükmen kazandı (+{tur_puani} puan){bonus_metin}"
            self.tur_sonuclari.append(mesaj)
            self.son_tur_detayi = {
                "gecerli": True,
                "kartlar_masada": False,
                "durum": "kullanici_hukmen",
                "brans": brans,
                "mesaj": mesaj,
            }
            return mesaj

        if secilen_kart is not None and secilen_kart not in kullanici_uygun:
            mesaj = f"Sıradaki branş {brans}. Bu tur için uygun bir {brans.lower()} kartı seçin."
            self.son_tur_detayi = {
                "gecerli": False,
                "kartlar_masada": False,
                "durum": "gecersiz_secim",
                "brans": brans,
                "mesaj": mesaj,
            }
            return mesaj

        kullanici_kart = secilen_kart if secilen_kart is not None else self.kullanici.kart_sec(kullanici_uygun)
        bilgisayar_kart = self.bilgisayar.kart_sec(bilgisayar_uygun, brans, self.bilgisayar.moral)

        if not kullanici_kart or not bilgisayar_kart:
            mesaj = "Kart seçilemedi!"
            self.son_tur_detayi = {
                "gecerli": False,
                "kartlar_masada": False,
                "durum": "kart_secilemedi",
                "brans": brans,
                "mesaj": mesaj,
            }
            return mesaj

        self.mevcut_tur += 1

        # Özellik seçimi
        if brans == "Futbol":
            ozellikler = ["Penalti", "SerbestVurus", "KaleciKarsiKarsiya"]
        elif brans == "Basketbol":
            ozellikler = ["Ucluk", "Ikilik", "SerbestAtis"]
        else:
            ozellikler = ["Servis", "Blok", "Smac"]
        secilen_ozellik = random.choice(ozellikler)
        oyun_durumu = self._oyun_durumu_olustur(brans, secilen_ozellik)

        kullanici_yetenek = kullanici_kart.ozel_yetenek_uygula(bilgisayar_kart, oyun_durumu)
        bilgisayar_yetenek = bilgisayar_kart.ozel_yetenek_uygula(kullanici_kart, oyun_durumu)
        kullanici_yetenek = self._yetenek_detayini_olcekle(
            kullanici_yetenek,
            bilgisayar_yetenek.get("rakip_yetenek_carpani", 1.0),
        )
        bilgisayar_yetenek = self._yetenek_detayini_olcekle(
            bilgisayar_yetenek,
            kullanici_yetenek.get("rakip_yetenek_carpani", 1.0),
        )

        # Performans hesapla
        kullanici_puan = kullanici_kart.performans_hesapla(
            secilen_ozellik,
            self.kullanici.moral,
            kullanici_yetenek,
        )
        bilgisayar_puan = bilgisayar_kart.performans_hesapla(
            secilen_ozellik,
            self.bilgisayar.moral,
            bilgisayar_yetenek,
        )

        # === 7 AŞAMALI TIE-BREAKER ===
        kazanan_kart = None
        sonuc_str = ""

        if kullanici_puan > bilgisayar_puan:
            kazanan_kart = kullanici_kart
            kaybeden_kart = bilgisayar_kart
            sonuc_str = "Kullanıcı kazandı"
        elif bilgisayar_puan > kullanici_puan:
            kazanan_kart = bilgisayar_kart
            kaybeden_kart = kullanici_kart
            sonuc_str = "Bilgisayar kazandı"
        else:
            # Tie-breaker starts
            # 2. Branş içi diğer özellikler
            diger_ozellikler = [o for o in ozellikler if o != secilen_ozellik]
            for oz in diger_ozellikler:
                k_p = kullanici_kart.performans_hesapla(oz, self.kullanici.moral, kullanici_yetenek)
                b_p = bilgisayar_kart.performans_hesapla(oz, self.bilgisayar.moral, bilgisayar_yetenek)
                if k_p > b_p:
                    kazanan_kart = kullanici_kart
                    sonuc_str = "Kullanıcı kazandı (yedek özellik)"
                    break
                elif b_p > k_p:
                    kazanan_kart = bilgisayar_kart
                    sonuc_str = "Bilgisayar kazandı (yedek özellik)"
                    break

            # 3. Özel Yetenek (şimdilik placeholder - sonraki adımda geliştireceğiz)
            if kazanan_kart is None:
                # 4. Dayanıklılık
                if kullanici_kart.dayaniklilik > bilgisayar_kart.dayaniklilik:
                    kazanan_kart = kullanici_kart
                    sonuc_str = "Kullanıcı kazandı (dayanıklılık)"
                elif bilgisayar_kart.dayaniklilik > kullanici_kart.dayaniklilik:
                    kazanan_kart = bilgisayar_kart
                    sonuc_str = "Bilgisayar kazandı (dayanıklılık)"

            if kazanan_kart is None:
                # 5. Enerji
                if kullanici_kart.enerji > bilgisayar_kart.enerji:
                    kazanan_kart = kullanici_kart
                    sonuc_str = "Kullanıcı kazandı (enerji)"
                elif bilgisayar_kart.enerji > kullanici_kart.enerji:
                    kazanan_kart = bilgisayar_kart
                    sonuc_str = "Bilgisayar kazandı (enerji)"

            if kazanan_kart is None:
                # 6. Seviye
                if kullanici_kart.seviye > bilgisayar_kart.seviye:
                    kazanan_kart = kullanici_kart
                    sonuc_str = "Kullanıcı kazandı (seviye)"
                elif bilgisayar_kart.seviye > kullanici_kart.seviye:
                    kazanan_kart = bilgisayar_kart
                    sonuc_str = "Bilgisayar kazandı (seviye)"

            if kazanan_kart is None:
                # 7. Beraberlik
                self._oyuncu_sonucunu_isle(self.kullanici, "beraberlik", brans)
                self._oyuncu_sonucunu_isle(self.bilgisayar, "beraberlik", brans)
                kullanici_kart.enerji_guncelle("beraberlik", kullanici_yetenek.get("aktif_kullanildi", False))
                bilgisayar_kart.enerji_guncelle("beraberlik", bilgisayar_yetenek.get("aktif_kullanildi", False))
                kullanici_kart.deneyim_puani += 1
                bilgisayar_kart.deneyim_puani += 1
                kullanici_kart.seviye_atla_kontrol()
                bilgisayar_kart.seviye_atla_kontrol()
                mesaj = f"{brans} turu - {secilen_ozellik} | {kullanici_puan}-{bilgisayar_puan} → Beraberlik"
                self.tur_sonuclari.append(mesaj)
                self.son_tur_detayi = {
                    "gecerli": True,
                    "kartlar_masada": True,
                    "durum": "beraberlik",
                    "brans": brans,
                    "mesaj": mesaj,
                    "secilen_ozellik": secilen_ozellik,
                    "kullanici_kart": kullanici_kart,
                    "bilgisayar_kart": bilgisayar_kart,
                    "kullanici_puan": kullanici_puan,
                    "bilgisayar_puan": bilgisayar_puan,
                    "kullanici_yetenek": kullanici_yetenek,
                    "bilgisayar_yetenek": bilgisayar_yetenek,
                }
                return mesaj

        # Kazanan varsa güncelle
        kazanan = self.kullanici if kazanan_kart == kullanici_kart else self.bilgisayar
        kaybeden = self.bilgisayar if kazanan == self.kullanici else self.kullanici
        kaybeden_kart = kullanici_kart if kazanan_kart == bilgisayar_kart else bilgisayar_kart

        self._oyuncu_sonucunu_isle(kazanan, "galibiyet", brans)
        self._oyuncu_sonucunu_isle(kaybeden, "maglubiyet", brans)
        kazanan_yetenek = kullanici_yetenek if kazanan == self.kullanici else bilgisayar_yetenek
        kaybeden_yetenek = bilgisayar_yetenek if kazanan == self.kullanici else kullanici_yetenek
        tur_puani, bonuslar = self._galibiyet_puani_hesapla(10, kazanan, kazanan_kart, kazanan_yetenek)
        kazanan.skor += tur_puani
        if kazanan_kart is not None and kazanan_yetenek and kazanan_yetenek.get("etkili"):
            kazanan.ozel_yetenekli_galibiyet_sayisi += 1

        kazanan_kart.kazanma_sayisi += 1
        kaybeden_kart.kaybetme_sayisi += 1

        kazanan_kart.enerji_guncelle("kazandi", kazanan_yetenek.get("aktif_kullanildi", False))
        kaybeden_kart.enerji_guncelle("kaybetti", kaybeden_yetenek.get("aktif_kullanildi", False))

        kazanan_kart.deneyim_puani += 2
        kazanan_kart.seviye_atla_kontrol()
        kaybeden_kart.seviye_atla_kontrol()
        bonus_metin = f" | Bonus: {', '.join(bonuslar)}" if bonuslar else ""

        mesaj = (f"{brans} turu - {secilen_ozellik} | "
                 f"Kullanıcı: {kullanici_puan} vs Bilgisayar: {bilgisayar_puan} → "
                 f"{sonuc_str} (+{tur_puani} puan){bonus_metin}")
        self.tur_sonuclari.append(mesaj)
        self.son_tur_detayi = {
            "gecerli": True,
            "kartlar_masada": True,
            "durum": "tamamlandi",
            "brans": brans,
            "mesaj": mesaj,
            "secilen_ozellik": secilen_ozellik,
            "kullanici_kart": kullanici_kart,
            "bilgisayar_kart": bilgisayar_kart,
            "kullanici_puan": kullanici_puan,
            "bilgisayar_puan": bilgisayar_puan,
            "kazanan": "kullanici" if kazanan == self.kullanici else "bilgisayar",
            "kullanici_yetenek": kullanici_yetenek,
            "bilgisayar_yetenek": bilgisayar_yetenek,
        }
        return mesaj

    def oyun_bitti_mi(self):
        """Oyunun bitip bitmediğini kontrol eder"""
        return self.oyun_bitis_nedeni() is not None
