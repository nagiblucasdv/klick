"""Overlay fullscreen onde o usuário arrasta o retângulo de seleção.

Um overlay por monitor, cada um mostrando a imagem congelada daquele monitor.
A seleção fica restrita a um monitor por vez.

Dois modos: o print (PrtSc), que só faz imagem (copiar, salvar, editar, ler, pesquisar,
analisar), e o de gravar (F7), que abre direto o painel de vídeo ou GIF.
Os painéis por cima da tela são escuros e chapados; fora da seleção a tela fica na penumbra.
Os cantos de corte da seleção são a luz de segurança e encaixam quando você solta o mouse.
"""

from __future__ import annotations

from PySide6.QtCore import QEasingCurve, QObject, QPoint, QPointF, QRect, QRectF, QSize, Qt, QVariantAnimation, Signal
from PySide6.QtGui import (QColor, QCursor, QGuiApplication, QImage, QKeySequence, QPainter, QPainterPath, QPen)
from PySide6.QtWidgets import QFrame, QHBoxLayout, QToolButton, QWidget

from klick import config, focus, icons, theme
from klick.actions import Action
from klick.capture import ScreenShot, Selection, to_physical
from klick.editor import EditBar, Marker, Tool, handle_mark_key
from klick.recording_ui import RecordSetup

MIN_SIZE = 3  # seleções menores que isso são tratadas como clique
CORNER = 20  # braço dos cantos de corte da seleção (eles também são as alças dos cantos)
LOUPE_PX = 15  # pixels de tela mostrados na lupa (ímpar: o do meio é o do cursor)
LOUPE_ZOOM = 8
GRAB = 7  # distância da borda da seleção que ainda pega a alça de ajustar o tamanho
HANDLE = 7  # lado do quadradinho das alças
RESIZE_CURSORS = {
    "t": Qt.CursorShape.SizeVerCursor, "b": Qt.CursorShape.SizeVerCursor,
    "l": Qt.CursorShape.SizeHorCursor, "r": Qt.CursorShape.SizeHorCursor,
    "tl": Qt.CursorShape.SizeFDiagCursor, "br": Qt.CursorShape.SizeFDiagCursor,
    "tr": Qt.CursorShape.SizeBDiagCursor, "bl": Qt.CursorShape.SizeBDiagCursor,
}

CTRL_KEYS = {
    Qt.Key.Key_T: Action.READ,
    Qt.Key.Key_E: Action.EDIT,
    Qt.Key.Key_L: Action.LENS,
    Qt.Key.Key_Q: Action.SQL,
}
HINTS = {
    Action.OCR: "Selecione o texto",
    Action.RECORD: "Selecione a área para gravar",
    Action.SQL: "Selecione a consulta, o JSON ou a tabela",
}

# (ação, ícone, rótulo, tooltip, atalho); None separa grupos
TOOLBAR = [
    (Action.COPY, "copy", "Copiar", "Copiar a imagem", "Enter"),
    (Action.SAVE, "save", "Salvar", "Salvar em arquivo", "Ctrl S"),
    (Action.EDIT, "mark", "Editar", "Editar imagem", "Ctrl E"),
    (Action.READ, "read", "Ler", "Ler o texto", "Ctrl T"),
    (Action.LENS, "lens", "Pesquisar", "Pesquisar a imagem no Google Lens", "Ctrl L"),
    (Action.SQL, "analysis", "Análise", "Análise: SQL, JSON e tabelas", "Ctrl Q"),
    None,
    (None, "close", "Fechar", "Cancelar", "Esc"),
]

TOOLBAR_STYLE = theme.panel_stylesheet() + f"""
QToolButton {{ padding: 7px 6px 19px; min-width: 62px; border-radius: 4px; font-size: 12px; font-weight: 600; }}
QToolButton[primary="true"] {{ background: {theme.luz_qss()}; color: {theme.ON_ACCENT}; }}
QToolButton[primary="true"]:hover {{ background: {theme.ACCENT_HOVER}; }}
QToolButton[primary="true"]:focus {{ border: 2px solid {theme.ON_ESCURO}; }}
"""


