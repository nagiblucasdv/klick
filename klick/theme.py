"""Identidade Câmara escura: cores, fontes, formas e folhas de estilo do Klick.

O Klick funciona como o quarto escuro de revelação. A moldura (barras laterais, painéis sobre a tela, avisos,
menus) é tinta quente, quase preta; o conteúdo é papel, para ler bem. Uma luz só, a "luz de segurança" laranja,
marca o que importa agora: a seleção, o foco, a ação principal. Nada de degradê nem vidro: cor chapada.

A assinatura são os cantos de corte (`crop_marks`): o que está selecionado ganha quatro cantos em L, como a
marca de corte de uma cópia. Seleção é forma, não só cor, então continua legível para quem não distingue cores.

Bahnschrift (a fonte técnica do Windows) nos títulos, números e rótulos; Segoe UI no texto corrido;
Consolas nas medidas e no código. As três vêm com o sistema e ficam nítidas em qualquer tamanho.
Contrastes conferidos: texto ≥ 4,5:1 sobre o fundo em que aparece; foco e bordas ativas ≥ 3:1.
"""

from __future__ import annotations

import sys
from functools import cache

from PySide6.QtCore import QEvent, QObject, QPointF, QRectF, Qt
from PySide6.QtGui import QColor, QFont, QGuiApplication, QPainter, QPainterPath, QPalette, QPen

FAMILY = "Segoe UI"
DISPLAY = "Bahnschrift"
MONO = "Consolas"

# Moldura: o revelador (tinta quente). ON_ESCURO 16,4:1 e ON_ESCURO_MUTED 6,3:1 sobre ESCURO.
ESCURO, ESCURO_2, ESCURO_3, ESCURO_LINE = "#141311", "#1e1c19", "#2a2723", "#3a3631"
ON_ESCURO, ON_ESCURO_MUTED = "#f2eee6", "#9c968c"
# Conteúdo: o papel. MUTED 6:1 e FAINT 4,5:1 sobre PAGE.
PAGE, SURFACE, FIELD, SUNKEN = "#f4f1eb", "#fbfaf7", "#ffffff", "#e9e5dd"
LINE, LINE_STRONG = "#dad4ca", "#b9b1a4"
INK, INK_2, MUTED, FAINT = "#141311", "#2e2b27", "#5f5850", "#736c62"
# A luz de segurança: preenche (com texto em tinta, 6,5:1) e marca sobre o escuro. Sobre o papel, o texto e as
# bordas de foco usam ACCENT_TEXT (5:1), porque o laranja claro some no papel.
ACCENT, ACCENT_HOVER, ACCENT_TEXT, ACCENT_SOFT = "#ff6a2b", "#ff8247", "#a63a0a", "#fbe3d6"
ON_ACCENT = INK
SIGNAL = ACCENT  # foco e cantos de corte sobre o escuro
FIXADOR = "#8fb8de"  # links e "na pasta" sobre o escuro (8,9:1); difere do laranja também em claridade
# Estados.
OK, REC, WARN = "#2f7d5b", "#e5484d", "#8a5300"
TEMP_FG, TEMP_BG, TEMP_ON_ESCURO = "#8a5300", "#f8e9cf", "#f2b33d"
DANGER_BG, DANGER_FG, DANGER_LINE = "#fbe9e6", "#b42318", "#f0c4bd"

PANEL = QColor(20, 19, 17, 244)  # painéis por cima da tela congelada: chapados, sem vidro
PANEL_LINE = QColor(242, 238, 230, 34)
DIM = QColor(14, 13, 11, 160)  # a penumbra fora da seleção

RADIUS = 6  # tudo: botões, campos, cartões
CROP_ARM = 12  # tamanho do braço de cada canto de corte


