"""Ícone do app: a marca da Câmara escura. Quatro cantos de corte laranja em volta de um ponto de papel,
sobre a tinta: é o próprio gesto do Klick (recortar um instante) desenhado em 64 px.

Fica em SVG no próprio código (sem arquivo). Em 16 e 24 px os traços engrossam e o ponto cresce,
para continuar nítido na bandeja.
"""

from __future__ import annotations

from functools import cache

from PySide6.QtCore import QByteArray, QRectF, Qt
from PySide6.QtGui import QIcon, QPainter, QPixmap
from PySide6.QtSvg import QSvgRenderer

_CORNERS = "M14 25 V14 H25 M39 14 H50 V25 M50 39 V50 H39 M25 50 H14 V39"

FULL = f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64">
<rect x="2" y="2" width="60" height="60" rx="14" fill="#141311"/>
<path d="{_CORNERS}" fill="none" stroke="#FF6A2B" stroke-width="5" stroke-linecap="square"/>
<circle cx="32" cy="32" r="6" fill="#F2EEE6"/>
</svg>"""

SMALL = """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64">
<rect x="0" y="0" width="64" height="64" rx="12" fill="#141311"/>
<path d="M11 26 V11 H26 M38 11 H53 V26 M53 38 V53 H38 M26 53 H11 V38" fill="none" stroke="#FF6A2B"
 stroke-width="8" stroke-linecap="square"/>
<circle cx="32" cy="32" r="8" fill="#F2EEE6"/>
</svg>"""

SIZES = (16, 24, 32, 48, 64, 128, 256)


@cache
def app_icon() -> QIcon:
    icon = QIcon()
    for size in SIZES:
        icon.addPixmap(_draw(size))
    return icon


def _draw(size: int) -> QPixmap:
    renderer = QSvgRenderer(QByteArray((SMALL if size <= 24 else FULL).encode()))
    pixmap = QPixmap(size, size)
    pixmap.fill(Qt.GlobalColor.transparent)
    p = QPainter(pixmap)
    p.setRenderHint(QPainter.RenderHint.Antialiasing)
    renderer.render(p, QRectF(0, 0, size, size))
    p.end()
    return pixmap