class KeyButton(QToolButton):
    """Botão da barra com o atalho escrito embaixo do nome: a tecla fica à vista, não só no tooltip."""

    def __init__(self, key: str, primary: bool):
        super().__init__()
        self.key = key
        self._primary = primary

    def paintEvent(self, event) -> None:
        super().paintEvent(event)
        p = QPainter(self)
        p.setFont(theme.font(10.5, 400, mono=True))
        color = QColor(theme.ON_ACCENT if self._primary else theme.ON_ESCURO_MUTED)
        p.setPen(color)
        p.drawText(QRectF(0, self.height() - 19, self.width(), 14), Qt.AlignmentFlag.AlignCenter, self.key)


class Toolbar(QFrame):
    triggered = Signal(object)  # Action
    closeRequested = Signal()

    def __init__(self, parent: QWidget):
        super().__init__(parent)
        self.setObjectName("panel")
        self.setStyleSheet(TOOLBAR_STYLE)
        self.setCursor(Qt.CursorShape.ArrowCursor)
        layout = QHBoxLayout(self)
        layout.setContentsMargins(5, 5, 5, 5)
        layout.setSpacing(2)
        label_font = theme.font(12, 600, display=True)
        self.buttons: dict[Action | None, QToolButton] = {}
        for entry in TOOLBAR:
            if entry is None:
                divider = QFrame(objectName="divider")
                divider.setFixedSize(1, 30)
                layout.addWidget(divider)
                continue
            action, icon_name, label, tip, key = entry
            primary = action is Action.COPY
            color = theme.ON_ACCENT if primary else theme.ON_ESCURO
            button = KeyButton(key, primary)
            button.setText(label)
            button.setAccessibleName(f"{label} ({key})")
            button.setIcon(icons.icon(icon_name, color, hover=theme.ON_ACCENT if primary else "#ffffff"))
            button.setIconSize(QSize(18, 18))
            button.setToolButtonStyle(Qt.ToolButtonStyle.ToolButtonTextUnderIcon)
            button.setFont(label_font)
            button.setToolTip(theme.tip(tip, key))
            button.setProperty("primary", primary)
            button.setCursor(Qt.CursorShape.PointingHandCursor)
            if action is None:
                button.clicked.connect(self.closeRequested.emit)
            else:
                button.clicked.connect(lambda _=False, a=action: self.triggered.emit(a))
            self.buttons[action] = button
            layout.addWidget(button)
        self.adjustSize()
        self.hide()


