import sys
import unicodedata
from pathlib import Path

from PyQt6.QtCore import QEasingCurve, QPoint, QPropertyAnimation, QRect, Qt, QTimer, QVariantAnimation, pyqtSignal
from PyQt6.QtGui import QColor, QFont, QLinearGradient, QPainter, QPainterPath, QPen, QPixmap, QRadialGradient
from PyQt6.QtWidgets import (
    QApplication,
    QComboBox,
    QFrame,
    QGraphicsDropShadowEffect,
    QGraphicsOpacityEffect,
    QGridLayout,
    QHBoxLayout,
    QLabel,
    QMainWindow,
    QMessageBox,
    QProgressBar,
    QPushButton,
    QTextEdit,
    QVBoxLayout,
    QWidget,
)

from classes.oyunyonetici import OyunYonetici

KART_ARKA_PLAN_KLASORU = Path("/Users/me/vscode/pl2.proje1/SporcuKartLigi/assets/card_backgrounds")


def spor_font(pixel_size, family="Arial Black", weight=QFont.Weight.Black, spacing=0.0, uppercase=False, stretch=88):
    font = QFont(family)
    font.setPixelSize(pixel_size)
    font.setWeight(weight)
    font.setLetterSpacing(QFont.SpacingType.AbsoluteSpacing, spacing)
    font.setStretch(stretch)
    font.setStyleStrategy(QFont.StyleStrategy.PreferAntialias)
    if uppercase:
        font.setCapitalization(QFont.Capitalization.AllUppercase)
    return font


class ArcadeArkaPlan(QWidget):
    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        rect = self.rect()

        ana_gradyan = QLinearGradient(0, 0, rect.width(), rect.height())
        ana_gradyan.setColorAt(0.0, QColor("#010204"))
        ana_gradyan.setColorAt(0.35, QColor("#05101a"))
        ana_gradyan.setColorAt(0.7, QColor("#030811"))
        ana_gradyan.setColorAt(1.0, QColor("#010305"))
        painter.fillRect(rect, ana_gradyan)

        merkez_isik = QRadialGradient(
            float(rect.center().x()),
            float(rect.center().y()),
            max(rect.width(), rect.height()) * 0.52,
        )
        merkez_isik.setColorAt(0.0, QColor(12, 76, 58, 92))
        merkez_isik.setColorAt(0.45, QColor(8, 52, 46, 42))
        merkez_isik.setColorAt(1.0, QColor(0, 0, 0, 0))
        painter.fillRect(rect, merkez_isik)

        sol_parlama = QRadialGradient(rect.left() + rect.width() * 0.22, rect.top() + rect.height() * 0.2, rect.width() * 0.32)
        sol_parlama.setColorAt(0.0, QColor(34, 255, 173, 62))
        sol_parlama.setColorAt(1.0, QColor(0, 0, 0, 0))
        painter.fillRect(rect, sol_parlama)

        sag_parlama = QRadialGradient(rect.right() - rect.width() * 0.18, rect.bottom() - rect.height() * 0.18, rect.width() * 0.3)
        sag_parlama.setColorAt(0.0, QColor(39, 204, 255, 42))
        sag_parlama.setColorAt(1.0, QColor(0, 0, 0, 0))
        painter.fillRect(rect, sag_parlama)

        cizgi_kalemi = QPen(QColor(132, 255, 198, 34), max(1, int(min(rect.width(), rect.height()) / 420)))
        painter.setPen(cizgi_kalemi)
        saha = rect.adjusted(
            max(18, int(rect.width() * 0.05)),
            max(18, int(rect.height() * 0.06)),
            -max(18, int(rect.width() * 0.05)),
            -max(18, int(rect.height() * 0.06)),
        )
        yari_cap = max(14, int(min(saha.width(), saha.height()) * 0.14))
        painter.drawRoundedRect(saha, 18, 18)
        painter.drawLine(saha.center().x(), saha.top(), saha.center().x(), saha.bottom())
        painter.drawEllipse(saha.center(), yari_cap, yari_cap)

        ceza_genislik = max(60, int(saha.width() * 0.13))
        ceza_yukseklik = max(90, int(saha.height() * 0.34))
        orta_y = saha.center().y() - int(ceza_yukseklik / 2)
        painter.drawRect(saha.left(), orta_y, ceza_genislik, ceza_yukseklik)
        painter.drawRect(saha.right() - ceza_genislik, orta_y, ceza_genislik, ceza_yukseklik)

        serit_kalemi = QPen(QColor(110, 210, 165, 12), 1)
        painter.setPen(serit_kalemi)
        serit_adim = max(28, int(rect.height() * 0.08))
        for y in range(rect.top(), rect.bottom(), serit_adim):
            painter.drawLine(rect.left(), y, rect.right(), y)