def apply(app: QGuiApplication) -> None:
    """Esquema claro no conteúdo (mesmo com o Windows no modo escuro) e a paleta da Câmara escura no app todo."""
    app.styleHints().setColorScheme(Qt.ColorScheme.Light)
    palette = QPalette()
    for role, color in ((QPalette.ColorRole.Window, PAGE), (QPalette.ColorRole.Base, FIELD),
                        (QPalette.ColorRole.AlternateBase, PAGE), (QPalette.ColorRole.Button, SURFACE),
                        (QPalette.ColorRole.WindowText, INK), (QPalette.ColorRole.Text, INK),
                        (QPalette.ColorRole.ButtonText, INK), (QPalette.ColorRole.PlaceholderText, FAINT),
                        (QPalette.ColorRole.Highlight, ACCENT_SOFT), (QPalette.ColorRole.HighlightedText, ACCENT_TEXT),
                        (QPalette.ColorRole.ToolTipBase, ESCURO), (QPalette.ColorRole.ToolTipText, ON_ESCURO),
                        (QPalette.ColorRole.Link, ACCENT_TEXT), (QPalette.ColorRole.Mid, LINE_STRONG),
                        (QPalette.ColorRole.Midlight, LINE), (QPalette.ColorRole.Light, SURFACE)):
        palette.setColor(role, QColor(color))
    app.setPalette(palette)
    app.setFont(font(13))
    app.setStyleSheet(app_stylesheet())
    if sys.platform == "win32":
        app._title_bars = _TitleBars(app)
        app.installEventFilter(app._title_bars)


class _TitleBars(QObject):
    """Barra de título escura, com o texto claro: a moldura da janela é a mesma das barras."""

    def eventFilter(self, obj, event) -> bool:
        if (event.type() == QEvent.Type.Show and obj.isWidgetType() and obj.isWindow()
                and obj.windowType() in (Qt.WindowType.Window, Qt.WindowType.Dialog)
                and not obj.windowFlags() & Qt.WindowType.FramelessWindowHint):
            title_bar(int(obj.winId()))
        return False


def title_bar(hwnd: int) -> None:
    import ctypes

    def bgr(color: str) -> int:
        c = QColor(color)
        return c.red() | c.green() << 8 | c.blue() << 16

    dwm = ctypes.windll.dwmapi
    # 20: modo escuro (os botões de fechar ficam claros); 35 e 36: cor do fundo e do texto; 34: borda.
    for attribute, value in ((20, 1), (35, bgr(ESCURO)), (36, bgr(ON_ESCURO)), (34, bgr(ESCURO))):
        v = ctypes.c_int(value)
        dwm.DwmSetWindowAttribute(hwnd, attribute, ctypes.byref(v), ctypes.sizeof(v))


def font(px: float, weight: int = 400, display: bool = False, mono: bool = False) -> QFont:
    """Fonte em pixels. `display` é a Bahnschrift (títulos, números, rótulos); `mono`, a Consolas."""
    f = QFont(MONO if mono else DISPLAY if display else FAMILY)
    f.setPixelSize(round(px))
    # Segoe UI e Bahnschrift têm 300, 400, 600 e 700 de verdade: um peso no meio seria inventado e borraria.
    f.setWeight(QFont.Weight(300 if weight < 350 else 400 if weight < 550 else 600 if weight < 650 else 700))
    return f


def motion() -> bool:
    """False se o Windows está com as animações desligadas (Acessibilidade > Efeitos visuais)."""
    if sys.platform != "win32":
        return True
    import ctypes

    value = ctypes.c_int(1)
    if not ctypes.windll.user32.SystemParametersInfoW(0x1042, 0, ctypes.byref(value), 0):  # SPI_GETCLIENTAREAANIMATION
        return True
    return bool(value.value)


def ms(duration: int) -> int:
    """Duração de animação, ou 0 se o Windows pede sem animação."""
    return duration if motion() else 0


def luz(alpha: int = 255) -> QColor:
    """A luz de segurança, chapada."""
    c = QColor(ACCENT)
    c.setAlpha(alpha)
    return c