class SelectionOverlay(QWidget):
    selected = Signal(object, object)  # Action, Selection
    cancelled = Signal()
    selectionStarted = Signal()

    def __init__(self, shot: ScreenShot, direct_action: Action | None = None):
        super().__init__(
            None,
            Qt.WindowType.FramelessWindowHint | Qt.WindowType.WindowStaysOnTopHint | Qt.WindowType.Tool,
        )
        self._image = shot.image
        self._screen_origin = shot.origin
        self._direct_action = direct_action
        self._selection = QRectF()
        self._previous = QRectF()  # seleção de antes de um clique fora (volta se não virar arrasto)
        self._origin = QPointF()
        self._drag: str | None = None  # "create" | "move" | "resize"
        self._handle = ""  # alça sendo arrastada: "t", "br"… (cima, baixo, esquerda, direita)
        self._before_resize = QRectF()
        self._started = False  # o arrasto já virou seleção nova
        self._cursor: QPointF | None = None
        self._picked: str | None = None  # cor copiada com C, mostrada na lupa
        self._marker: Marker | None = None  # edição dentro da própria captura
        self._markbar: EditBar | None = None
        self._setup: RecordSetup | None = None  # vídeo ou GIF, som e qualidade antes de gravar
        self._loupe = config.option("loupe")
        self._guides = config.option("guides")
        # Encaixe dos cantos ao soltar o mouse: 0 = longe e apagados, 1 = no lugar.
        self._snap = 1.0
        self._snapper = QVariantAnimation(self, startValue=0.0, endValue=1.0, duration=theme.ms(300),
                                          easingCurve=QEasingCurve.Type.OutBack)
        self._snapper.valueChanged.connect(self._on_snap)

        self.setAttribute(Qt.WidgetAttribute.WA_DeleteOnClose)
        self.setMouseTracking(True)
        self.setCursor(Qt.CursorShape.CrossCursor)
        self.setScreen(shot.screen)
        self.setGeometry(shot.screen.geometry())

        self._toolbar = Toolbar(self)
        self._toolbar.triggered.connect(self._finish)
        self._toolbar.closeRequested.connect(self.cancelled.emit)

        self.setFocusPolicy(Qt.FocusPolicy.StrongFocus)

    # --- API ---------------------------------------------------------------

    @property
    def selection(self) -> QRectF:
        return QRectF(self._selection)

    def clear_selection(self) -> None:
        self.exit_mark()
        self.exit_record_setup()
        self._selection = QRectF()
        self._previous = QRectF()
        self._toolbar.hide()
        self.update()

    @property
    def marking(self) -> bool:
        return self._marker is not None

    @property
    def marker(self) -> Marker | None:
        return self._marker

    def enter_mark(self) -> None:
        """Edita o print aqui mesmo: a barra de editar aparece embaixo da seleção."""
        if not self._has_selection() or self._marker is not None:
            return
        self._toolbar.hide()
        self._marker = Marker(self.cropped(), self._image.width() / max(1, self.width()))
        self._marker.changed.connect(self.update)
        self._marker.picked.connect(self._on_picked)
        if self._markbar is None:
            bar = EditBar(self)
            bar.toolChosen.connect(self._set_tool)
            bar.colorChosen.connect(lambda color: (self._marker.set_color(color), bar.set_color(color)))
            bar.sizeChosen.connect(lambda size: self._marker.set_size(size))
            bar.undoRequested.connect(lambda: self._marker.undo())
            bar.saveRequested.connect(lambda: self._finish(Action.SAVE))
            bar.doneRequested.connect(lambda: self._finish(Action.COPY))
            self._markbar = bar
        self._markbar.set_tool(Tool.BOX)
        self._markbar.set_color(self._marker.color)
        self._markbar.size.set_value("medium")
        self._place_below(self._markbar)
        self.setCursor(Qt.CursorShape.CrossCursor)
        self.update()

    @property
    def record_setup(self) -> RecordSetup | None:
        return self._setup

    def enter_record_setup(self) -> None:
        """Pergunta vídeo ou GIF, som e qualidade ao lado da seleção antes de começar a gravar."""
        if not self._has_selection():
            return
        self.exit_record_setup()
        self._toolbar.hide()
        setup = RecordSetup(self, config.record_format())
        phys = to_physical(self._selection, self.size(), self._image.size())
        setup.set_area(phys.width(), phys.height())
        setup.startRequested.connect(self._start_recording)
        setup.backRequested.connect(self._back_from_setup)
        self._setup = setup
        self._place_beside(setup)
        setup.start.setFocus()
        self.update()

    def exit_record_setup(self) -> None:
        if self._setup is not None:
            self._setup.hide()
            self._setup.deleteLater()
            self._setup = None

    def _back_from_setup(self) -> None:
        self.exit_record_setup()
        self.setFocus()
        self.update()

    def _start_recording(self, fmt: str, quality: str, sound: str) -> None:
        selection = self.current()
        selection.quality, selection.sound = quality, sound
        self.selected.emit(Action.GIF if fmt == "gif" else Action.RECORD, selection)

    def exit_mark(self) -> None:
        if self._marker is None:
            return
        self._marker = None
        if self._markbar is not None:
            self._markbar.hide()
        if self._has_selection():
            self._place_toolbar()
        self.update()

    def cropped(self) -> QImage:
        rect = to_physical(self._selection, self.size(), self._image.size())
        return self._image.copy(rect)

    def current(self) -> Selection:
        rect = to_physical(self._selection, self.size(), self._image.size())
        marked = self._marker is not None and bool(self._marker.shapes or self._marker.editing)
        return Selection(
            image=self._marker.result() if marked else self._image.copy(rect),
            rect=rect.translated(self._screen_origin),
            logical=self._selection.toAlignedRect().translated(self.geometry().topLeft()),
            screen=self.screen(),
            marked=marked,
        )

    def pixel_at(self, pos: QPointF) -> QPoint:
        """Pixel físico da imagem congelada sob um ponto lógico do overlay."""
        sx = self._image.width() / max(1, self.width())
        sy = self._image.height() / max(1, self.height())
        return QPoint(min(int(pos.x() * sx), self._image.width() - 1), min(int(pos.y() * sy), self._image.height() - 1))

    # --- eventos -----------------------------------------------------------

    def showEvent(self, event) -> None:
        super().showEvent(event)
        self.activateWindow()
        self.raise_()
        self.setFocus()

    def enterEvent(self, event) -> None:
        # Garante que Esc/atalhos funcionem no monitor onde o mouse está.
        self.activateWindow()
        self.setFocus()
        super().enterEvent(event)

    def leaveEvent(self, event) -> None:
        self._cursor = None
        self.update()
        super().leaveEvent(event)

    def keyPressEvent(self, event) -> None:
        if self._setup is not None:
            if event.key() in (Qt.Key.Key_Return, Qt.Key.Key_Enter):
                self._setup.accept()
            elif event.key() == Qt.Key.Key_Escape:
                self._back_from_setup()
            return
        if self._marker is not None:
            if handle_mark_key(self._marker, self._markbar, event):
                self.update()
                return
            if event.key() == Qt.Key.Key_Escape:
                self.exit_mark()
                return
        if event.key() == Qt.Key.Key_Escape:
            self.cancelled.emit()
        elif self._direct_action is Action.RECORD:
            if event.key() in (Qt.Key.Key_Return, Qt.Key.Key_Enter):
                self._finish(Action.RECORD)
        elif event.key() in (Qt.Key.Key_Return, Qt.Key.Key_Enter) or event.matches(QKeySequence.StandardKey.Copy):
            self._finish(Action.COPY)
        elif event.matches(QKeySequence.StandardKey.Save):
            self._finish(Action.SAVE)
        elif event.modifiers() == Qt.KeyboardModifier.ControlModifier and event.key() in CTRL_KEYS:
            self._finish(CTRL_KEYS[event.key()])
        elif event.key() == Qt.Key.Key_C and event.modifiers() == Qt.KeyboardModifier.NoModifier and self._cursor:
            self._pick_color()
        else:
            super().keyPressEvent(event)

    def mousePressEvent(self, event) -> None:
        pos = event.position()
        if self._marker is not None:
            if event.button() == Qt.MouseButton.LeftButton:
                self._marker.press(self._to_crop(pos))
            return
        if self._setup is not None:
            self._back_from_setup()  # clicou fora do painel: volta a selecionar
        if event.button() == Qt.MouseButton.RightButton:
            if self._has_selection():
                self.clear_selection()
            else:
                self.cancelled.emit()
            return
        if event.button() != Qt.MouseButton.LeftButton:
            return
        handle = self._handle_at(pos)
        if handle:
            self._toolbar.hide()
            self._drag = "resize"
            self._handle = handle
            self._before_resize = QRectF(self._selection)
        elif self._has_selection() and self._selection.contains(pos):
            self._toolbar.hide()
            self._drag = "move"
            self._origin = pos - self._selection.topLeft()
        else:
            # Ainda não apaga a seleção atual: um clique solto fora dela (ou neste monitor, com a
            # seleção no outro) não deve recomeçar o print. Só um arrasto de verdade começa outra.
            self._drag = "create"
            self._started = False
            self._origin = pos
            self._previous = QRectF(self._selection)
        self.update()

    def mouseMoveEvent(self, event) -> None:
        pos = self._clamp(event.position())
        self._cursor = pos
        self._picked = None
        if self._marker is not None:
            self._marker.move(self._to_crop(pos))
            self.update()
            return
        if self._drag == "create":
            rect = QRectF(self._origin, pos).normalized()
            if not self._started and (rect.width() >= MIN_SIZE or rect.height() >= MIN_SIZE):
                self._started = True
                self._toolbar.hide()
                self.selectionStarted.emit()
            if self._started:
                self._selection = rect
        elif self._drag == "move":
            rect = QRectF(self._selection)
            rect.moveTopLeft(pos - self._origin)
            self._selection = self._keep_inside(rect)
        elif self._drag == "resize":
            self._resize_to(pos)
        else:
            handle = self._handle_at(event.position())
            inside = self._has_selection() and self._selection.contains(event.position())
            self.setCursor(RESIZE_CURSORS[handle] if handle else
                           Qt.CursorShape.SizeAllCursor if inside else Qt.CursorShape.CrossCursor)
        self.update()

    def mouseReleaseEvent(self, event) -> None:
        if self._marker is not None:
            if event.button() == Qt.MouseButton.LeftButton:
                self._marker.release(self._to_crop(event.position()))
            return
        if event.button() != Qt.MouseButton.LeftButton or self._drag is None:
            return
        drag, self._drag = self._drag, None
        if drag == "create" and not (self._started and self._has_selection()):
            self._selection = QRectF(self._previous)  # foi só um clique: fica a seleção de antes
            self._previous = QRectF()
            if self._has_selection() and self._direct_action is None:
                self._place_toolbar()
            self.update()
            return
        self._previous = QRectF()
        if self._direct_action is not None and self._direct_action is not Action.RECORD:
            self._finish(self._direct_action)
            return
        if drag == "create":
            self._snap_corners()
        if self._direct_action is Action.RECORD:
            self._finish(Action.RECORD)
            return
        self._place_toolbar()
        self.update()

    def mouseDoubleClickEvent(self, event) -> None:
        if self._marker is not None or self._direct_action is not None:
            return
        if self._has_selection() and self._selection.contains(event.position()) \
                and not self._handle_at(event.position()):
            self._finish(Action.COPY)

    def paintEvent(self, event) -> None:
        p = QPainter(self)
        p.drawImage(self.rect(), self._image)

        dim = QPainterPath()
        dim.setFillRule(Qt.FillRule.OddEvenFill)
        dim.addRect(QRectF(self.rect()))
        if self._has_selection():
            dim.addRect(self._selection)
        p.fillPath(dim, theme.DIM)

        if self._marker is not None:
            scale = self._marker.scale
            p.save()
            p.setRenderHint(QPainter.RenderHint.Antialiasing)
            p.setClipRect(self._selection)
            p.translate(self._selection.topLeft())
            p.scale(1 / scale, 1 / scale)
            self._marker.paint(p)
            p.restore()
        if self._has_selection():
            self._draw_selection(p)
        elif self._drag is None:
            hint = HINTS.get(self._direct_action, "Arraste para selecionar")
            self._draw_hint(p, hint)
        for panel in (self._toolbar, self._markbar, self._setup):
            if panel is not None and panel.isVisible():
                self._draw_panel(p, QRectF(panel.geometry()))
        picking = self._marker is not None and self._marker.tool is Tool.PICK
        if self._cursor is not None and self._drag != "move" and not self._toolbar.isVisible() \
                and self._setup is None and (self._loupe or picking) and (self._marker is None or picking):
            self._draw_loupe(p, self._cursor)

    # --- internos ----------------------------------------------------------

    def _finish(self, action: Action) -> None:
        if not self._has_selection():
            return
        if action is Action.EDIT and self._direct_action is None:
            self.enter_mark()
            return
        if action is Action.RECORD:
            if config.option("record_ask"):
                self.enter_record_setup()
            else:
                self._start_recording(config.record_format(), config.record_quality(), config.record_audio())
            return
        self.selected.emit(action, self.current())

    def _snap_corners(self) -> None:
        if self._snapper.duration():
            self._snap = 0.0
            self._snapper.stop()
            self._snapper.start()

    def _on_snap(self, value) -> None:
        self._snap = float(value)
        self.update()

    def _to_crop(self, pos: QPointF) -> QPointF:
        """Ponto lógico do overlay -> pixel do recorte que está sendo editado."""
        scale = self._marker.scale
        return QPointF((pos.x() - self._selection.left()) * scale, (pos.y() - self._selection.top()) * scale)

    def _set_tool(self, tool: Tool) -> None:
        self._marker.set_tool(tool)
        self.update()

    def _on_picked(self, color: str) -> None:
        self._picked = color
        self.update()

    def _place_beside(self, bar: QWidget) -> None:
        """Põe um painel ao lado da seleção (direita, senão esquerda, senão dentro)."""
        bar.adjustSize()
        gap = 12
        sel = self._selection
        x = sel.right() + gap
        if x + bar.width() > self.width():
            x = sel.left() - gap - bar.width()
        if x < 0:
            x = max(4, sel.right() - bar.width() - gap)  # sem espaço dos lados: fica dentro, à direita
        y = min(max(sel.top(), 4), self.height() - bar.height() - 4)
        bar.move(round(x), round(y))
        bar.show()
        bar.raise_()

    def _place_below(self, bar: QWidget) -> None:
        """Põe uma barra embaixo da seleção (senão em cima, senão dentro, embaixo)."""
        bar.adjustSize()
        gap = 10
        sel = self._selection
        y = sel.bottom() + gap
        if y + bar.height() > self.height():
            y = sel.top() - bar.height() - gap - 30  # acima, deixando lugar para a medida
        if y < 0:
            y = sel.bottom() - bar.height() - gap
        x = min(max(sel.left(), 4), self.width() - bar.width() - 4)
        bar.move(round(x), round(y))
        bar.show()
        bar.raise_()

    def _place_toolbar(self) -> None:
        self._place_below(self._toolbar)

    def _handle_at(self, pos: QPointF) -> str:
        """Alça da seleção sob o ponto: "t", "b", "l", "r" ou um canto ("tl"…); "" se não tem. Editando, o recorte
        fica fixo."""
        if not self._has_selection() or self._marker is not None:
            return ""
        sel = self._selection
        if not sel.adjusted(-GRAB, -GRAB, GRAB, GRAB).contains(pos):
            return ""
        top, bottom = abs(pos.y() - sel.top()), abs(pos.y() - sel.bottom())
        left, right = abs(pos.x() - sel.left()), abs(pos.x() - sel.right())
        vertical = ("t" if top <= bottom else "b") if min(top, bottom) <= GRAB else ""
        horizontal = ("l" if left <= right else "r") if min(left, right) <= GRAB else ""
        return vertical + horizontal

    def _resize_to(self, pos: QPointF) -> None:
        """Move só os lados da alça; o lado oposto fica parado. Passou do outro lado, a seleção inverte."""
        left, top = self._before_resize.left(), self._before_resize.top()
        right, bottom = self._before_resize.right(), self._before_resize.bottom()
        if "l" in self._handle:
            left = pos.x()
        elif "r" in self._handle:
            right = pos.x()
        if "t" in self._handle:
            top = pos.y()
        elif "b" in self._handle:
            bottom = pos.y()
        rect = QRectF(QPointF(left, top), QPointF(right, bottom)).normalized()
        if rect.width() >= MIN_SIZE and rect.height() >= MIN_SIZE:
            self._selection = rect

    def _has_selection(self) -> bool:
        return self._selection.width() >= MIN_SIZE and self._selection.height() >= MIN_SIZE

    def _clamp(self, pos: QPointF) -> QPointF:
        return QPointF(min(max(pos.x(), 0), self.width() - 1), min(max(pos.y(), 0), self.height() - 1))

    def _keep_inside(self, rect: QRectF) -> QRectF:
        x = min(max(rect.x(), 0), self.width() - rect.width())
        y = min(max(rect.y(), 0), self.height() - rect.height())
        rect.moveTo(x, y)
        return rect

    def _pick_color(self) -> None:
        color = self._image.pixelColor(self.pixel_at(self._cursor)).name().upper()
        QGuiApplication.clipboard().setText(color)
        self._picked = color
        self.update()

    def _draw_panel(self, p: QPainter, rect: QRectF) -> None:
        """Painel escuro chapado por cima da tela, com uma sombra curta embaixo. Sem vidro: lê igual em qualquer fundo."""
        p.save()
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        p.fillPath(theme.card(rect.adjusted(-1, 2, 1, 6)), QColor(0, 0, 0, 70))
        path = theme.card(rect)
        p.fillPath(path, theme.PANEL)
        p.setPen(QPen(theme.PANEL_LINE, 1))
        p.setBrush(Qt.BrushStyle.NoBrush)
        p.drawPath(path)
        p.restore()

    def _draw_selection(self, p: QPainter) -> None:
        sel = self._selection
        pen = QPen(QColor(255, 255, 255, 150), 1)
        pen.setCosmetic(True)
        p.setPen(pen)
        p.drawRect(sel)

        if self._drag in ("create", "resize") and self._guides:
            # Linhas dos terços enquanto arrasta, como no visor de uma câmera.
            guide = QPen(QColor(255, 255, 255, 80), 1)
            guide.setCosmetic(True)
            p.setPen(guide)
            for i in (1, 2):
                x = sel.left() + sel.width() * i / 3
                y = sel.top() + sel.height() * i / 3
                p.drawLine(QPointF(x, sel.top()), QPointF(x, sel.bottom()))
                p.drawLine(QPointF(sel.left(), y), QPointF(sel.right(), y))

        p.save()
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        corner = QPen(theme.luz(), 4)
        corner.setCapStyle(Qt.PenCapStyle.SquareCap)
        corner.setJoinStyle(Qt.PenJoinStyle.MiterJoin)
        p.setPen(corner)
        p.setOpacity(max(0.0, min(1.0, self._snap)))
        away = (1.0 - self._snap) * 16  # no encaixe, os cantos chegam de fora
        arm = min(CORNER, sel.width() / 2, sel.height() / 2)
        for x, dx, ox in ((sel.left() - 2, arm, -away), (sel.right() + 2, -arm, away)):
            for y, dy, oy in ((sel.top() - 2, arm, -away), (sel.bottom() + 2, -arm, away)):
                p.drawPolyline([QPointF(x + ox + dx, y + oy), QPointF(x + ox, y + oy), QPointF(x + ox, y + oy + dy)])
        p.restore()
        if self._marker is None and self._drag != "create":
            self._draw_handles(p)

        phys = to_physical(sel, self.size(), self._image.size())
        self._badge(p, f"{phys.width()} × {phys.height()}", sel.topLeft())

    def _draw_handles(self, p: QPainter) -> None:
        """Os pontos de ajuste no meio de cada lado, se couber. Nos cantos, a alça é o próprio canto de corte."""
        sel = self._selection
        points = []
        if sel.width() >= 6 * HANDLE:
            points += [QPointF(sel.center().x(), sel.top()), QPointF(sel.center().x(), sel.bottom())]
        if sel.height() >= 6 * HANDLE:
            points += [QPointF(sel.left(), sel.center().y()), QPointF(sel.right(), sel.center().y())]
        p.save()
        p.setPen(QPen(QColor(theme.ESCURO), 1))
        p.setBrush(QColor("#ffffff"))
        for point in points:
            p.drawRect(QRectF(point.x() - HANDLE / 2, point.y() - HANDLE / 2, HANDLE, HANDLE))
        p.restore()

    def _badge(self, p: QPainter, text: str, anchor: QPointF) -> None:
        p.setFont(theme.font(14, 600, display=True))
        metrics = p.fontMetrics()
        box = QRectF(0, 0, metrics.horizontalAdvance(text) + 20, metrics.height() + 8)
        y = anchor.y() - box.height() - 8
        box.moveTo(anchor.x() - 2, y if y >= 0 else anchor.y() + 8)
        self._draw_panel(p, box)
        p.setPen(QColor(theme.ON_ESCURO))
        p.drawText(box, Qt.AlignmentFlag.AlignCenter, text)

    def _draw_hint(self, p: QPainter, text: str) -> None:
        p.setFont(theme.font(15, 600, display=True))
        metrics = p.fontMetrics()
        key_font = theme.font(12, 600, display=True)
        key = "Esc"
        key_w = 36
        box = QRectF(0, 0, metrics.horizontalAdvance(text) + key_w + 46, 42)
        box.moveCenter(QPointF(self.width() / 2, 48))
        self._draw_panel(p, box)
        p.setPen(QColor(theme.ON_ESCURO))
        p.drawText(box.adjusted(20, 0, 0, 0), Qt.AlignmentFlag.AlignVCenter | Qt.AlignmentFlag.AlignLeft, text)
        kbox = QRectF(box.right() - key_w - 16, box.center().y() - 10, key_w, 20)
        p.setPen(QPen(QColor(255, 255, 255, 40), 1))
        p.setBrush(QColor(255, 255, 255, 18))
        p.drawRoundedRect(kbox, 3, 3)
        p.setFont(key_font)
        p.setPen(QColor(theme.ON_ESCURO))
        p.drawText(kbox, Qt.AlignmentFlag.AlignCenter, key)

    def _draw_loupe(self, p: QPainter, pos: QPointF) -> None:
        """Lupa junto ao cursor: pixels ampliados, posição física e a cor do ponto."""
        center = self.pixel_at(pos)
        half = LOUPE_PX // 2
        source = QRect(center.x() - half, center.y() - half, LOUPE_PX, LOUPE_PX)
        size = LOUPE_PX * LOUPE_ZOOM
        info_h = 26
        x, y = pos.x() + 22, pos.y() + 22
        if x + size > self.width():
            x = pos.x() - 22 - size
        if y + size + info_h > self.height():
            y = pos.y() - 22 - size - info_h
        lens = QRectF(x, y, size, size)

        self._draw_panel(p, lens.adjusted(-5, -5, 5, 5 + info_h))
        p.save()
        clip = QPainterPath()
        clip.addRoundedRect(lens, 3, 3)
        p.setClipPath(clip)
        p.fillRect(lens, QColor(theme.FIELD))
        p.setRenderHint(QPainter.RenderHint.SmoothPixmapTransform, False)
        visible = source.intersected(self._image.rect())
        if not visible.isEmpty():
            target = QRectF(lens.left() + (visible.left() - source.left()) * LOUPE_ZOOM,
                            lens.top() + (visible.top() - source.top()) * LOUPE_ZOOM,
                            visible.width() * LOUPE_ZOOM, visible.height() * LOUPE_ZOOM)
            p.drawImage(target, self._image, QRectF(visible))
        grid = QPen(QColor(0, 0, 0, 28), 1)
        p.setPen(grid)
        for i in range(1, LOUPE_PX):
            p.drawLine(QPointF(lens.left() + i * LOUPE_ZOOM, lens.top()), QPointF(lens.left() + i * LOUPE_ZOOM, lens.bottom()))
            p.drawLine(QPointF(lens.left(), lens.top() + i * LOUPE_ZOOM), QPointF(lens.right(), lens.top() + i * LOUPE_ZOOM))
        cross = QColor(theme.SIGNAL)
        cross.setAlpha(70)
        mid = half * LOUPE_ZOOM
        p.fillRect(QRectF(lens.left() + mid, lens.top(), LOUPE_ZOOM, size), cross)
        p.fillRect(QRectF(lens.left(), lens.top() + mid, size, LOUPE_ZOOM), cross)
        p.setPen(QPen(QColor(theme.SIGNAL), 1.5))
        p.setBrush(Qt.BrushStyle.NoBrush)
        p.drawRect(QRectF(lens.left() + mid, lens.top() + mid, LOUPE_ZOOM, LOUPE_ZOOM))
        p.restore()

        p.save()
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        color = self._image.pixelColor(center) if self._image.rect().contains(center) else QColor("black")
        info = QRectF(lens.left(), lens.bottom() + 4, size, info_h - 4)
        p.setFont(theme.font(12, 600, display=True))
        p.setPen(QColor(theme.ON_ESCURO))
        label = f"Copiado {self._picked}" if self._picked else f"x {center.x()}  y {center.y()}"
        p.drawText(info.adjusted(2, 0, -20, 0), Qt.AlignmentFlag.AlignVCenter | Qt.AlignmentFlag.AlignLeft, label)
        chip = QRectF(info.right() - 16, info.center().y() - 7, 14, 14)
        p.setPen(QPen(QColor(255, 255, 255, 90), 1))
        p.setBrush(color)
        p.drawRoundedRect(chip, 2, 2)
        p.restore()