class KartGorunumu(QFrame):
    RENKLER = {
        "Futbolcu": ("#27d86c", "⚽"),
        "Basketbolcu": ("#ff9a3d", "🏀"),
        "Voleybolcu": ("#43b7ff", "🏐"),
    }
    HARICI_YOL_ONBELLEGI = {}
    KAYNAK_PIXMAP_ONBELLEGI = {}
    ARKA_PLAN_PIXMAP_ONBELLEGI = {}

    def __init__(self, kart, mode="hand", parent=None):
        super().__init__(parent)
        self.kart = kart
        self.mode = mode
        self.scale = 1.0
        self.selected = False
        self.hovered = False
        self.arka_plan_pixmap = None
        self.arka_plan_boyutu = None
        self.renk_katmani_opakligi = 0.0 if self.mode == "table" else 1.0

        self.renk, self.logo = self._kart_tema_al()
        self.setObjectName("faceCard")
        self._ui_kur()
        self._golge_kur()
        self._renk_katmani_anim_kur()
        self.olcek_uygula(1.0)

    def _kart_tema_al(self):
        return self.RENKLER.get(type(self.kart).__name__, ("#43b7ff", "🏐"))

    def _ui_kur(self):
        self.layout = QVBoxLayout(self)
        self.layout.setContentsMargins(10, 10, 10, 10)
        self.layout.setSpacing(6)

        self.ust_layout = QHBoxLayout()
        self.ust_layout.setContentsMargins(0, 0, 0, 0)
        self.ust_layout.setSpacing(6)

        self.lbl_logo = QLabel(self.logo)
        self.lbl_logo.setAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignTop)
        self.lbl_logo.setObjectName("logo")

        self.lbl_isim = QLabel(self.kart.sporcu_adi)
        self.lbl_isim.setAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignTop)
        self.lbl_isim.setWordWrap(True)
        self.lbl_isim.setObjectName("isim")

        self.lbl_takim = QLabel(self.kart.sporcu_takim)
        self.lbl_takim.setAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignTop)
        self.lbl_takim.setWordWrap(True)
        self.lbl_takim.setObjectName("takim")

        self.lbl_alt = QLabel(f"Enerji {self.kart.enerji}/{self.kart.max_enerji}    Seviye {self.kart.seviye}")
        self.lbl_alt.setAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignBottom)
        self.lbl_alt.setObjectName("alt")

        self.alt_sol_metin = QVBoxLayout()
        self.alt_sol_metin.setContentsMargins(0, 0, 0, 0)
        self.alt_sol_metin.setSpacing(1)
        self.alt_sol_metin.addWidget(self.lbl_isim)
        self.alt_sol_metin.addWidget(self.lbl_takim)

        self.alt_satir = QHBoxLayout()
        self.alt_satir.setContentsMargins(0, 0, 0, 0)
        self.alt_satir.setSpacing(6)
        self.alt_satir.addLayout(self.alt_sol_metin, 1)
        self.alt_satir.addSpacing(4)
        self.alt_satir.addWidget(self.lbl_alt, 0, Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignBottom)

        self.ust_layout.addWidget(self.lbl_logo, 0, Qt.AlignmentFlag.AlignTop | Qt.AlignmentFlag.AlignLeft)
        self.ust_layout.addStretch(1)

        self.layout.addLayout(self.ust_layout)
        self.layout.addStretch(1)
        self.layout.addLayout(self.alt_satir)

        self.isim_shadow = QGraphicsDropShadowEffect(self.lbl_isim)
        self.lbl_isim.setGraphicsEffect(self.isim_shadow)
        self.takim_shadow = QGraphicsDropShadowEffect(self.lbl_takim)
        self.lbl_takim.setGraphicsEffect(self.takim_shadow)

    def _kart_tohumu(self):
        metin = f"{self.kart.sporcu_id}-{self.kart.sporcu_adi}-{self.kart.sporcu_takim}-{type(self.kart).__name__}"
        return sum((index + 1) * ord(harf) for index, harf in enumerate(metin))

    def _renk_karistir(self, birinci, ikinci, oran):
        oran = max(0.0, min(1.0, oran))
        ters = 1.0 - oran
        return QColor(
            int((birinci.red() * ters) + (ikinci.red() * oran)),
            int((birinci.green() * ters) + (ikinci.green() * oran)),
            int((birinci.blue() * ters) + (ikinci.blue() * oran)),
            int((birinci.alpha() * ters) + (ikinci.alpha() * oran)),
        )

    def _isim_kisaltmasi(self):
        kelimeler = [kelime for kelime in self.kart.sporcu_adi.split() if kelime]
        if not kelimeler:
            return "SP"
        if len(kelimeler) == 1:
            return kelimeler[0][:2].upper()
        return (kelimeler[0][0] + kelimeler[-1][0]).upper()

    def _dosya_uyumlu_isim(self):
        sade = unicodedata.normalize("NFKD", self.kart.sporcu_adi).encode("ascii", "ignore").decode("ascii")
        sade = "_".join(parca for parca in sade.replace("-", " ").split() if parca)
        return sade

    def _harici_arka_plan_yolu(self):
        taban = self._dosya_uyumlu_isim()
        if taban in self.HARICI_YOL_ONBELLEGI:
            return self.HARICI_YOL_ONBELLEGI[taban]

        if not KART_ARKA_PLAN_KLASORU.exists():
            self.HARICI_YOL_ONBELLEGI[taban] = None
            return None

        adaylar = [
            taban,
            taban.lower(),
            taban.title(),
            self.kart.sporcu_adi.replace(" ", "_"),
        ]
        uzantilar = (".png", ".jpg", ".jpeg", ".webp")

        for aday in adaylar:
            for uzanti in uzantilar:
                yol = KART_ARKA_PLAN_KLASORU / f"{aday}{uzanti}"
                if yol.exists():
                    self.HARICI_YOL_ONBELLEGI[taban] = yol
                    return yol

        self.HARICI_YOL_ONBELLEGI[taban] = None
        return None

    def _kaynak_pixmapi_al(self, yol):
        if yol is None:
            return None
        anahtar = str(yol)
        if anahtar not in self.KAYNAK_PIXMAP_ONBELLEGI:
            self.KAYNAK_PIXMAP_ONBELLEGI[anahtar] = QPixmap(anahtar)
        return self.KAYNAK_PIXMAP_ONBELLEGI[anahtar]

    def _arka_plan_onbellek_anahtari(self, width, height):
        harici_yol = self._harici_arka_plan_yolu()
        return (
            self.kart.sporcu_id,
            type(self.kart).__name__,
            self.mode,
            width,
            height,
            str(harici_yol) if harici_yol is not None else "",
        )

    def _kaplayarak_pixmap_ciz(self, painter, rect, pixmap):
        if pixmap.isNull():
            return

        oran = max(rect.width() / max(1, pixmap.width()), rect.height() / max(1, pixmap.height()))
        hedef_genislik = int(pixmap.width() * oran)
        hedef_yukseklik = int(pixmap.height() * oran)
        hedef_x = rect.x() - int((hedef_genislik - rect.width()) / 2)
        hedef_y = rect.y() - int((hedef_yukseklik - rect.height()) / 2)
        painter.drawPixmap(QRect(hedef_x, hedef_y, hedef_genislik, hedef_yukseklik), pixmap)

    def _spor_cizgilerini_ciz(self, painter, width, height, seed, vurgu):
        cizgi_kalemi = QPen(vurgu, max(1, int(min(width, height) / 80)))
        painter.setPen(cizgi_kalemi)
        sporcu_turu = type(self.kart).__name__
        if sporcu_turu == "Futbolcu":
            saha = QRect(int(width * 0.08), int(height * 0.18), int(width * 0.84), int(height * 0.6))
            painter.drawRoundedRect(saha, 12, 12)
            painter.drawLine(saha.center().x(), saha.top(), saha.center().x(), saha.bottom())
            yaricap = max(10, int(min(width, height) * 0.11))
            painter.drawEllipse(saha.center(), yaricap, yaricap)
        elif sporcu_turu == "Basketbolcu":
            painter.drawArc(int(width * 0.12), int(height * 0.14), int(width * 0.76), int(height * 0.76), 35 * 16, 110 * 16)
            painter.drawArc(int(width * 0.2), int(height * 0.22), int(width * 0.6), int(height * 0.6), 205 * 16, 110 * 16)
            painter.drawLine(int(width * 0.18), int(height * 0.82), int(width * 0.82), int(height * 0.82))
        else:
            net_y = int(height * (0.42 + ((seed % 7) * 0.01)))
            painter.drawLine(int(width * 0.08), net_y, int(width * 0.92), net_y)
            for oran in (0.18, 0.32, 0.46, 0.60, 0.74, 0.88):
                x = int(width * oran)
                painter.drawLine(x, int(height * 0.2), x, int(height * 0.72))

    def _renk_katmani_anim_kur(self):
        self.renk_katmani_anim = QVariantAnimation(self)
        self.renk_katmani_anim.setDuration(240)
        self.renk_katmani_anim.setEasingCurve(QEasingCurve.Type.OutCubic)
        self.renk_katmani_anim.valueChanged.connect(self._renk_katmani_anim_degisti)

    def _renk_katmani_anim_degisti(self, deger):
        self.renk_katmani_opakligi = float(deger)
        self.update()

    def _hedef_renk_katmani_opakligi(self):
        if self.mode == "table" or self.hovered or self.selected:
            return 0.0
        return 1.0

    def _renk_katmanini_guncelle(self, animated=True):
        hedef = self._hedef_renk_katmani_opakligi()
        if abs(self.renk_katmani_opakligi - hedef) < 0.001:
            self.renk_katmani_opakligi = hedef
            self.update()
            return

        self.renk_katmani_anim.stop()
        if animated:
            self.renk_katmani_anim.setStartValue(self.renk_katmani_opakligi)
            self.renk_katmani_anim.setEndValue(hedef)
            self.renk_katmani_anim.start()
        else:
            self.renk_katmani_opakligi = hedef
            self.update()

    def _arka_plan_pixmap_olustur(self, width, height):
        onbellek_anahtari = self._arka_plan_onbellek_anahtari(width, height)
        onbellekte = self.ARKA_PLAN_PIXMAP_ONBELLEGI.get(onbellek_anahtari)
        if onbellekte is not None:
            return onbellekte

        pixmap = QPixmap(width, height)
        pixmap.fill(Qt.GlobalColor.transparent)

        seed = self._kart_tohumu()
        ana_renk = QColor(self.renk)
        koyu = self._renk_karistir(ana_renk, QColor("#04070b"), 0.82)
        orta = self._renk_karistir(ana_renk, QColor("#0d1620"), 0.62)
        vurgu = self._renk_karistir(ana_renk, QColor("#effaff"), 0.28)
        vurgu.setAlpha(78)

        painter = QPainter(pixmap)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)

        yaricap = max(10, int((20 if self.mode == "hand" else 24) * self.scale))
        yol = QPainterPath()
        yol.addRoundedRect(0.0, 0.0, float(width), float(height), float(yaricap), float(yaricap))
        painter.setClipPath(yol)

        harici_yol = self._harici_arka_plan_yolu()
        if harici_yol is not None:
            self._kaplayarak_pixmap_ciz(painter, QRect(0, 0, width, height), self._kaynak_pixmapi_al(harici_yol))
            fotograf_kaplama = QLinearGradient(0, 0, width, height)
            fotograf_kaplama.setColorAt(0.0, QColor(4, 8, 12, 72))
            fotograf_kaplama.setColorAt(0.42, QColor(6, 12, 18, 108))
            fotograf_kaplama.setColorAt(1.0, QColor(2, 6, 10, 168))
            painter.fillRect(0, 0, width, height, fotograf_kaplama)
        else:
            ana_gradyan = QLinearGradient(0, 0, width, height)
            ana_gradyan.setColorAt(0.0, QColor("#141b20"))
            ana_gradyan.setColorAt(0.35, QColor("#1b2730"))
            ana_gradyan.setColorAt(1.0, QColor("#05080d"))
            painter.fillRect(0, 0, width, height, ana_gradyan)

        harf_font = spor_font(max(28, int(width * 0.28)), family="Impact", weight=QFont.Weight.Black, spacing=1.0, uppercase=True, stretch=86)
        painter.setFont(harf_font)
        painter.setPen(QColor(255, 255, 255, 28))
        painter.drawText(QRect(int(width * 0.08), int(height * 0.48), int(width * 0.8), int(height * 0.26)), Qt.AlignmentFlag.AlignLeft, self._isim_kisaltmasi())

        takim_font = spor_font(max(8, int(width * 0.075)), family="Arial Black", weight=QFont.Weight.Bold, spacing=0.8, uppercase=True, stretch=92)
        painter.setFont(takim_font)
        painter.setPen(QColor(255, 255, 255, 34))
        painter.drawText(
            QRect(int(width * 0.1), int(height * 0.8), int(width * 0.8), int(height * 0.12)),
            Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter,
            self.kart.sporcu_takim[:18].upper(),
        )

        painter.end()
        self.ARKA_PLAN_PIXMAP_ONBELLEGI[onbellek_anahtari] = pixmap
        return pixmap

    def _arka_plan_pixmap_guncelle(self):
        boyut = (max(1, self.width()), max(1, self.height()))
        if self.arka_plan_boyutu == boyut and self.arka_plan_pixmap is not None:
            return
        self.arka_plan_boyutu = boyut
        self.arka_plan_pixmap = self._arka_plan_pixmap_olustur(*boyut)

    def _golge_kur(self):
        self.shadow = QGraphicsDropShadowEffect(self)
        self.shadow.setColor(QColor(self.renk))
        self.setGraphicsEffect(self.shadow)

    def olcek_uygula(self, scale):
        self.scale = scale
        mode_scale = scale * (1.08 if self.mode == "table" else 1.0)

        margin = max(4, int(11 * mode_scale))
        spacing = max(3, int(6 * mode_scale))
        ust_spacing = max(4, int(6 * mode_scale))
        alt_spacing = max(5, int(9 * mode_scale))
        logo_px = max(16, int((24 if self.mode == "hand" else 36) * mode_scale))
        isim_px = max(10, int((15 if self.mode == "hand" else 19) * mode_scale))
        takim_px = max(8, int((11 if self.mode == "hand" else 13) * mode_scale))
        alt_px = max(7, int((8 if self.mode == "hand" else 10) * mode_scale))
        alt_sol_sol_bosluk = max(6, int(10 * mode_scale))
        alt_sol_alt_bosluk = max(8, int(16 * mode_scale))

        self.layout.setContentsMargins(margin, margin, margin, margin)
        self.layout.setSpacing(spacing)
        self.alt_sol_metin.setContentsMargins(alt_sol_sol_bosluk, 0, 0, alt_sol_alt_bosluk)
        self.alt_sol_metin.setSpacing(max(0, int(2 * mode_scale)))

        self.lbl_logo.setStyleSheet(
            f"font-size: {logo_px}px; background: transparent; padding-left: 0px; padding-top: 0px;"
        )
        self.ust_layout.setSpacing(ust_spacing)
        self.alt_satir.setSpacing(alt_spacing)
        self.lbl_isim.setFont(spor_font(isim_px, family="Impact", weight=QFont.Weight.Black, spacing=0.25, stretch=88))
        self.lbl_takim.setFont(spor_font(takim_px, family="Helvetica", weight=QFont.Weight.Bold, spacing=0.1, stretch=94))
        self.lbl_alt.setFont(spor_font(alt_px, family="Helvetica", weight=QFont.Weight.Bold, spacing=0.2, uppercase=True, stretch=95))

        isim_renk = QColor("#ffffff")
        takim_renk = QColor("#8ff7d0")
        self.isim_shadow.setColor(QColor(0, 0, 0, 220))
        self.isim_shadow.setBlurRadius(max(8, int(16 * mode_scale)))
        self.isim_shadow.setOffset(0, max(1, int(2 * mode_scale)))
        self.takim_shadow.setColor(QColor(0, 0, 0, 200))
        self.takim_shadow.setBlurRadius(max(6, int(12 * mode_scale)))
        self.takim_shadow.setOffset(0, 1)
        self.lbl_isim.setStyleSheet(f"color: {isim_renk.name()}; background: transparent;")
        self.lbl_takim.setStyleSheet(f"color: {takim_renk.name()}; background: transparent;")

        self._stili_uygula()

    def set_selected(self, selected):
        self.selected = selected
        self._stili_uygula()
        self._renk_katmanini_guncelle(animated=True)

    def set_hovered(self, hovered):
        self.hovered = hovered
        self._stili_uygula()
        self._renk_katmanini_guncelle(animated=True)

    def _stili_uygula(self):
        shadow_scale = 1.5 if self.hovered else 1.15
        shadow_blur = max(10, int((28 if self.mode == "table" else 18) * self.scale * shadow_scale))
        shadow_offset = max(2, int((8 if self.mode == "table" else 5) * self.scale * shadow_scale))
        shadow_color = QColor(self.renk)
        shadow_color.setAlpha(255 if self.hovered else 210)
        self.shadow.setBlurRadius(shadow_blur)
        self.shadow.setOffset(0, shadow_offset)
        self.shadow.setColor(shadow_color)

        self.setStyleSheet(
            f"""
            QLabel {{
                background: transparent;
                color: #eef8ff;
            }}
            QLabel#logo {{
                color: #ffffff;
            }}
            QLabel#isim {{
                color: #ffffff;
                font-weight: 900;
            }}
            QLabel#takim {{
                color: #8ff7d0;
            }}
            QLabel#alt {{
                color: #d4e8f7;
            }}
            """
        )
        self._arka_plan_pixmap_guncelle()
        self.update()

    def resizeEvent(self, event):
        self.arka_plan_boyutu = None
        self._arka_plan_pixmap_guncelle()
        super().resizeEvent(event)

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        painter.setRenderHint(QPainter.RenderHint.SmoothPixmapTransform)

        rect = self.rect().adjusted(1, 1, -1, -1)
        radius = max(10, int((20 if self.mode == "hand" else 24) * self.scale))
        border = QColor("#f3fdff") if self.selected else QColor(self.renk)
        border_width = 3 if self.hovered or self.selected else 2

        yol = QPainterPath()
        yol.addRoundedRect(float(rect.x()), float(rect.y()), float(rect.width()), float(rect.height()), float(radius), float(radius))
        painter.setClipPath(yol)

        self._arka_plan_pixmap_guncelle()
        if self.arka_plan_pixmap is not None:
            painter.drawPixmap(rect, self.arka_plan_pixmap)

        if self.renk_katmani_opakligi > 0.001:
            seed = self._kart_tohumu()
            ana_renk = QColor(self.renk)
            vurgu = self._renk_karistir(ana_renk, QColor("#effaff"), 0.28)
            vurgu.setAlpha(int(78 * self.renk_katmani_opakligi))

            isik_x = int(rect.width() * (0.22 + ((seed % 13) * 0.03)))
            isik_y = int(rect.height() * (0.18 + ((seed % 9) * 0.025)))
            parlama = QRadialGradient(isik_x, isik_y, max(rect.width(), rect.height()) * 0.55)
            parlama.setColorAt(0.0, QColor(ana_renk.red(), ana_renk.green(), ana_renk.blue(), int(160 * self.renk_katmani_opakligi)))
            parlama.setColorAt(0.45, QColor(ana_renk.red(), ana_renk.green(), ana_renk.blue(), int(58 * self.renk_katmani_opakligi)))
            parlama.setColorAt(1.0, QColor(0, 0, 0, 0))
            painter.fillRect(rect, parlama)

            cizgi_kalinlik = max(8, int(rect.width() * 0.12))
            for offset in range(-1, 3):
                x1 = rect.x() + int(rect.width() * (-0.15 + (offset * 0.26) + ((seed % 5) * 0.01)))
                y1 = rect.y() + int(rect.height() * 0.08)
                x2 = x1 + int(rect.width() * 0.42)
                y2 = rect.y() + int(rect.height() * 0.92)
                cizgi = QColor(vurgu)
                cizgi.setAlpha(max(0, int((38 - (offset * 4)) * self.renk_katmani_opakligi)))
                painter.setPen(QPen(cizgi, cizgi_kalinlik))
                painter.drawLine(x1, y1, x2, y2)

            painter.save()
            painter.translate(rect.topLeft())
            self._spor_cizgilerini_ciz(painter, rect.width(), rect.height(), seed, vurgu)
            painter.restore()

        kaplama = QLinearGradient(rect.left(), rect.top(), rect.right(), rect.bottom())
        if self.hovered or self.selected or self.mode == "table":
            kaplama.setColorAt(0.0, QColor(8, 14, 20, 42))
            kaplama.setColorAt(0.16, QColor(255, 255, 255, 8))
            kaplama.setColorAt(0.52, QColor(5, 10, 16, 38))
            kaplama.setColorAt(1.0, QColor(2, 6, 10, 78))
        else:
            kaplama.setColorAt(0.0, QColor(8, 14, 20, 96))
            kaplama.setColorAt(0.16, QColor(255, 255, 255, 16))
            kaplama.setColorAt(0.52, QColor(5, 10, 16, 92))
            kaplama.setColorAt(1.0, QColor(2, 6, 10, 148))
        painter.fillRect(rect, kaplama)

        ust_parlaklik = QLinearGradient(rect.left(), rect.top(), rect.left(), rect.top() + int(rect.height() * 0.34))
        ust_parlaklik.setColorAt(0.0, QColor(255, 255, 255, 24 if (self.hovered or self.selected or self.mode == "table") else 38))
        ust_parlaklik.setColorAt(1.0, QColor(255, 255, 255, 0))
        painter.fillRect(rect, ust_parlaklik)

        if self.hovered:
            hover_isik = QRadialGradient(rect.center().x(), rect.center().y(), max(rect.width(), rect.height()) * 0.52)
            hover_isik.setColorAt(0.0, QColor(border.red(), border.green(), border.blue(), 52))
            hover_isik.setColorAt(1.0, QColor(0, 0, 0, 0))
            painter.fillRect(rect, hover_isik)

        painter.setClipping(False)
        painter.setPen(QPen(border, border_width))
        painter.drawRoundedRect(rect, radius, radius)