def card(rect: QRectF, radius: float = RADIUS) -> QPainterPath:
    """Retângulo de cantos arredondados: painéis, cartões e avisos."""
    path = QPainterPath()
    path.addRoundedRect(rect, radius, radius)
    return path


def crop_marks(p: QPainter, rect: QRectF, color: QColor | str = ACCENT, arm: float = CROP_ARM,
               width: float = 2.0, out: float = 0.0) -> None:
    """Os cantos de corte: quatro Ls nos cantos de `rect`, afastados `out` px para fora. A marca da seleção."""
    r = rect.adjusted(-out, -out, out, out)
    arm = min(arm, r.width() / 2, r.height() / 2)
    pen = QPen(QColor(color), width)
    pen.setCapStyle(Qt.PenCapStyle.SquareCap)
    pen.setJoinStyle(Qt.PenJoinStyle.MiterJoin)
    p.save()
    p.setRenderHint(QPainter.RenderHint.Antialiasing)
    p.setPen(pen)
    p.setBrush(Qt.BrushStyle.NoBrush)
    for x, dx in ((r.left(), arm), (r.right(), -arm)):
        for y, dy in ((r.top(), arm), (r.bottom(), -arm)):
            p.drawPolyline([QPointF(x + dx, y), QPointF(x, y), QPointF(x, y + dy)])
    p.restore()


@cache
def _kbd_style() -> str:
    return (f"font-family:'{DISPLAY}'; font-size:11px; color:{ON_ESCURO}; background:{ESCURO_3};"
            f" padding:0 4px; border-radius:3px;")


def tip(label: str, shortcut: str | None = None) -> str:
    """Texto de tooltip com o atalho em destaque: "Ler o texto  Ctrl T"."""
    if not shortcut:
        return label
    return f"{label}&nbsp;&nbsp;<span style=\"{_kbd_style()}\">&nbsp;{shortcut}&nbsp;</span>"


def luz_qss() -> str:
    return ACCENT