class CaptureSession(QObject):
    """Abre um overlay por monitor e entrega a primeira seleção concluída."""

    finished = Signal(object, object)  # Action, Selection
    cancelled = Signal()

    def __init__(self, shots: list[ScreenShot], direct_action: Action | None = None):
        super().__init__()
        self._overlays = [SelectionOverlay(shot, direct_action) for shot in shots]
        for overlay in self._overlays:
            overlay.selected.connect(self._on_selected)
            overlay.cancelled.connect(self._on_cancelled)
            overlay.selectionStarted.connect(lambda o=overlay: self._clear_others(o))

    def start(self) -> None:
        for overlay in self._overlays:
            overlay.show()
        # Foca o overlay do monitor onde está o cursor (de verdade: o Esc e os atalhos valem antes do 1º clique).
        cursor_screen = QGuiApplication.screenAt(QCursor.pos())
        for overlay in self._overlays:
            if overlay.screen() is cursor_screen:
                focus.take(overlay)

    @property
    def overlays(self) -> list[SelectionOverlay]:
        return list(self._overlays)

    def _clear_others(self, active: SelectionOverlay) -> None:
        for overlay in self._overlays:
            if overlay is not active:
                overlay.clear_selection()

    def _close_all(self) -> None:
        for overlay in self._overlays:
            overlay.close()
        self._overlays.clear()

    def _on_selected(self, action: Action, selection: Selection) -> None:
        self._close_all()
        self.finished.emit(action, selection)

    def _on_cancelled(self) -> None:
        self._close_all()
        self.cancelled.emit()