class KartArkaGorunumu(QFrame):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.scale = 1.0
        self.setObjectName("backCard")

        self.layout = QVBoxLayout(self)
        self.layout.setContentsMargins(8, 8, 8, 8)
        self.layout.setSpacing(4)

        self.lbl_logo = QLabel("🃏")
        self.lbl_logo.setAlignment(Qt.AlignmentFlag.AlignCenter)

        self.lbl_yazi = QLabel("Rakip")
        self.lbl_yazi.setAlignment(Qt.AlignmentFlag.AlignCenter)

        self.layout.addStretch(1)
        self.layout.addWidget(self.lbl_logo)
        self.layout.addWidget(self.lbl_yazi)
        self.layout.addStretch(1)

        self.shadow = QGraphicsDropShadowEffect(self)
        self.shadow.setColor(QColor("#30d7ff"))
        self.setGraphicsEffect(self.shadow)

        self.olcek_uygula(1.0)

    def olcek_uygula(self, scale):
        self.scale = scale

        margin = max(3, int(8 * scale))
        logo_px = max(12, int(22 * scale))
        text_px = max(6, int(8 * scale))
        radius = max(6, int(16 * scale))
        blur = max(5, int(14 * scale))

        self.layout.setContentsMargins(margin, margin, margin, margin)
        self.lbl_logo.setStyleSheet(f"font-size: {logo_px}px; color: #dff6ff; background: transparent;")
        self.lbl_yazi.setFont(QFont("Arial", text_px, QFont.Weight.Bold))
        self.lbl_yazi.setStyleSheet("color: #8ba6b8; background: transparent;")
        self.shadow.setBlurRadius(blur)
        self.shadow.setOffset(0, max(2, int(4 * scale)))

        self.setStyleSheet(
            f"""
            QFrame#backCard {{
                background: qlineargradient(
                    x1: 0, y1: 0, x2: 1, y2: 1,
                    stop: 0 #05080b,
                    stop: 0.5 #0d141a,
                    stop: 1 #101920
                );
                border: 2px solid rgba(92, 132, 168, 0.72);
                border-radius: {radius}px;
            }}
            """
        )


class ElKartYuvasi(QWidget):
    tiklandi = pyqtSignal(object)
    hover_basladi = pyqtSignal(object)
    hover_bitti = pyqtSignal(object)

    def __init__(self, kart, parent=None):
        super().__init__(parent)
        self.kart = kart
        self.scale = 1.0
        self.base_width = 0
        self.base_height = 0
        self.selected = False

        self.setAttribute(Qt.WidgetAttribute.WA_Hover, True)
        self.setCursor(Qt.CursorShape.PointingHandCursor)

        self.gorunum = KartGorunumu(kart, mode="hand", parent=self)
        self.animasyon = QPropertyAnimation(self, b"geometry", self)
        self.animasyon.setDuration(240)
        self.animasyon.setEasingCurve(QEasingCurve.Type.OutCubic)

        self.olcek_uygula(1.0)

    def olcek_uygula(self, scale):
        self.scale = scale
        self.base_width = max(78, int(146 * scale))
        self.base_height = max(124, int(222 * scale))
        self.resize(self.base_width, self.base_height)
        self._gorunumu_guncelle()

    def _gorunumu_guncelle(self):
        oran = self.width() / max(1, self.base_width)
        self.gorunum.setGeometry(self.rect())
        self.gorunum.olcek_uygula(self.scale * oran)
        self.gorunum.set_selected(self.selected)

    def set_selected(self, selected):
        self.selected = selected
        self.gorunum.set_selected(selected)

    def set_hovered(self, hovered):
        self.gorunum.set_hovered(hovered)

    def geometriye_git(self, rect, animated=True):
        if animated:
            self.animasyon.stop()
            self.animasyon.setStartValue(self.geometry())
            self.animasyon.setEndValue(rect)
            self.animasyon.start()
        else:
            self.setGeometry(rect)

    def resizeEvent(self, event):
        self._gorunumu_guncelle()
        super().resizeEvent(event)

    def enterEvent(self, event):
        self.hover_basladi.emit(self)
        super().enterEvent(event)

    def leaveEvent(self, event):
        self.hover_bitti.emit(self)
        super().leaveEvent(event)

    def mousePressEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton:
            self.tiklandi.emit(self)
        super().mousePressEvent(event)