# Botões. Primário: a luz de segurança com texto em tinta (um por tela). Os outros, discretos.
_BUTTONS = f"""
QPushButton {{ min-height: 34px; padding: 0 14px; border-radius: {RADIUS}px; border: 1px solid transparent;
    font-family: '{FAMILY}'; font-size: 13px; font-weight: 600; }}
QPushButton[variant="primary"] {{ background: {luz_qss()}; color: {ON_ACCENT}; }}
QPushButton[variant="primary"]:hover {{ background: {ACCENT_HOVER}; }}
QPushButton[variant="primary"]:pressed {{ background: {ACCENT_TEXT}; color: #ffffff; }}
QPushButton[variant="danger"] {{ background: {DANGER_BG}; color: {DANGER_FG}; border-color: {DANGER_LINE}; }}
QPushButton[variant="danger"]:hover {{ background: #fbdcd8; }}
QPushButton[variant="secondary"] {{ background: {SURFACE}; color: {INK}; border-color: {LINE}; }}
QPushButton[variant="secondary"]:hover {{ border-color: {ACCENT_TEXT}; color: {ACCENT_TEXT}; }}
QPushButton[variant="secondary"]:pressed {{ background: {SUNKEN}; }}
QPushButton[variant="ghost"] {{ background: transparent; color: {INK_2}; }}
QPushButton[variant="ghost"]:hover {{ background: {SUNKEN}; color: {INK}; }}
QPushButton[variant="ghost"]:checked {{ background: {ACCENT_SOFT}; color: {ACCENT_TEXT}; }}
QPushButton:disabled {{ background: transparent; color: {FAINT}; border-color: {LINE}; }}
QPushButton:focus {{ border: 2px solid {ACCENT_TEXT}; }}
"""
# Os mesmos botões sobre o escuro (barras laterais e painéis).
_BUTTONS_ON_ESCURO = f"""
QPushButton[variant="secondary"] {{ background: rgba(255,255,255,0.06); color: {ON_ESCURO};
    border-color: rgba(255,255,255,0.14); }}
QPushButton[variant="secondary"]:hover {{ background: rgba(255,255,255,0.11); border-color: {SIGNAL}; color: #ffffff; }}
QPushButton[variant="secondary"]:pressed {{ background: rgba(255,255,255,0.16); }}
QPushButton[variant="ghost"] {{ color: {ON_ESCURO_MUTED}; }}
QPushButton[variant="ghost"]:hover {{ background: rgba(255,255,255,0.08); color: {ON_ESCURO}; }}
QPushButton:focus {{ border-color: {SIGNAL}; }}
QPushButton:disabled {{ color: #5d6876; border-color: rgba(255,255,255,0.08); }}
"""
# Escolha única em segmentos (Segmented): a escolhida acende a luz.
_DIAL = f"""
QFrame#dial {{ background: {SUNKEN}; border: none; border-radius: {RADIUS}px; }}
QFrame#dial QToolButton {{ color: {INK_2}; background: transparent; border: none; border-radius: 3px;
    padding: 5px 12px; font-family: '{DISPLAY}'; font-size: 13px; font-weight: 600; }}
QFrame#dial QToolButton:hover {{ color: {INK}; background: rgba(255,255,255,0.7); }}
QFrame#dial QToolButton:checked {{ background: {luz_qss()}; color: {ON_ACCENT}; }}
"""
_DIAL_ON_ESCURO = f"""
QFrame#dial {{ background: rgba(255,255,255,0.07); }}
QFrame#dial QToolButton {{ color: {ON_ESCURO_MUTED}; }}
QFrame#dial QToolButton:hover {{ color: {ON_ESCURO}; background: rgba(255,255,255,0.08); }}
QFrame#dial QToolButton:checked {{ color: {ON_ACCENT}; }}
"""
_SCROLL = f"""
QScrollBar:vertical {{ background: transparent; width: 9px; margin: 2px; }}
QScrollBar::handle:vertical {{ background: {LINE_STRONG}; border-radius: 2px; min-height: 30px; }}
QScrollBar:horizontal {{ background: transparent; height: 9px; margin: 2px; }}
QScrollBar::handle:horizontal {{ background: {LINE_STRONG}; border-radius: 2px; min-width: 30px; }}
QScrollBar::add-line, QScrollBar::sub-line, QScrollBar::add-page, QScrollBar::sub-page {{ background: none; height: 0;
    width: 0; }}
"""


def app_stylesheet() -> str:
    """Estilo global: tooltips, menus (bandeja e botão direito) e diálogos, todos no escuro."""
    return f"""
QToolTip {{ background: {ESCURO}; color: {ON_ESCURO}; border: 1px solid {ESCURO_LINE}; padding: 5px 8px; border-radius: 3px;
    font-family: '{FAMILY}'; font-size: 12.5px; }}
QMenu {{ background: {ESCURO}; color: {ON_ESCURO}; border: 1px solid {ESCURO_LINE}; border-radius: {RADIUS}px; padding: 6px;
    font-family: '{FAMILY}'; font-size: 13.5px; min-width: 250px; }}
QMenu::item {{ padding: 8px 18px 8px 12px; border-radius: 4px; }}
QMenu::item:selected {{ background: {ESCURO_3}; color: #ffffff; }}
QMenu::item:disabled {{ color: {ON_ESCURO_MUTED}; }}
QMenu::icon {{ padding-left: 8px; }}
QMenu::separator {{ height: 1px; background: {ESCURO_LINE}; margin: 5px 6px; }}
QMenu::right-arrow {{ width: 8px; }}
QDialog#klickDialog {{ background: {SURFACE}; }}
QDialog#klickDialog QLabel {{ color: {INK_2}; font-family: '{FAMILY}'; font-size: 13.5px; }}
QDialog#klickDialog QLabel#title {{ color: {INK}; }}
QFrame#dialogFoot {{ background: {PAGE}; border-top: 1px solid {LINE}; }}
QLabel#hint {{ color: {MUTED}; font-size: 11px; }}
{_BUTTONS}
"""