class RakipKartYuvasi(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.scale = 1.0
        self.base_width = 0
        self.base_height = 0
        self.gorunum = KartArkaGorunumu(self)
        self.olcek_uygula(1.0)

    def olcek_uygula(self, scale):
        self.scale = scale
        self.base_width = max(42, int(86 * scale))
        self.base_height = max(58, int(122 * scale))
        self.resize(self.base_width, self.base_height)
        self.gorunum.setGeometry(self.rect())
        self.gorunum.olcek_uygula(scale)

    def resizeEvent(self, event):
        self.gorunum.setGeometry(self.rect())
        super().resizeEvent(event)


class OyuncuElAlani(QFrame):
    kart_secildi = pyqtSignal(object)
    hover_kart_degisti = pyqtSignal(object)

    def __init__(self, interactive=True, parent=None):
        super().__init__(parent)
        self.interactive = interactive
        self.scale = 1.0
        self.kart_widgetleri = []
        self.hovered_widget = None
        self.selected_widget = None

        self.setObjectName("handArea")
        self.setMouseTracking(True)
        self.setMinimumHeight(170)

    def _el_min_yuksekligi(self):
        if self.interactive:
            base_h = max(124, int(222 * self.scale))
            hover_h = int(base_h * 1.09)
            hover_raise = max(12, int(26 * self.scale))
            top_padding = max(8, int(18 * self.scale))
            bottom_padding = max(10, int(20 * self.scale))
            return max(156, hover_h + hover_raise + top_padding + bottom_padding)

        base_h = max(58, int(122 * self.scale))
        top_padding = max(6, int(14 * self.scale))
        bottom_padding = max(6, int(14 * self.scale))
        return max(92, base_h + top_padding + bottom_padding)

    def kartlari_ayarla(self, kartlar, scale, selected_card=None):
        self.scale = scale
        self.hovered_widget = None

        while self.kart_widgetleri:
            self.kart_widgetleri.pop().deleteLater()

        self.selected_widget = None

        for kart in kartlar:
            if self.interactive:
                widget = ElKartYuvasi(kart, self)
                widget.tiklandi.connect(self._kart_tiklandi)
                widget.hover_basladi.connect(self._hover_basladi)
                widget.hover_bitti.connect(self._hover_bitti)
            else:
                widget = RakipKartYuvasi(self)

            widget.olcek_uygula(scale)
            widget.show()
            self.kart_widgetleri.append(widget)

            if self.interactive and selected_card is kart:
                self.selected_widget = widget
                widget.set_selected(True)

        self._yerlesim_guncelle(animated=False)

    def olcek_uygula(self, scale):
        self.scale = scale
        min_height = self._el_min_yuksekligi()
        self.setMinimumHeight(min_height)

        if self.interactive:
            radius = max(10, int(20 * scale))
            self.setStyleSheet(
                f"""
                QFrame#handArea {{
                    background: qlineargradient(
                        x1: 0, y1: 0, x2: 1, y2: 1,
                        stop: 0 rgba(2, 8, 10, 0.96),
                        stop: 1 rgba(9, 18, 24, 0.94)
                    );
                    border: 1px solid rgba(43, 203, 186, 0.22);
                    border-radius: {radius}px;
                }}
                """
            )
        else:
            self.setStyleSheet("background: transparent; border: none;")

        for widget in self.kart_widgetleri:
            widget.olcek_uygula(scale)

        self._yerlesim_guncelle(animated=False)

    def secimi_temizle(self):
        if self.selected_widget is not None:
            self.selected_widget.set_selected(False)
        self.selected_widget = None
        self._yerlesim_guncelle(animated=True)

    def ilk_kart_rect(self):
        if not self.kart_widgetleri:
            return None
        widget = self.kart_widgetleri[-1]
        return QRect(widget.mapToGlobal(QPoint(0, 0)), widget.size())

    def _kart_tiklandi(self, widget):
        if self.selected_widget is widget:
            widget.set_selected(False)
            self.selected_widget = None
            self._yerlesim_guncelle(animated=True)
            self.kart_secildi.emit(None)
            return

        if self.selected_widget is not None and self.selected_widget is not widget:
            self.selected_widget.set_selected(False)

        self.selected_widget = widget
        widget.set_selected(True)
        self._yerlesim_guncelle(animated=True)
        self.kart_secildi.emit(widget)

    def _hover_basladi(self, widget):
        if not self.interactive:
            return
        self.hovered_widget = widget
        widget.set_hovered(True)
        self.hover_kart_degisti.emit(widget.kart)
        self._yerlesim_guncelle(animated=True)

    def _hover_bitti(self, widget):
        if self.hovered_widget is widget:
            self.hovered_widget = None
            self.hover_kart_degisti.emit(None)
        widget.set_hovered(False)
        self._yerlesim_guncelle(animated=True)

    def _yerlesim_guncelle(self, animated):
        if not self.kart_widgetleri:
            return

        base_w = self.kart_widgetleri[0].base_width
        base_h = self.kart_widgetleri[0].base_height
        padding = max(6, int((18 if self.interactive else 10) * self.scale))
        top_clearance = max(padding, int((26 if self.interactive else 12) * self.scale))
        bottom_clearance = max(padding, int((18 if self.interactive else 10) * self.scale))
        avail_w = max(base_w, self.width() - (padding * 2))
        logo_visible = max(24, int(base_w * 0.28))
        overlap_step = logo_visible

        adet = len(self.kart_widgetleri)
        if adet == 1:
            step = 0
        else:
            max_step = max(4, int((avail_w - base_w) / (adet - 1)))
            step = min(overlap_step, max_step)

        total_w = base_w + (step * (adet - 1))
        start_x = padding
        base_y = max(top_clearance, self.height() - base_h - bottom_clearance)
        hover_raise = max(12, int(26 * self.scale))
        hover_width = int(base_w * 1.09)
        hover_height = int(base_h * 1.09)
        hover_reveal_margin = max(10, int(18 * self.scale))
        # Spread the right side far enough so the hovered card is fully visible
        # without changing its natural z-order in the stack.
        hover_shift = max(int(base_w * 0.82), hover_width - step + hover_reveal_margin)

        for index, widget in enumerate(self.kart_widgetleri):
            x = start_x + (index * step)
            y = base_y

            if self.interactive and self.hovered_widget is not None:
                hover_index = self.kart_widgetleri.index(self.hovered_widget)
                if index > hover_index:
                    x += hover_shift

            rect = QRect(x, y, widget.base_width, widget.base_height)

            if self.interactive and widget is self.hovered_widget:
                buyuk_w = hover_width
                buyuk_h = hover_height
                hover_y = max(top_clearance, base_y - hover_raise)
                max_hover_y = max(top_clearance, self.height() - buyuk_h - bottom_clearance)
                rect = QRect(
                    x - int((buyuk_w - widget.base_width) / 2),
                    min(hover_y, max_hover_y),
                    buyuk_w,
                    buyuk_h,
                )

            if self.interactive:
                widget.geometriye_git(rect, animated=animated)
            else:
                widget.setGeometry(rect)

        for widget in self.kart_widgetleri:
            widget.raise_()

        if self.hovered_widget is None and self.selected_widget is not None:
            self.selected_widget.raise_()

    def resizeEvent(self, event):
        self._yerlesim_guncelle(animated=False)
        super().resizeEvent(event)


class MasaAlani(QFrame):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.scale = 1.0
        self.kullanici_kart_widget = None
        self.bilgisayar_kart_widget = None

        self.setObjectName("tableArea")

        self.lbl_baslik = QLabel("Masa", self)
        self.lbl_baslik.setAlignment(Qt.AlignmentFlag.AlignCenter)

        self.lbl_kullanici = QLabel("Sen", self)
        self.lbl_kullanici.setAlignment(Qt.AlignmentFlag.AlignCenter)

        self.lbl_bilgisayar = QLabel("Bilgisayar", self)
        self.lbl_bilgisayar.setAlignment(Qt.AlignmentFlag.AlignCenter)

        self.lbl_vs = QLabel("VS", self)
        self.lbl_vs.setAlignment(Qt.AlignmentFlag.AlignCenter)

        self.olcek_uygula(1.0)

    def olcek_uygula(self, scale):
        self.scale = scale
        min_height = max(220, int(430 * scale))
        radius = max(12, int(28 * scale))
        slot_radius = max(10, int(22 * scale))
        title_px = max(10, int(18 * scale))
        side_px = max(8, int(11 * scale))
        vs_px = max(18, int(28 * scale))

        self.setMinimumHeight(min_height)
        self.setStyleSheet(
            f"""
            QFrame#tableArea {{
                background: qlineargradient(
                    x1: 0, y1: 0, x2: 1, y2: 1,
                    stop: 0 #040708,
                    stop: 0.5 #091116,
                    stop: 1 #091014
                );
                border: 1px solid rgba(48, 215, 255, 0.18);
                border-radius: {radius}px;
            }}
            QFrame#tableSlot {{
                background: rgba(255, 255, 255, 0.03);
                border: 1px dashed rgba(92, 255, 196, 0.16);
                border-radius: {slot_radius}px;
            }}
            """
        )

        self.lbl_baslik.setStyleSheet(
            f"color: #dbfbff; font-size: {title_px}px; font-weight: 700; background: transparent;"
        )
        side_style = f"color: #9fd7d7; font-size: {side_px}px; font-weight: 700; background: transparent;"
        self.lbl_kullanici.setStyleSheet(side_style)
        self.lbl_bilgisayar.setStyleSheet(side_style)
        self.lbl_vs.setStyleSheet(
            f"color: rgba(141, 255, 214, 0.88); font-size: {vs_px}px; font-weight: 800; background: transparent;"
        )

        if self.kullanici_kart_widget is not None:
            self.kullanici_kart_widget.olcek_uygula(scale * 1.02)
        if self.bilgisayar_kart_widget is not None:
            self.bilgisayar_kart_widget.olcek_uygula(scale * 1.02)

        self._yerlesim_guncelle()

    def kartlari_temizle(self):
        for widget in (self.kullanici_kart_widget, self.bilgisayar_kart_widget):
            if widget is not None:
                widget.deleteLater()
        self.kullanici_kart_widget = None
        self.bilgisayar_kart_widget = None

    def kullanici_hedef_rect(self):
        return self._hedef_rect("left")

    def bilgisayar_hedef_rect(self):
        return self._hedef_rect("right")

    def _hedef_rect(self, side):
        genislik = max(110, int(174 * self.scale))
        yukseklik = max(158, int(genislik * 1.42))
        bosluk = max(26, int(90 * self.scale))
        y = max(40, int((self.height() - yukseklik) / 2) + int(18 * self.scale))
        merkez = int(self.width() / 2)

        if side == "left":
            x = merkez - bosluk - genislik
        else:
            x = merkez + bosluk

        return QRect(x, y, genislik, yukseklik)

    def kartlari_goster(self, kullanici_kart, bilgisayar_kart):
        self.kartlari_temizle()

        if kullanici_kart is not None:
            self.kullanici_kart_widget = KartGorunumu(kullanici_kart, mode="table", parent=self)
            self.kullanici_kart_widget.olcek_uygula(self.scale * 1.02)
            self.kullanici_kart_widget.setGeometry(self.kullanici_hedef_rect())
            self.kullanici_kart_widget.show()

        if bilgisayar_kart is not None:
            self.bilgisayar_kart_widget = KartGorunumu(bilgisayar_kart, mode="table", parent=self)
            self.bilgisayar_kart_widget.olcek_uygula(self.scale * 1.02)
            self.bilgisayar_kart_widget.setGeometry(self.bilgisayar_hedef_rect())
            self.bilgisayar_kart_widget.show()

        self._yerlesim_guncelle()

    def _yerlesim_guncelle(self):
        self.lbl_baslik.setGeometry(0, max(8, int(14 * self.scale)), self.width(), max(20, int(28 * self.scale)))

        self.lbl_vs.adjustSize()
        self.lbl_vs.move(int((self.width() - self.lbl_vs.width()) / 2), int((self.height() - self.lbl_vs.height()) / 2))

        left_rect = self.kullanici_hedef_rect()
        right_rect = self.bilgisayar_hedef_rect()

        self.lbl_kullanici.setGeometry(left_rect.x(), left_rect.bottom() + max(4, int(8 * self.scale)), left_rect.width(), max(16, int(22 * self.scale)))
        self.lbl_bilgisayar.setGeometry(right_rect.x(), right_rect.bottom() + max(4, int(8 * self.scale)), right_rect.width(), max(16, int(22 * self.scale)))

        if self.kullanici_kart_widget is not None:
            self.kullanici_kart_widget.setGeometry(left_rect)
        if self.bilgisayar_kart_widget is not None:
            self.bilgisayar_kart_widget.setGeometry(right_rect)

    def resizeEvent(self, event):
        self._yerlesim_guncelle()
        super().resizeEvent(event)


class KartDetayPaneli(QFrame):
    RENKLER = {
        "Futbolcu": QColor("#27d86c"),
        "Basketbolcu": QColor("#ff9a00"),
        "Voleybolcu": QColor("#43b7ff"),
    }

    def __init__(self, parent=None):
        super().__init__(parent)
        self.scale = 1.0
        self.setObjectName("detailPanel")
        self.aktif_vurgu_rengi = QColor("#ff9a00")

        self.layout = QVBoxLayout(self)

        self.lbl_baslik = QLabel("Kart Analizi")
        self.lbl_baslik.setObjectName("detailTitle")

        self.lbl_ad = QLabel("Bir kart seç")
        self.lbl_ad.setObjectName("detailName")
        self.lbl_ad.setWordWrap(True)

        self.lbl_takim = QLabel("Seçilen kartın bilgileri burada görünür.")
        self.lbl_takim.setObjectName("detailTeam")
        self.lbl_takim.setWordWrap(True)

        self.lbl_enerji = QLabel("Enerji Seviyesi")
        self.lbl_enerji.setObjectName("detailLabel")

        self.lbl_enerji_yuzde = QLabel("0%")
        self.lbl_enerji_yuzde.setObjectName("detailPercent")
        self.lbl_enerji_yuzde.setAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)

        enerji_satiri = QHBoxLayout()
        enerji_satiri.addWidget(self.lbl_enerji)
        enerji_satiri.addStretch(1)
        enerji_satiri.addWidget(self.lbl_enerji_yuzde)

        self.bar_enerji = QProgressBar()
        self.bar_enerji.setRange(0, 100)
        self.bar_enerji.setTextVisible(False)

        self.lbl_alt_sol = QLabel("Seviye 1")
        self.lbl_alt_sol.setObjectName("detailSubLeft")
        self.lbl_alt_sag = QLabel("Yetenek: Yok")
        self.lbl_alt_sag.setObjectName("detailSubRight")
        self.lbl_alt_sag.setAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)

        alt_satir = QHBoxLayout()
        alt_satir.addWidget(self.lbl_alt_sol)
        alt_satir.addStretch(1)
        alt_satir.addWidget(self.lbl_alt_sag)

        self.istat_grid = QGridLayout()
        self.istat_grid.setContentsMargins(0, 0, 0, 0)

        self.istat_kutulari = []
        for index in range(4):
            kutu = QFrame()
            kutu.setObjectName("detailStatBox")
            kutu_layout = QVBoxLayout(kutu)
            kutu_layout.setContentsMargins(12, 12, 12, 12)
            kutu_layout.setSpacing(6)

            lbl_kategori = QLabel("-")
            lbl_kategori.setObjectName("detailStatLabel")
            lbl_deger = QLabel("0")
            lbl_deger.setObjectName("detailStatValue")

            kutu_layout.addWidget(lbl_kategori)
            kutu_layout.addWidget(lbl_deger)
            kutu_layout.addStretch(1)

            self.istat_grid.addWidget(kutu, index // 2, index % 2)
            self.istat_kutulari.append((kutu, lbl_kategori, lbl_deger))

        self.layout.addWidget(self.lbl_baslik)
        self.layout.addWidget(self.lbl_ad)
        self.layout.addWidget(self.lbl_takim)
        self.layout.addSpacing(4)
        self.layout.addLayout(enerji_satiri)
        self.layout.addWidget(self.bar_enerji)
        self.layout.addLayout(alt_satir)
        self.layout.addSpacing(6)
        self.layout.addLayout(self.istat_grid)
        self.layout.addStretch(1)

        self.enerji_anim = QPropertyAnimation(self.bar_enerji, b"value", self)
        self.enerji_anim.setDuration(420)
        self.enerji_anim.setEasingCurve(QEasingCurve.Type.OutCubic)

        self.renk_anim = QVariantAnimation(self)
        self.renk_anim.setDuration(420)
        self.renk_anim.setEasingCurve(QEasingCurve.Type.OutCubic)
        self.renk_anim.valueChanged.connect(self._vurgu_rengini_uygula)

        self.olcek_uygula(1.0)
        self.karti_goster(None)

    def _istatistikleri_al(self, kart):
        kart_tipi = type(kart).__name__
        if kart_tipi == "Basketbolcu":
            return [
                ("Üçlük", kart.ucluk),
                ("İkilik", kart.ikilik),
                ("Serbest Atış", kart.serbest_atis),
                ("Dayanıklılık", kart.dayaniklilik),
            ]
        if kart_tipi == "Futbolcu":
            return [
                ("Penaltı", kart.penalti),
                ("Serbest Vuruş", kart.serbest_vurus),
                ("Birebir", kart.kaleci_karsi_karsiya),
                ("Dayanıklılık", kart.dayaniklilik),
            ]
        return [
            ("Servis", kart.servis),
            ("Blok", kart.blok),
            ("Smaç", kart.smac),
            ("Dayanıklılık", kart.dayaniklilik),
        ]

    def karti_goster(self, kart):
        if kart is None:
            self.lbl_ad.setText("Bir kart seç")
            self.lbl_takim.setText("Seçilen kartın istatistikleri burada görünür.")
            self.lbl_enerji_yuzde.setText("0%")
            self._enerji_degerini_animasyonla_ayarla(0)
            self.lbl_alt_sol.setText("Seviye 0")
            self.lbl_alt_sag.setText("Yetenek: -")
            for _, lbl_kategori, lbl_deger in self.istat_kutulari:
                lbl_kategori.setText("-")
                lbl_deger.setText("0")
            self._vurgu_renkini_animasyonla_degistir(QColor("#ff9a00"))
            return

        yuzde = int((kart.enerji / max(1, kart.max_enerji)) * 100)
        self.lbl_ad.setText(kart.sporcu_adi.upper())
        self.lbl_takim.setText(kart.sporcu_takim.upper())
        self.lbl_enerji_yuzde.setText(f"{yuzde}%")
        self._enerji_degerini_animasyonla_ayarla(yuzde)
        self.lbl_alt_sol.setText(f"Seviye {kart.seviye}")
        yetenek = kart.ozel_yetenek if kart.ozel_yetenek and kart.ozel_yetenek != "Yok" else "Standart"
        self.lbl_alt_sag.setText(f"Yetenek: {yetenek.upper()}")
        self._vurgu_renkini_animasyonla_degistir(self.RENKLER.get(type(kart).__name__, QColor("#ff9a00")))

        for (baslik, deger), (_, lbl_kategori, lbl_deger) in zip(self._istatistikleri_al(kart), self.istat_kutulari):
            lbl_kategori.setText(baslik.upper())
            lbl_deger.setText(str(deger))

    def _enerji_degerini_animasyonla_ayarla(self, hedef):
        self.enerji_anim.stop()
        self.enerji_anim.setStartValue(self.bar_enerji.value())
        self.enerji_anim.setEndValue(hedef)
        self.enerji_anim.start()

    def _vurgu_renkini_animasyonla_degistir(self, hedef_renk):
        baslangic = QColor(self.aktif_vurgu_rengi)
        hedef = QColor(hedef_renk)
        if baslangic == hedef:
            self._vurgu_rengini_uygula(hedef)
            return
        self.renk_anim.stop()
        self.renk_anim.setStartValue(baslangic)
        self.renk_anim.setEndValue(hedef)
        self.renk_anim.start()

    def _vurgu_rengini_uygula(self, renk):
        self.aktif_vurgu_rengi = QColor(renk)
        self.lbl_enerji_yuzde.setStyleSheet(f"color: {self.aktif_vurgu_rengi.name()};")
        self.lbl_alt_sol.setStyleSheet(f"color: {self.aktif_vurgu_rengi.name()};")
        self._detay_stilini_uygula()

    def olcek_uygula(self, scale):
        self.scale = scale
        self._detay_stilini_uygula()

    def _detay_stilini_uygula(self):
        scale = self.scale
        radius = max(10, int(24 * scale))
        padding = max(8, int(18 * scale))
        gap = max(6, int(10 * scale))

        self.layout.setContentsMargins(padding, padding, padding, padding)
        self.layout.setSpacing(gap)
        self.istat_grid.setHorizontalSpacing(gap)
        self.istat_grid.setVerticalSpacing(gap)

        for kutu, _, _ in self.istat_kutulari:
            kutu.layout().setContentsMargins(max(8, int(14 * scale)), max(8, int(14 * scale)), max(8, int(14 * scale)), max(8, int(14 * scale)))
            kutu.layout().setSpacing(max(2, int(6 * scale)))

        self.setMinimumWidth(max(210, int(340 * scale)))
        self.lbl_baslik.setFont(spor_font(max(10, int(18 * scale)), family="Impact", weight=QFont.Weight.Black, spacing=0.9, uppercase=True, stretch=90))
        self.lbl_ad.setFont(spor_font(max(11, int(18 * scale)), family="Impact", weight=QFont.Weight.Black, spacing=0.4, stretch=88))
        self.lbl_takim.setFont(spor_font(max(8, int(11 * scale)), family="Helvetica", weight=QFont.Weight.Bold, spacing=0.3, stretch=95))
        self.lbl_enerji.setFont(spor_font(max(8, int(11 * scale)), family="Arial Black", weight=QFont.Weight.Bold, spacing=0.6, uppercase=True, stretch=92))
        self.lbl_enerji_yuzde.setFont(spor_font(max(14, int(26 * scale)), family="Impact", weight=QFont.Weight.Black, spacing=0.4, stretch=90))
        self.lbl_alt_sol.setFont(spor_font(max(7, int(10 * scale)), family="Arial Black", weight=QFont.Weight.Bold, spacing=0.3, uppercase=True, stretch=92))
        self.lbl_alt_sag.setFont(spor_font(max(7, int(10 * scale)), family="Arial Black", weight=QFont.Weight.Bold, spacing=0.3, uppercase=True, stretch=92))

        for _, lbl_kategori, lbl_deger in self.istat_kutulari:
            lbl_kategori.setFont(spor_font(max(7, int(10 * scale)), family="Arial Black", weight=QFont.Weight.Bold, spacing=0.5, uppercase=True, stretch=92))
            lbl_deger.setFont(spor_font(max(18, int(32 * scale)), family="Impact", weight=QFont.Weight.Black, spacing=0.3, stretch=88))

        self.setStyleSheet(
            f"""
            QFrame#detailPanel {{
                background: rgba(5, 10, 12, 0.96);
                border: 1px solid {QColor(self.aktif_vurgu_rengi).darker(175).name(QColor.NameFormat.HexArgb)};
                border-radius: {radius}px;
            }}
            QLabel#detailTitle {{
                color: #f4feff;
            }}
            QLabel#detailName {{
                color: #ffffff;
            }}
            QLabel#detailTeam {{
                color: #9fb2c4;
            }}
            QLabel#detailLabel {{
                color: #6f7e8c;
            }}
            QLabel#detailPercent {{
                color: {self.aktif_vurgu_rengi.name()};
            }}
            QLabel#detailSubLeft {{
                color: {self.aktif_vurgu_rengi.name()};
            }}
            QLabel#detailSubRight {{
                color: #69737f;
            }}
            QFrame#detailStatBox {{
                background: #1a212c;
                border: 1px solid rgba(255, 255, 255, 0.04);
                border-radius: {max(10, int(18 * scale))}px;
            }}
            QLabel#detailStatLabel {{
                color: #5f6b78;
            }}
            QLabel#detailStatValue {{
                color: #f6fbff;
            }}
            QProgressBar {{
                background: rgba(255, 255, 255, 0.04);
                border: none;
                border-radius: {max(5, int(9 * scale))}px;
                min-height: {max(10, int(18 * scale))}px;
            }}
            QProgressBar::chunk {{
                background: {self.aktif_vurgu_rengi.name()};
                border-radius: {max(5, int(9 * scale))}px;
            }}
            """
        )


class BaslangicPenceresi(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Akıllı Sporcu Kart Ligi Simülasyonu")
        self._pencere_16_9_ayarla()
        self.ana_pencere = None
        self.ui_scale = 1.0
        self._ui_kur()
        self._olcegi_guncelle()
        self._yanip_sonme_animasyonunu_baslat()

    def _pencere_16_9_ayarla(self):
        self.setMinimumSize(760, 428)
        ekran = QApplication.primaryScreen()
        if ekran is None:
            self.resize(1600, 900)
            return

        alan = ekran.availableGeometry()
        oran = 16 / 9
        genislik = int(alan.width() * 0.9)
        yukseklik = int(genislik / oran)

        if yukseklik > int(alan.height() * 0.9):
            yukseklik = int(alan.height() * 0.9)
            genislik = int(yukseklik * oran)

        self.resize(genislik, yukseklik)
        self.move(
            alan.x() + int((alan.width() - genislik) / 2),
            alan.y() + int((alan.height() - yukseklik) / 2),
        )

    def _ui_kur(self):
        central = ArcadeArkaPlan()
        central.setObjectName("central")
        self.setCentralWidget(central)

        self.root_layout = QVBoxLayout(central)
        self.root_layout.setContentsMargins(24, 24, 24, 24)

        self.icerik_frame = QFrame()
        self.icerik_frame.setObjectName("introFrame")
        self.icerik_layout = QVBoxLayout(self.icerik_frame)

        self.lbl_ust = QLabel("AKILLI SPORCU")
        self.lbl_ust.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.lbl_alt = QLabel("KART LİGİ SİMÜLASYONU")
        self.lbl_alt.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.lbl_alt_aciklama = QLabel("Karanlık sahaya gir, kartını seç ve ligi kazan.")
        self.lbl_alt_aciklama.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.lbl_alt_aciklama.setWordWrap(True)
        self.lbl_baslat = QLabel("PRESS ANY KEY TO START")
        self.lbl_baslat.setAlignment(Qt.AlignmentFlag.AlignCenter)

        self.baslat_opacity = QGraphicsOpacityEffect(self.lbl_baslat)
        self.lbl_baslat.setGraphicsEffect(self.baslat_opacity)

        self.icerik_layout.addStretch(2)
        self.icerik_layout.addWidget(self.lbl_ust)
        self.icerik_layout.addWidget(self.lbl_alt)
        self.icerik_layout.addSpacing(10)
        self.icerik_layout.addWidget(self.lbl_alt_aciklama)
        self.icerik_layout.addStretch(3)
        self.icerik_layout.addWidget(self.lbl_baslat)
        self.icerik_layout.addStretch(1)

        self.root_layout.addWidget(self.icerik_frame)
        self.setFocusPolicy(Qt.FocusPolicy.StrongFocus)
        self.setFocus()

    def _yanip_sonme_animasyonunu_baslat(self):
        self.baslat_anim = QPropertyAnimation(self.baslat_opacity, b"opacity", self)
        self.baslat_anim.setDuration(880)
        self.baslat_anim.setStartValue(0.22)
        self.baslat_anim.setEndValue(1.0)
        self.baslat_anim.setEasingCurve(QEasingCurve.Type.OutCubic)
        self.baslat_anim.setLoopCount(-1)
        self.baslat_anim.start()

    def _olcegi_guncelle(self):
        oran = min(max(1, self.width()) / 1920, max(1, self.height()) / 1080)
        self.ui_scale = max(0.42, min(1.05, oran))
        padding = max(18, int(28 * self.ui_scale))
        radius = max(18, int(34 * self.ui_scale))

        self.root_layout.setContentsMargins(padding, padding, padding, padding)
        self.icerik_layout.setContentsMargins(
            max(18, int(38 * self.ui_scale)),
            max(16, int(34 * self.ui_scale)),
            max(18, int(38 * self.ui_scale)),
            max(16, int(34 * self.ui_scale)),
        )
        self.icerik_layout.setSpacing(max(6, int(12 * self.ui_scale)))

        self.icerik_frame.setStyleSheet(
            f"""
            QFrame#introFrame {{
                background: qlineargradient(
                    x1: 0, y1: 0, x2: 1, y2: 1,
                    stop: 0 rgba(3, 8, 10, 0.86),
                    stop: 1 rgba(7, 16, 20, 0.74)
                );
                border: 1px solid rgba(92, 255, 196, 0.18);
                border-radius: {radius}px;
            }}
            """
        )

        self.lbl_ust.setFont(spor_font(max(18, int(42 * self.ui_scale)), family="Impact", weight=QFont.Weight.Black, spacing=1.2, uppercase=True, stretch=90))
        self.lbl_alt.setFont(spor_font(max(16, int(34 * self.ui_scale)), family="Impact", weight=QFont.Weight.Black, spacing=1.0, uppercase=True, stretch=90))
        self.lbl_alt_aciklama.setFont(spor_font(max(9, int(16 * self.ui_scale)), family="Arial Black", weight=QFont.Weight.Bold, spacing=0.4, stretch=92))
        self.lbl_baslat.setFont(spor_font(max(11, int(22 * self.ui_scale)), family="Arial Black", weight=QFont.Weight.Black, spacing=1.3, uppercase=True, stretch=92))

        self.lbl_ust.setStyleSheet("color: #f4fffd; background: transparent;")
        self.lbl_alt.setStyleSheet("color: #7cffc4; background: transparent;")
        self.lbl_alt_aciklama.setStyleSheet("color: #c8d9e2; background: transparent;")
        self.lbl_baslat.setStyleSheet("color: #ffe07b; background: transparent;")

        for lbl, renk in (
            (self.lbl_ust, QColor("#7cffc4")),
            (self.lbl_alt, QColor("#38d7ff")),
            (self.lbl_baslat, QColor("#ffe07b")),
        ):
            effect = lbl.graphicsEffect()
            if lbl is self.lbl_baslat:
                effect = self.baslat_opacity
            if lbl is not self.lbl_baslat:
                if not isinstance(effect, QGraphicsDropShadowEffect):
                    effect = QGraphicsDropShadowEffect(lbl)
                    lbl.setGraphicsEffect(effect)
                effect.setColor(renk)
                effect.setBlurRadius(max(10, int(24 * self.ui_scale)))
                effect.setOffset(0, 0)

    def keyPressEvent(self, event):
        if self.ana_pencere is None:
            self.ana_pencere = AnaPencere()
        self.ana_pencere.show()
        self.close()
        event.accept()

    def resizeEvent(self, event):
        super().resizeEvent(event)
        self._olcegi_guncelle()


class AnaPencere(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Akıllı Sporcu Kart Ligi Simülasyonu")
        self._pencere_16_9_ayarla()

        self.secilen_zorluk = "Kolay"
        self.oyun = OyunYonetici(self.secilen_zorluk)
        self.ui_scale = 1.0
        self.animasyon_devam_ediyor = False
        self.oyun_sonu_gosterildi = False
        self.secilen_yuva = None
        self.secilen_kart = None
        self.hoverlanan_kart = None

        self.aktif_overlayler = []
        self.aktif_animasyonlar = []
        self.status_timer = QTimer(self)
        self.status_timer.setSingleShot(True)
        self.status_timer.timeout.connect(self._varsayilan_durum_mesaji)

        self._ui_kur()
        self.oyun.baslat()
        self._arayuz_olcegini_guncelle()
        self.ekran_guncelle()

    def _pencere_16_9_ayarla(self):
        self.setMinimumSize(760, 428)
        ekran = QApplication.primaryScreen()
        if ekran is None:
            self.resize(1600, 900)
            return

        alan = ekran.availableGeometry()
        oran = 16 / 9
        genislik = int(alan.width() * 0.9)
        yukseklik = int(genislik / oran)

        if yukseklik > int(alan.height() * 0.9):
            yukseklik = int(alan.height() * 0.9)
            genislik = int(yukseklik * oran)

        self.resize(genislik, yukseklik)
        self.move(
            alan.x() + int((alan.width() - genislik) / 2),
            alan.y() + int((alan.height() - yukseklik) / 2),
        )

    def _ui_kur(self):
        central = ArcadeArkaPlan()
        central.setObjectName("central")
        self.setCentralWidget(central)

        self.main_layout = QVBoxLayout(central)

        self.ust_satir = QHBoxLayout()
        self.ust_satir.addWidget(self._bilgi_paneli("Kullanıcı", "cyan"), 2)
        self.ust_satir.addWidget(self._tur_paneli(), 4)
        self.ust_satir.addWidget(self._bilgi_paneli("Bilgisayar", "orange"), 2)
        self.main_layout.addLayout(self.ust_satir)

        self.orta_satir = QHBoxLayout()
        self.orta_satir.addWidget(self._rakip_paneli(), 2)
        self.masa_alani = MasaAlani()
        self.orta_satir.addWidget(self.masa_alani, 7)
        self.orta_satir.addWidget(self._log_paneli(), 3)
        self.main_layout.addLayout(self.orta_satir, 1)

        self.aksiyon_paneli = QFrame()
        self.aksiyon_paneli.setObjectName("controlPanel")
        self.aksiyon_satiri = QHBoxLayout(self.aksiyon_paneli)

        self.lbl_zorluk = QLabel("Zorluk")
        self.lbl_zorluk.setObjectName("panelBaslik")
        self.cmb_zorluk = QComboBox()
        self.cmb_zorluk.addItem("Kolay", "Kolay")
        self.cmb_zorluk.addItem("Orta", "Orta")
        self.cmb_zorluk.setCurrentIndex(self.cmb_zorluk.findData(self.secilen_zorluk))
        self.cmb_zorluk.currentIndexChanged.connect(self.zorluk_degisti)

        self.sol_kontrol_grubu = QHBoxLayout()
        self.sol_kontrol_grubu.setContentsMargins(0, 0, 0, 0)
        self.sol_kontrol_grubu.addWidget(self.lbl_zorluk)
        self.sol_kontrol_grubu.addWidget(self.cmb_zorluk)

        self.btn_tur_oyna = QPushButton("Tur Oyna")
        self.btn_tur_oyna.clicked.connect(self.tur_oyna)

        self.btn_bilgisayar_goster = QPushButton("Bilgisayar Kartlarını Göster")
        self.btn_bilgisayar_goster.clicked.connect(self.bilgisayar_kartlarini_goster)

        self.btn_yeni_oyun = QPushButton("Yeni Oyun")
        self.btn_yeni_oyun.clicked.connect(self.yeni_oyun)

        self.sag_buton_grubu = QHBoxLayout()
        self.sag_buton_grubu.setContentsMargins(0, 0, 0, 0)
        self.sag_buton_grubu.addWidget(self.btn_tur_oyna)
        self.sag_buton_grubu.addWidget(self.btn_bilgisayar_goster)
        self.sag_buton_grubu.addWidget(self.btn_yeni_oyun)

        self.aksiyon_satiri.addLayout(self.sol_kontrol_grubu)
        self.aksiyon_satiri.addStretch(1)
        self.aksiyon_satiri.addLayout(self.sag_buton_grubu)
        self.main_layout.addWidget(self.aksiyon_paneli)

        self.alt_panel = QFrame()
        self.alt_panel.setObjectName("bottomPanel")
        self.alt_layout = QVBoxLayout(self.alt_panel)

        baslik_satiri = QHBoxLayout()
        baslik_satiri.setContentsMargins(0, 0, 0, 0)
        baslik_satiri.setSpacing(8)
        self.lbl_el_baslik = QLabel("Elindeki Kartlar")
        self.lbl_el_durum = QLabel("Bir kart seç ve Tur Oyna ile masaya gönder.")
        self.lbl_el_durum.setAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)
        baslik_satiri.addWidget(self.lbl_el_baslik)
        baslik_satiri.addStretch(1)
        baslik_satiri.addWidget(self.lbl_el_durum)
        self.alt_layout.addLayout(baslik_satiri)

        self.alt_icerik = QHBoxLayout()
        self.alt_icerik.setContentsMargins(0, 0, 0, 0)

        self.kullanici_eli = OyuncuElAlani(interactive=True)
        self.kullanici_eli.kart_secildi.connect(self.kart_secildi)
        self.kullanici_eli.hover_kart_degisti.connect(self.kart_hover_degisti)
        self.alt_icerik.addWidget(self.kullanici_eli, 8)

        self.kart_detay_paneli = KartDetayPaneli()
        self.alt_icerik.addWidget(self.kart_detay_paneli, 5)

        self.alt_layout.addLayout(self.alt_icerik)
        self.main_layout.addWidget(self.alt_panel)

        self.overlay = QWidget(central)
        self.overlay.setAttribute(Qt.WidgetAttribute.WA_TransparentForMouseEvents, True)
        self.overlay.setStyleSheet("background: transparent;")
        self.overlay.setGeometry(central.rect())
        self.overlay.raise_()
        self._oyun_sonu_katmani_kur()

    def _bilgi_paneli(self, baslik, ton):
        panel = QFrame()
        panel.setProperty("ton", ton)
        panel.setObjectName("infoPanel")

        layout = QVBoxLayout(panel)

        lbl_baslik = QLabel(baslik)
        lbl_baslik.setObjectName("panelBaslik")

        if baslik == "Kullanıcı":
            self.lbl_k_skor = QLabel("Skor: 0")
            self.lbl_k_moral = QLabel("Moral: 70")
            self.lbl_k_kart = QLabel("Kalan Kart: 0")
            alanlar = [self.lbl_k_skor, self.lbl_k_moral, self.lbl_k_kart]
        else:
            self.lbl_b_skor = QLabel("Bilgisayar Skor: 0")
            self.lbl_b_moral = QLabel("Bilgisayar Moral: 70")
            self.lbl_b_kart = QLabel("Kalan Kart: 0")
            alanlar = [self.lbl_b_skor, self.lbl_b_moral, self.lbl_b_kart]

        for alan in alanlar:
            alan.setObjectName("panelMetin")
            layout.addWidget(alan)

        layout.insertWidget(0, lbl_baslik)
        layout.addStretch(1)
        return panel

    def _tur_paneli(self):
        panel = QFrame()
        panel.setObjectName("turnPanel")
        self.turn_layout = QVBoxLayout(panel)

        self.lbl_tur = QLabel("Tur 1 / 30")
        self.lbl_tur.setAlignment(Qt.AlignmentFlag.AlignCenter)

        self.lbl_brans = QLabel("Sıradaki branş: Futbol")
        self.lbl_brans.setAlignment(Qt.AlignmentFlag.AlignCenter)

        self.lbl_durum = QLabel("Kart seçimi bekleniyor.")
        self.lbl_durum.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.lbl_durum.setWordWrap(True)

        self.turn_layout.addWidget(self.lbl_tur)
        self.turn_layout.addWidget(self.lbl_brans)
        self.turn_layout.addWidget(self.lbl_durum)
        return panel

    def _rakip_paneli(self):
        panel = QFrame()
        panel.setObjectName("opponentPanel")
        layout = QVBoxLayout(panel)

        lbl = QLabel("Rakibin Eli")
        lbl.setObjectName("panelBaslik")
        layout.addWidget(lbl)

        self.rakip_eli = OyuncuElAlani(interactive=False)
        layout.addWidget(self.rakip_eli)
        layout.addStretch(1)
        return panel

    def _log_paneli(self):
        panel = QFrame()
        panel.setObjectName("logPanel")
        layout = QVBoxLayout(panel)

        lbl = QLabel("Tur Logu")
        lbl.setObjectName("panelBaslik")
        self.log_area = QTextEdit()
        self.log_area.setReadOnly(True)

        layout.addWidget(lbl)
        layout.addWidget(self.log_area, 1)
        return panel

    def _oyun_sonu_katmani_kur(self):
        self.oyun_sonu_paneli = QFrame(self.overlay)
        self.oyun_sonu_paneli.hide()

        layout = QVBoxLayout(self.oyun_sonu_paneli)
        layout.setContentsMargins(24, 20, 24, 20)
        layout.setSpacing(8)

        self.lbl_oyun_sonu = QLabel("OYUN BİTTİ")
        self.lbl_oyun_sonu.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.lbl_oyun_sonu_alt = QLabel("Yeni Oyun ile tekrar başlayabilirsin.")
        self.lbl_oyun_sonu_alt.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.lbl_oyun_sonu_alt.setWordWrap(True)

        layout.addWidget(self.lbl_oyun_sonu)
        layout.addWidget(self.lbl_oyun_sonu_alt)

        self.oyun_sonu_opacity = QGraphicsOpacityEffect(self.oyun_sonu_paneli)
        self.oyun_sonu_paneli.setGraphicsEffect(self.oyun_sonu_opacity)
        self.oyun_sonu_opacity.setOpacity(0.0)

        self.oyun_sonu_tema = {
            "ana": "#ffd54a",
            "kenar": "#f0b400",
            "arka": "rgba(20, 14, 3, 0.96)",
        }

    def _oyun_sonu_panelini_stille(self):
        if not hasattr(self, "oyun_sonu_paneli"):
            return

        tema = self.oyun_sonu_tema
        radius = max(14, int(28 * self.ui_scale))
        self.oyun_sonu_paneli.layout().setContentsMargins(
            max(18, int(26 * self.ui_scale)),
            max(16, int(22 * self.ui_scale)),
            max(18, int(26 * self.ui_scale)),
            max(16, int(22 * self.ui_scale)),
        )
        self.oyun_sonu_paneli.layout().setSpacing(max(6, int(10 * self.ui_scale)))
        self.oyun_sonu_paneli.setStyleSheet(
            f"""
            QFrame {{
                background: {tema['arka']};
                border: 2px solid {tema['kenar']};
                border-radius: {radius}px;
            }}
            """
        )
        self.lbl_oyun_sonu.setFont(spor_font(max(24, int(42 * self.ui_scale)), family="Impact", weight=QFont.Weight.Black, spacing=1.3, uppercase=True, stretch=88))
        self.lbl_oyun_sonu.setStyleSheet(f"color: {tema['ana']}; background: transparent;")
        self.lbl_oyun_sonu_alt.setFont(spor_font(max(10, int(16 * self.ui_scale)), family="Arial Black", weight=QFont.Weight.Bold, spacing=0.5, stretch=92))
        self.lbl_oyun_sonu_alt.setStyleSheet("color: #f4feff; background: transparent;")

    def _oyun_sonu_panelini_yerlestir(self):
        if not hasattr(self, "oyun_sonu_paneli"):
            return
        genislik = max(320, int(540 * self.ui_scale))
        yukseklik = max(140, int(210 * self.ui_scale))
        x = int((self.overlay.width() - genislik) / 2)
        y = max(24, int(self.overlay.height() * 0.16))
        self.oyun_sonu_paneli.setGeometry(x, y, genislik, yukseklik)

    def _oyun_sonu_animasyonunu_goster(self, baslik, alt_metin, tema):
        self.oyun_sonu_tema = tema
        self.lbl_oyun_sonu.setText(baslik)
        self.lbl_oyun_sonu_alt.setText(alt_metin)
        self._oyun_sonu_panelini_stille()
        self._oyun_sonu_panelini_yerlestir()
        self.oyun_sonu_paneli.show()
        self.oyun_sonu_paneli.raise_()
        self.overlay.raise_()

        self.oyun_sonu_opacity.setOpacity(0.0)
        baslangic = self.oyun_sonu_paneli.geometry()
        yukari = max(12, int(26 * self.ui_scale))
        self.oyun_sonu_paneli.move(baslangic.x(), baslangic.y() + yukari)

        self.oyun_sonu_geometri_anim = QPropertyAnimation(self.oyun_sonu_paneli, b"geometry", self)
        self.oyun_sonu_geometri_anim.setDuration(420)
        self.oyun_sonu_geometri_anim.setEasingCurve(QEasingCurve.Type.OutCubic)
        self.oyun_sonu_geometri_anim.setStartValue(QRect(baslangic.x(), baslangic.y() + yukari, baslangic.width(), baslangic.height()))
        self.oyun_sonu_geometri_anim.setEndValue(baslangic)

        self.oyun_sonu_opaklik_anim = QPropertyAnimation(self.oyun_sonu_opacity, b"opacity", self)
        self.oyun_sonu_opaklik_anim.setDuration(420)
        self.oyun_sonu_opaklik_anim.setEasingCurve(QEasingCurve.Type.OutCubic)
        self.oyun_sonu_opaklik_anim.setStartValue(0.0)
        self.oyun_sonu_opaklik_anim.setEndValue(1.0)

        self.oyun_sonu_geometri_anim.start()
        self.oyun_sonu_opaklik_anim.start()

    def _olcek_hesapla(self):
        if self.centralWidget() is None:
            return 1.0

        referans_genislik = 1920
        referans_yukseklik = 1080
        genislik = max(1, self.centralWidget().width())
        yukseklik = max(1, self.centralWidget().height())

        scale = min(genislik / referans_genislik, yukseklik / referans_yukseklik)
        return max(0.42, min(1.05, scale))

    def _panel_tonu(self, ton):
        if ton == "cyan":
            return "#39d0ff"
        if ton == "orange":
            return "#ff9a3d"
        return "#7dffa8"

    def _buton_stili(self, renk):
        return (
            f"""
            QPushButton {{
                background: qlineargradient(
                    x1: 0, y1: 0, x2: 1, y2: 1,
                    stop: 0 {renk},
                    stop: 1 #f4fbff
                );
                color: #031012;
                border: 2px solid rgba(255, 255, 255, 0.18);
                border-radius: {max(8, int(14 * self.ui_scale))}px;
                padding: {max(6, int(11 * self.ui_scale))}px {max(10, int(22 * self.ui_scale))}px;
            }}
            QPushButton:hover {{
                background: qlineargradient(
                    x1: 0, y1: 0, x2: 1, y2: 1,
                    stop: 0 #ffffff,
                    stop: 1 {renk}
                );
                border: 2px solid rgba(255, 255, 255, 0.42);
            }}
            QPushButton:pressed {{
                padding-top: {max(7, int(12 * self.ui_scale))}px;
                padding-bottom: {max(5, int(10 * self.ui_scale))}px;
            }}
            QPushButton:disabled {{
                background: #243640;
                color: #8ea5b3;
                border: 2px solid rgba(255, 255, 255, 0.08);
            }}
            """
        )

    def _arayuz_olcegini_guncelle(self):
        self.ui_scale = self._olcek_hesapla()

        margin_x = max(6, int(22 * self.ui_scale))
        margin_y = max(6, int(18 * self.ui_scale))
        spacing = max(4, int(14 * self.ui_scale))
        panel_margin = max(5, int(16 * self.ui_scale))
        panel_spacing = max(3, int(8 * self.ui_scale))
        radius = max(10, int(24 * self.ui_scale))

        self.centralWidget().setStyleSheet("QWidget#central { background: transparent; }")

        self.main_layout.setContentsMargins(margin_x, margin_y, margin_x, margin_y)
        self.main_layout.setSpacing(spacing)
        self.ust_satir.setSpacing(spacing)
        self.orta_satir.setSpacing(spacing)
        self.aksiyon_satiri.setContentsMargins(panel_margin, max(2, int(4 * self.ui_scale)), panel_margin, max(2, int(4 * self.ui_scale)))
        self.aksiyon_satiri.setSpacing(max(8, int(14 * self.ui_scale)))
        self.sol_kontrol_grubu.setSpacing(max(6, int(12 * self.ui_scale)))
        self.sag_buton_grubu.setSpacing(max(6, int(10 * self.ui_scale)))
        self.alt_layout.setContentsMargins(panel_margin, panel_margin, panel_margin, panel_margin)
        self.alt_layout.setSpacing(max(4, int(10 * self.ui_scale)))
        self.alt_icerik.setSpacing(max(8, int(16 * self.ui_scale)))

        for panel in self.findChildren(QFrame, "infoPanel"):
            ton = self._panel_tonu(panel.property("ton"))
            panel.layout().setContentsMargins(panel_margin, panel_margin, panel_margin, panel_margin)
            panel.layout().setSpacing(panel_spacing)
            panel.setStyleSheet(
                f"""
                QFrame#infoPanel {{
                    background: qlineargradient(
                        x1: 0, y1: 0, x2: 1, y2: 1,
                        stop: 0 rgba(5, 10, 13, 0.96),
                        stop: 1 rgba(12, 18, 23, 0.92)
                    );
                    border: 1px solid rgba(255, 255, 255, 0.06);
                    border-left: 4px solid {ton};
                    border-radius: {radius}px;
                }}
                QLabel#panelBaslik {{
                    color: {ton};
                    font-size: {max(10, int(17 * self.ui_scale))}px;
                    font-weight: 900;
                }}
                QLabel#panelMetin {{
                    color: #dfefff;
                    font-size: {max(8, int(13 * self.ui_scale))}px;
                }}
                """
            )

        for panel_name in ("opponentPanel", "logPanel", "bottomPanel", "controlPanel"):
            panel = self.findChild(QFrame, panel_name)
            if panel is None:
                continue
            panel.layout().setContentsMargins(panel_margin, panel_margin, panel_margin, panel_margin)
            panel.layout().setSpacing(panel_spacing)
            panel.setStyleSheet(
                f"""
                QFrame#{panel_name} {{
                    background: qlineargradient(
                        x1: 0, y1: 0, x2: 1, y2: 1,
                        stop: 0 rgba(5, 10, 12, 0.96),
                        stop: 1 rgba(9, 18, 20, 0.92)
                    );
                    border: 1px solid rgba(67, 255, 165, 0.16);
                    border-radius: {radius}px;
                }}
                QLabel#panelBaslik {{
                    color: #b6ffe3;
                    font-size: {max(10, int(16 * self.ui_scale))}px;
                    font-weight: 900;
                }}
                """
            )

        self.findChild(QFrame, "turnPanel").setStyleSheet(
            f"""
            QFrame#turnPanel {{
                background: qlineargradient(
                    x1: 0, y1: 0, x2: 1, y2: 1,
                    stop: 0 rgba(5, 16, 15, 0.96),
                    stop: 1 rgba(8, 18, 24, 0.94)
                );
                border: 1px solid rgba(126, 255, 200, 0.28);
                border-radius: {radius}px;
            }}
            """
        )
        self.turn_layout.setContentsMargins(panel_margin, panel_margin, panel_margin, panel_margin)
        self.turn_layout.setSpacing(panel_spacing)
        self.lbl_tur.setFont(spor_font(max(15, int(28 * self.ui_scale)), family="Impact", weight=QFont.Weight.Black, spacing=1.2, uppercase=True, stretch=88))
        self.lbl_tur.setStyleSheet("color: #f4feff;")
        self.lbl_brans.setFont(spor_font(max(9, int(14 * self.ui_scale)), family="Arial Black", weight=QFont.Weight.Bold, spacing=0.8, uppercase=True, stretch=90))
        self.lbl_brans.setStyleSheet("color: #84ffd3;")
        self.lbl_durum.setFont(spor_font(max(8, int(12 * self.ui_scale)), family="Helvetica", weight=QFont.Weight.Bold, spacing=0.3, stretch=95))
        self.lbl_durum.setStyleSheet("color: #d8ecf4;")

        self.lbl_el_baslik.setFont(spor_font(max(11, int(16 * self.ui_scale)), family="Impact", weight=QFont.Weight.Black, spacing=1.0, uppercase=True, stretch=90))
        self.lbl_el_baslik.setStyleSheet("color: #f3fffc;")
        self.lbl_el_durum.setFont(spor_font(max(8, int(12 * self.ui_scale)), family="Helvetica", weight=QFont.Weight.Bold, spacing=0.2, stretch=96))
        self.lbl_el_durum.setStyleSheet("color: #8fdfff;")
        self.log_area.setStyleSheet(
            f"""
            QTextEdit {{
                background: rgba(1, 7, 5, 0.94);
                color: #80ffb3;
                border: 1px solid rgba(57, 255, 156, 0.2);
                border-radius: {max(8, int(16 * self.ui_scale))}px;
                padding: {max(4, int(8 * self.ui_scale))}px;
                font-size: {max(8, int(12 * self.ui_scale))}px;
            }}
            """
        )
        self.log_area.setFont(spor_font(max(8, int(12 * self.ui_scale)), family="Helvetica", weight=QFont.Weight.Bold, spacing=0.2, stretch=96))

        self.btn_tur_oyna.setStyleSheet(self._buton_stili("#7fffc0"))
        self.btn_bilgisayar_goster.setStyleSheet(self._buton_stili("#4cd6ff"))
        self.btn_yeni_oyun.setStyleSheet(self._buton_stili("#ff9a3d"))
        self.cmb_zorluk.setStyleSheet(
            f"""
            QComboBox {{
                background: rgba(5, 14, 18, 0.96);
                color: #f4feff;
                border: 1px solid rgba(126, 255, 200, 0.28);
                border-radius: {max(8, int(14 * self.ui_scale))}px;
                padding: {max(5, int(8 * self.ui_scale))}px {max(12, int(18 * self.ui_scale))}px;
                min-width: {max(84, int(132 * self.ui_scale))}px;
            }}
            QComboBox::drop-down {{
                border: none;
                width: {max(18, int(28 * self.ui_scale))}px;
            }}
            QComboBox QAbstractItemView {{
                background: #091319;
                color: #f4feff;
                border: 1px solid rgba(126, 255, 200, 0.22);
                selection-background-color: rgba(56, 255, 156, 0.22);
            }}
            """
        )
        buton_yukseklik = max(24, int(42 * self.ui_scale))
        self.btn_tur_oyna.setMinimumHeight(buton_yukseklik)
        self.btn_bilgisayar_goster.setMinimumHeight(buton_yukseklik)
        self.btn_yeni_oyun.setMinimumHeight(buton_yukseklik)
        self.cmb_zorluk.setMinimumHeight(buton_yukseklik)
        buton_font = spor_font(max(10, int(14 * self.ui_scale)), family="Arial Black", weight=QFont.Weight.Black, spacing=1.1, uppercase=True, stretch=92)
        self.btn_tur_oyna.setFont(buton_font)
        self.btn_bilgisayar_goster.setFont(buton_font)
        self.btn_yeni_oyun.setFont(buton_font)
        self.cmb_zorluk.setFont(spor_font(max(10, int(14 * self.ui_scale)), family="Arial Black", weight=QFont.Weight.Black, spacing=0.8, stretch=92))
        self.lbl_zorluk.setFont(spor_font(max(10, int(15 * self.ui_scale)), family="Impact", weight=QFont.Weight.Black, spacing=0.9, uppercase=True, stretch=90))
        self.lbl_zorluk.setStyleSheet("color: #b6ffe3;")

        for lbl in self.findChildren(QLabel, "panelBaslik"):
            lbl.setFont(spor_font(max(10, int(16 * self.ui_scale)), family="Impact", weight=QFont.Weight.Black, spacing=0.9, uppercase=True, stretch=90))

        score_font = spor_font(max(13, int(22 * self.ui_scale)), family="Impact", weight=QFont.Weight.Black, spacing=1.0, uppercase=True, stretch=88)
        metric_font = spor_font(max(9, int(14 * self.ui_scale)), family="Arial Black", weight=QFont.Weight.Bold, spacing=0.6, stretch=92)
        small_metric_font = spor_font(max(8, int(12 * self.ui_scale)), family="Helvetica", weight=QFont.Weight.Bold, spacing=0.3, stretch=96)

        self.lbl_k_skor.setFont(score_font)
        self.lbl_k_skor.setStyleSheet("color: #72ff9b;")
        self.lbl_k_moral.setFont(metric_font)
        self.lbl_k_moral.setStyleSheet("color: #a7ffe3;")
        self.lbl_k_kart.setFont(small_metric_font)
        self.lbl_k_kart.setStyleSheet("color: #d7f3ff;")

        self.lbl_b_skor.setFont(score_font)
        self.lbl_b_skor.setStyleSheet("color: #ff8f5c;")
        self.lbl_b_moral.setFont(metric_font)
        self.lbl_b_moral.setStyleSheet("color: #ffb274;")
        self.lbl_b_kart.setFont(small_metric_font)
        self.lbl_b_kart.setStyleSheet("color: #d7f3ff;")

        for lbl, renk in (
            (self.lbl_k_skor, QColor("#38ff9c")),
            (self.lbl_k_moral, QColor("#38ff9c")),
            (self.lbl_b_skor, QColor("#ff8f5c")),
            (self.lbl_b_moral, QColor("#ff8f5c")),
            (self.lbl_tur, QColor("#38ff9c")),
            (self.lbl_brans, QColor("#38ff9c")),
            (self.lbl_el_baslik, QColor("#38ff9c")),
        ):
            effect = lbl.graphicsEffect()
            if not isinstance(effect, QGraphicsDropShadowEffect):
                effect = QGraphicsDropShadowEffect(lbl)
                lbl.setGraphicsEffect(effect)
            effect.setColor(renk)
            effect.setBlurRadius(max(10, int(18 * self.ui_scale)))
            effect.setOffset(0, 0)

        self.kullanici_eli.olcek_uygula(self.ui_scale)
        self.rakip_eli.olcek_uygula(self.ui_scale * 0.9)
        self.masa_alani.olcek_uygula(self.ui_scale)
        self.kart_detay_paneli.olcek_uygula(self.ui_scale)
        self._oyun_sonu_panelini_stille()
        self._oyun_sonu_panelini_yerlestir()

    def _aktif_kartlar(self, oyuncu):
        return [kart for kart in oyuncu.kart_listesi if kart.enerji > 0]

    def ekran_guncelle(self):
        kullanici_kartlar = self._aktif_kartlar(self.oyun.kullanici)
        rakip_kartlar = self._aktif_kartlar(self.oyun.bilgisayar)

        self.lbl_k_skor.setText(f"Skor: {self.oyun.kullanici.skor}")
        self.lbl_k_moral.setText(f"Moral: {self.oyun.kullanici.moral}")
        self.lbl_k_kart.setText(f"Kalan Kart: {len(kullanici_kartlar)}")

        self.lbl_b_skor.setText(f"Bilgisayar Skor: {self.oyun.bilgisayar.skor}")
        self.lbl_b_moral.setText(f"Bilgisayar Moral: {self.oyun.bilgisayar.moral}")
        self.lbl_b_kart.setText(f"Kalan Kart: {len(rakip_kartlar)}")

        self.kullanici_eli.kartlari_ayarla(kullanici_kartlar, self.ui_scale, self.secilen_kart)
        self.rakip_eli.kartlari_ayarla(rakip_kartlar, self.ui_scale * 0.9)
        if self.hoverlanan_kart not in kullanici_kartlar:
            self.hoverlanan_kart = None
        if self.secilen_kart not in kullanici_kartlar:
            self.secilen_kart = None
            self.secilen_yuva = None
        self._kart_detay_panelini_guncelle()
        self._varsayilan_durum_mesaji()
        self._oyun_bitisini_kontrol_et()

    def _kart_detay_panelini_guncelle(self):
        self.kart_detay_paneli.karti_goster(self.hoverlanan_kart or self.secilen_kart)

    def _varsayilan_durum_mesaji(self):
        brans = self.oyun.sonraki_brans()
        toplam_tur = len(self.oyun.tur_sirasi)

        if brans is None:
            self.lbl_tur.setText("Oyun Tamamlandı")
            bitis_nedeni = self.oyun.oyun_bitis_nedeni()
            sonuc_ozeti = self.oyun.oyun_sonu_ozeti() or {}
            if bitis_nedeni == "eslesme_yok":
                self.lbl_brans.setText("Eşleşen spor kartı kalmadı")
            elif bitis_nedeni == "kullanici_karti_bitti":
                self.lbl_brans.setText("Kullanıcı kartları tükendi")
            elif bitis_nedeni == "bilgisayar_karti_bitti":
                self.lbl_brans.setText("Bilgisayar kartları tükendi")
            else:
                self.lbl_brans.setText("Tüm turlar oynandı")

            if sonuc_ozeti.get("kazanan") == "kullanici":
                mesaj = f"Maç bitti. Kullanıcı {sonuc_ozeti.get('kriter_etiketi', 'toplam puan').lower()} ile kazandı."
            elif sonuc_ozeti.get("kazanan") == "bilgisayar":
                mesaj = f"Maç bitti. Bilgisayar {sonuc_ozeti.get('kriter_etiketi', 'toplam puan').lower()} ile kazandı."
            else:
                mesaj = "Maç tüm eşitlik kriterlerinden sonra beraberlikle tamamlandı."

            self.lbl_durum.setText(mesaj)
            self.lbl_el_durum.setText("Yeni Oyun ile yeniden başlatabilirsin.")
            return

        uygun = sum(1 for kart in self._aktif_kartlar(self.oyun.kullanici) if type(kart).__name__ == brans + "cu")
        self.lbl_tur.setText(f"Tur {self.oyun.mevcut_tur + 1} / {toplam_tur}")
        self.lbl_brans.setText(f"Sıradaki branş: {brans}")
        self.lbl_durum.setText("Bir kart seç, sonra Tur Oyna düğmesine bas.")
        self.lbl_el_durum.setText(f"Açık kart sayısı: {len(self._aktif_kartlar(self.oyun.kullanici))} | Bu tur uygun kart: {uygun}")

    def durum_mesaji(self, mesaj, renk="#d8ecf4", gecici=False):
        self.lbl_durum.setStyleSheet(
            f"font-size: {max(7, int(12 * self.ui_scale))}px; color: {renk};"
        )
        self.lbl_durum.setText(mesaj)

        if gecici:
            self.status_timer.start(2400)
        else:
            self.status_timer.stop()

    def kart_secildi(self, yuva):
        if self.oyun_sonu_gosterildi:
            return
        if yuva is None:
            self.secilen_yuva = None
            self.secilen_kart = None
            self._kart_detay_panelini_guncelle()
            self.durum_mesaji("Kart seçimi kaldırıldı.", renk="#8fdfff", gecici=True)
            return

        self.secilen_yuva = yuva
        self.secilen_kart = yuva.kart
        self._kart_detay_panelini_guncelle()
        self.durum_mesaji(f"Seçilen kart: {yuva.kart.sporcu_adi}", renk="#8dffd6", gecici=True)

    def kart_hover_degisti(self, kart):
        self.hoverlanan_kart = kart
        self._kart_detay_panelini_guncelle()

    def zorluk_degisti(self, _index=None):
        self.secilen_zorluk = self.cmb_zorluk.currentData() or self.cmb_zorluk.currentText()
        self.oyun.zorluk_ayarla(self.secilen_zorluk)
        self.durum_mesaji(f"Bilgisayar zorluğu: {self.secilen_zorluk}", renk="#8fdfff", gecici=True)

    def tur_oyna(self):
        if self.animasyon_devam_ediyor or self.oyun_sonu_gosterildi:
            return

        if self.secilen_kart is None:
            self.durum_mesaji("Önce elinden bir kart seçmelisin.", renk="#ffb38a", gecici=True)
            return

        sonuc = self.oyun.tur_baslat(self.secilen_kart)
        detay = self.oyun.son_tur_detayi or {}

        if not detay.get("gecerli"):
            self.durum_mesaji(sonuc, renk="#ff9fa4", gecici=True)
            return

        self.log_area.append(sonuc)

        if detay.get("kartlar_masada"):
            self._masa_animasyonunu_baslat(detay)
        else:
            self.hoverlanan_kart = None
            self.secilen_yuva = None
            self.secilen_kart = None
            self.kullanici_eli.secimi_temizle()
            self.ekran_guncelle()
            self._oyun_bitisini_kontrol_et()

    def _masa_animasyonunu_baslat(self, detay):
        if self.secilen_yuva is None:
            return

        # Old table cards are cleared right before the new turn animation starts.
        self.animasyon_devam_ediyor = True
        self.btn_tur_oyna.setEnabled(False)
        self.status_timer.stop()
        self.durum_mesaji("Kartlar masaya geliyor...", renk="#8dffd6", gecici=False)

        self._overlayleri_temizle()
        self.masa_alani.kartlari_temizle()
        self.overlay.raise_()

        kullanici_kart = detay.get("kullanici_kart")
        bilgisayar_kart = detay.get("bilgisayar_kart")
        if kullanici_kart is None or bilgisayar_kart is None:
            self.animasyon_devam_ediyor = False
            self.btn_tur_oyna.setEnabled(True)
            return

        kullanici_baslangic = self._widget_rect_to_overlay(self.secilen_yuva.gorunum)
        kullanici_hedef = self._masa_rect_to_overlay(self.masa_alani.kullanici_hedef_rect())

        kullanici_klon = KartGorunumu(kullanici_kart, mode="table", parent=self.overlay)
        kullanici_klon.olcek_uygula(self.ui_scale * 1.02)
        kullanici_klon.setGeometry(kullanici_baslangic)
        kullanici_klon.show()

        self.aktif_overlayler.append(kullanici_klon)
        self.secilen_yuva.hide()

        kullanici_anim = QPropertyAnimation(kullanici_klon, b"geometry", self)
        kullanici_anim.setDuration(540)
        kullanici_anim.setEasingCurve(QEasingCurve.Type.OutCubic)
        kullanici_anim.setStartValue(kullanici_baslangic)
        kullanici_anim.setKeyValueAt(
            0.58,
            QRect(
                int((kullanici_baslangic.x() + kullanici_hedef.x()) / 2),
                max(8, kullanici_baslangic.y() - max(36, int(86 * self.ui_scale))),
                int((kullanici_baslangic.width() + kullanici_hedef.width()) / 2),
                int((kullanici_baslangic.height() + kullanici_hedef.height()) / 2),
            ),
        )
        kullanici_anim.setEndValue(kullanici_hedef)
        self.aktif_animasyonlar.append(kullanici_anim)
        kullanici_anim.finished.connect(lambda: self._rakip_kart_animasyonunu_baslat(detay, kullanici_klon))
        kullanici_anim.start()

    def _rakip_kart_animasyonunu_baslat(self, detay, kullanici_klon):
        rakip_baslangic = self.rakip_eli.ilk_kart_rect()
        if rakip_baslangic is None:
            rakip_baslangic = QRect(self.mapToGlobal(QPoint(self.width() - 120, 120)), self.masa_alani.bilgisayar_hedef_rect().size())

        rakip_baslangic = self.overlay.mapFromGlobal(rakip_baslangic.topLeft()).x(), self.overlay.mapFromGlobal(rakip_baslangic.topLeft()).y(), rakip_baslangic.width(), rakip_baslangic.height()
        rakip_baslangic_rect = QRect(*rakip_baslangic)
        rakip_hedef = self._masa_rect_to_overlay(self.masa_alani.bilgisayar_hedef_rect())

        arka_klon = KartArkaGorunumu(self.overlay)
        arka_klon.olcek_uygula(self.ui_scale * 0.96)
        arka_klon.setGeometry(rakip_baslangic_rect)
        arka_klon.show()
        self.aktif_overlayler.append(arka_klon)

        tasima = QPropertyAnimation(arka_klon, b"geometry", self)
        tasima.setDuration(460)
        tasima.setEasingCurve(QEasingCurve.Type.OutCubic)
        tasima.setStartValue(rakip_baslangic_rect)
        tasima.setKeyValueAt(
            0.6,
            QRect(
                int((rakip_baslangic_rect.x() + rakip_hedef.x()) / 2),
                max(8, rakip_baslangic_rect.y() - max(16, int(36 * self.ui_scale))),
                int((rakip_baslangic_rect.width() + rakip_hedef.width()) / 2),
                int((rakip_baslangic_rect.height() + rakip_hedef.height()) / 2),
            ),
        )
        tasima.setEndValue(rakip_hedef)
        self.aktif_animasyonlar.append(tasima)
        tasima.finished.connect(lambda: self._rakip_flip_animasyonu(detay, arka_klon, rakip_hedef, kullanici_klon))
        tasima.start()

    def _rakip_flip_animasyonu(self, detay, arka_klon, rakip_hedef, kullanici_klon):
        # The opponent reveal is a simple flip illusion: back shrinks to a line, face expands out.
        orta_rect = QRect(
            rakip_hedef.center().x(),
            rakip_hedef.y(),
            2,
            rakip_hedef.height(),
        )

        daralt = QPropertyAnimation(arka_klon, b"geometry", self)
        daralt.setDuration(180)
        daralt.setEasingCurve(QEasingCurve.Type.OutCubic)
        daralt.setStartValue(rakip_hedef)
        daralt.setEndValue(orta_rect)
        self.aktif_animasyonlar.append(daralt)

        def yuzu_goster():
            arka_klon.hide()

            yuz_klon = KartGorunumu(detay.get("bilgisayar_kart"), mode="table", parent=self.overlay)
            yuz_klon.olcek_uygula(self.ui_scale * 1.02)
            yuz_klon.setGeometry(orta_rect)
            yuz_klon.show()
            self.aktif_overlayler.append(yuz_klon)

            genislet = QPropertyAnimation(yuz_klon, b"geometry", self)
            genislet.setDuration(220)
            genislet.setEasingCurve(QEasingCurve.Type.OutCubic)
            genislet.setStartValue(orta_rect)
            genislet.setEndValue(rakip_hedef)
            self.aktif_animasyonlar.append(genislet)
            genislet.finished.connect(lambda: self._animasyon_tamamlandi(detay, kullanici_klon, yuz_klon))
            genislet.start()

        daralt.finished.connect(yuzu_goster)
        daralt.start()

    def _animasyon_tamamlandi(self, detay, kullanici_klon, bilgisayar_klon):
        self.masa_alani.kartlari_goster(detay.get("kullanici_kart"), detay.get("bilgisayar_kart"))
        self._overlayleri_temizle()

        self.animasyon_devam_ediyor = False
        self.btn_tur_oyna.setEnabled(True)
        self.hoverlanan_kart = None
        self.secilen_yuva = None
        self.secilen_kart = None
        self.kullanici_eli.secimi_temizle()
        self.ekran_guncelle()
        self._oyun_bitisini_kontrol_et()

    def _overlayleri_temizle(self):
        for anim in self.aktif_animasyonlar:
            anim.stop()
            anim.deleteLater()
        self.aktif_animasyonlar = []

        for widget in self.aktif_overlayler:
            widget.deleteLater()
        self.aktif_overlayler = []

    def _widget_rect_to_overlay(self, widget):
        global_pos = widget.mapToGlobal(QPoint(0, 0))
        local_pos = self.overlay.mapFromGlobal(global_pos)
        return QRect(local_pos, widget.size())

    def _masa_rect_to_overlay(self, rect):
        global_pos = self.masa_alani.mapToGlobal(rect.topLeft())
        local_pos = self.overlay.mapFromGlobal(global_pos)
        return QRect(local_pos, rect.size())

    def bilgisayar_kartlarini_goster(self):
        kartlar = self._aktif_kartlar(self.oyun.bilgisayar)
        if not kartlar:
            QMessageBox.information(self, "Bilgisayar Kartlarını Göster", "Bilgisayarın oynanabilir kartı kalmadı.")
            return

        metin = "Bilgisayar Kartları:\n\n"
        for kart in kartlar:
            metin += f"• {kart.sporcu_adi} ({type(kart).__name__}) - Enerji: {kart.enerji}\n"

        QMessageBox.information(self, "Bilgisayar Kartlarını Göster", metin)

    def yeni_oyun(self):
        self._overlayleri_temizle()
        self.animasyon_devam_ediyor = False
        self.oyun_sonu_gosterildi = False
        self.btn_tur_oyna.setEnabled(True)
        self.btn_bilgisayar_goster.setEnabled(True)
        self.kullanici_eli.setEnabled(True)
        self.oyun_sonu_paneli.hide()
        self.oyun_sonu_opacity.setOpacity(0.0)

        self.oyun = OyunYonetici(self.secilen_zorluk)
        self.oyun.baslat()
        self.hoverlanan_kart = None
        self.secilen_yuva = None
        self.secilen_kart = None
        self.log_area.clear()
        self.masa_alani.kartlari_temizle()
        self.kart_detay_paneli.karti_goster(None)
        self.ekran_guncelle()
        self.durum_mesaji("Yeni oyun başladı. Bir kart seç ve Tur Oyna ile başla.", renk="#8dffd6", gecici=True)

    def _oyun_bitisini_kontrol_et(self):
        if self.oyun_sonu_gosterildi or not self.oyun.oyun_bitti_mi():
            return

        self.oyun_sonu_gosterildi = True
        self.btn_tur_oyna.setEnabled(False)
        self.btn_bilgisayar_goster.setEnabled(False)
        self.kullanici_eli.setEnabled(False)

        kullanici_skor = self.oyun.kullanici.skor
        bilgisayar_skor = self.oyun.bilgisayar.skor
        bitis_nedeni = self.oyun.oyun_bitis_nedeni()
        sonuc_ozeti = self.oyun.oyun_sonu_ozeti() or {}
        kazanan = sonuc_ozeti.get("kazanan")

        if kazanan == "kullanici":
            baslik = "KAZANDIN"
            tema = {
                "ana": "#ffe27a",
                "kenar": "#5cffb6",
                "arka": "rgba(7, 18, 12, 0.96)",
            }
        elif kazanan == "bilgisayar":
            baslik = "KAYBETTİN"
            tema = {
                "ana": "#ff8a8a",
                "kenar": "#ff4d4d",
                "arka": "rgba(24, 7, 8, 0.96)",
            }
        else:
            baslik = "BERABERE"
            tema = {
                "ana": "#d8ecf4",
                "kenar": "#7ecbff",
                "arka": "rgba(10, 14, 20, 0.96)",
            }

        if bitis_nedeni == "eslesme_yok":
            neden_metin = "Eşleşen spor kartı kalmadı."
        elif bitis_nedeni == "kullanici_karti_bitti":
            neden_metin = "Kullanıcının oynanabilir kartı kalmadı."
        elif bitis_nedeni == "bilgisayar_karti_bitti":
            neden_metin = "Bilgisayarın oynanabilir kartı kalmadı."
        else:
            neden_metin = "Maç tamamlandı."

        karar_metin = "Tüm eşitlik kriterleri eşit kaldı."
        if kazanan in {"kullanici", "bilgisayar"}:
            karar_metin = (
                f"Karar ölçütü: {sonuc_ozeti.get('kriter_etiketi', 'Toplam puan')} "
                f"({sonuc_ozeti.get('kullanici_deger')} - {sonuc_ozeti.get('bilgisayar_deger')})."
            )
        alt_metin = (
            f"{neden_metin} Skor {kullanici_skor} - {bilgisayar_skor}. "
            f"{karar_metin} Yeniden başlamak için Yeni Oyun'u seç."
        )
        self.durum_mesaji(alt_metin, renk=tema["ana"], gecici=False)
        self.lbl_el_durum.setText("Oyun sona erdi. Devam etmek için Yeni Oyun'u seç.")
        self._oyun_sonu_animasyonunu_goster(baslik, alt_metin, tema)

    def resizeEvent(self, event):
        super().resizeEvent(event)
        self._arayuz_olcegini_guncelle()
        self.kullanici_eli.kartlari_ayarla(self._aktif_kartlar(self.oyun.kullanici), self.ui_scale, self.secilen_kart)
        self.rakip_eli.kartlari_ayarla(self._aktif_kartlar(self.oyun.bilgisayar), self.ui_scale * 0.9)
        self.masa_alani.kartlari_goster(
            self.masa_alani.kullanici_kart_widget.kart if self.masa_alani.kullanici_kart_widget else None,
            self.masa_alani.bilgisayar_kart_widget.kart if self.masa_alani.bilgisayar_kart_widget else None,
        )

        if hasattr(self, "overlay") and self.centralWidget() is not None:
            self.overlay.setGeometry(self.centralWidget().rect())
            self.overlay.raise_()


if __name__ == "__main__":
    app = QApplication(sys.argv)
    pencere = BaslangicPenceresi()
    pencere.show()
    sys.exit(app.exec())