def panel_stylesheet() -> str:
    """Barras e painéis por cima da tela (captura, editar, gravar, aviso): escuro chapado."""
    return f"""
QFrame#panel {{ background: transparent; border: none; }}
QToolButton {{ color: {ON_ESCURO}; background: transparent; border: 1px solid transparent; border-radius: 3px;
    padding: 6px; font-family: '{DISPLAY}'; }}
QToolButton:hover {{ background: rgba(255,255,255,0.09); color: #ffffff; }}
QToolButton:pressed {{ background: rgba(255,255,255,0.15); }}
QToolButton:checked {{ background: rgba(255,255,255,0.13); color: #ffffff; border-color: {SIGNAL}; }}
QToolButton:focus {{ border-color: {SIGNAL}; }}
QLabel {{ color: {ON_ESCURO}; }}
QFrame#divider {{ background: rgba(255,255,255,0.12); }}
QLabel[role="muted"] {{ color: {ON_ESCURO_MUTED}; }}
QLabel[role="section"] {{ color: {ON_ESCURO_MUTED}; font-family: '{DISPLAY}'; font-size: 13px; font-weight: 600; }}
{_DIAL}{_DIAL_ON_ESCURO}{_BUTTONS}{_BUTTONS_ON_ESCURO}
"""


def window_stylesheet() -> str:
    """Janelas (galeria, leitura, análise, configurações): conteúdo claro; o que tem objectName "escuro" é a moldura."""
    return f"""
QWidget#window {{ background: {PAGE}; color: {INK}; }}
QWidget#window QLabel {{ color: {INK}; }}
QWidget#window QLabel[role="muted"] {{ color: {MUTED}; }}
QWidget#window QLabel[role="section"] {{ color: {MUTED}; font-family: '{DISPLAY}'; font-size: 13px; font-weight: 600; }}
QWidget#escuro {{ background: {ESCURO}; }}
QWidget#escuro QLabel {{ color: {ON_ESCURO}; }}
QWidget#escuro QLabel[role="muted"], QWidget#escuro QLabel[role="section"] {{ color: {ON_ESCURO_MUTED}; }}
QLineEdit {{ background: {FIELD}; color: {INK}; border: 1px solid {LINE}; border-radius: {RADIUS}px;
    padding: 7px 12px; font-family: '{FAMILY}'; font-size: 13.5px; selection-background-color: {ACCENT_SOFT};
    selection-color: {ACCENT_TEXT}; }}
QLineEdit:focus {{ border: 1px solid {ACCENT_TEXT}; }}
QPlainTextEdit, QTextEdit {{ background: {FIELD}; color: {INK}; border: 1px solid {LINE}; border-radius: {RADIUS}px;
    padding: 8px; selection-background-color: {ACCENT_SOFT}; selection-color: {ACCENT_TEXT}; }}
QPlainTextEdit:focus, QTextEdit:focus {{ border-color: {ACCENT_TEXT}; }}
QListView, QScrollArea {{ background: transparent; border: none; }}
QComboBox {{ background: {FIELD}; color: {INK}; border: 1px solid {LINE}; border-radius: {RADIUS}px; padding: 6px 12px;
    min-width: 120px; }}
QComboBox QAbstractItemView {{ background: {FIELD}; color: {INK}; selection-background-color: {ACCENT_SOFT};
    selection-color: {ACCENT_TEXT}; }}
{_SCROLL}{_DIAL}{_BUTTONS}
QWidget#escuro QFrame#dial {{ background: rgba(255,255,255,0.07); }}
QWidget#escuro QFrame#dial QToolButton {{ color: {ON_ESCURO_MUTED}; }}
QWidget#escuro QFrame#dial QToolButton:checked {{ color: {ON_ACCENT}; }}
"""


def escuro_buttons() -> str:
    """Folha para um widget de fundo escuro dentro de uma janela clara (os botões ficam claros sobre o escuro)."""
    return _BUTTONS + _BUTTONS_ON_ESCURO
