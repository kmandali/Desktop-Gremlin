import sys
import random
from pathlib import Path

from PySide6.QtCore import Qt, QPoint, QTimer
from PySide6.QtGui import QMovie, QAction
from PySide6.QtWidgets import (
    QApplication,
    QFileDialog,
    QLabel,
    QMenu,
    QVBoxLayout,
    QWidget,
)


JOKES = [
    "Why don’t scientists trust atoms?\nBecause they make up everything.",
    "Why did the scarecrow win an award?\nBecause he was outstanding in his field.",
    "Why don’t skeletons fight each other?\nThey don’t have the guts.",
    "What do you call fake spaghetti?\nAn impasta.",
    "Why did the computer go to therapy?\nIt had too many bytes from the past.",
    "Why was the broom late?\nIt swept in.",
    "What do you call cheese that isn’t yours?\nNacho cheese.",
    "Why did the coffee file a police report?\nIt got mugged.",
    "Why can’t your nose be 12 inches long?\nBecause then it would be a foot.",
    "Why did the math book look sad?\nBecause it had too many problems.",
]

JOKE_INTERVAL_MS = 12000
JOKE_VISIBLE_MS = 5000
DEFAULT_SCALE = 1.0


class DesktopPet(QWidget):
    def __init__(self, gif_path: Path):
        super().__init__()
        self.gif_path = gif_path
        self.drag_offset = QPoint()
        self.movie = None
        self.pet_scale = DEFAULT_SCALE

        self.setWindowTitle("Desktop Pet")

        # Frameless + always on top + transparent window
        self.setWindowFlags(
            Qt.FramelessWindowHint |
            Qt.Tool |
            Qt.WindowStaysOnTopHint
        )
        self.setAttribute(Qt.WA_TranslucentBackground, True)

        self.setup_ui()
        self.load_gif(self.gif_path)
        self.setup_timers()
        self.position_initially()

    def setup_ui(self):
        self.layout = QVBoxLayout()
        self.layout.setContentsMargins(8, 8, 8, 8)
        self.layout.setSpacing(6)
        self.setLayout(self.layout)

        self.joke_label = QLabel("")
        self.joke_label.setWordWrap(True)
        self.joke_label.setMaximumWidth(280)
        self.joke_label.setStyleSheet("""
            QLabel {
                background: rgba(255, 255, 255, 235);
                color: black;
                border: 1px solid rgba(0, 0, 0, 60);
                border-radius: 14px;
                padding: 10px;
                font-size: 14px;
            }
        """)
        self.joke_label.hide()
        self.layout.addWidget(self.joke_label, alignment=Qt.AlignHCenter)

        self.pet_label = QLabel("")
        self.pet_label.setStyleSheet("background: transparent;")
        self.pet_label.setAlignment(Qt.AlignCenter)
        self.layout.addWidget(self.pet_label, alignment=Qt.AlignCenter)

    def setup_timers(self):
        self.joke_timer = QTimer(self)
        self.joke_timer.timeout.connect(self.show_random_joke)
        self.joke_timer.start(JOKE_INTERVAL_MS)

        self.hide_joke_timer = QTimer(self)
        self.hide_joke_timer.setSingleShot(True)
        self.hide_joke_timer.timeout.connect(self.joke_label.hide)

    def position_initially(self):
        screen = QApplication.primaryScreen().availableGeometry()
        self.adjustSize()
        x = screen.right() - self.width() - 80
        y = screen.bottom() - self.height() - 80
        self.move(x, y)

    def load_gif(self, gif_path: Path):
        if not gif_path.exists():
            raise FileNotFoundError(f"GIF not found: {gif_path}")

        if self.movie:
            self.movie.stop()
            self.movie.deleteLater()

        self.movie = QMovie(str(gif_path))
        if not self.movie.isValid():
            raise ValueError(f"Not a valid animated GIF: {gif_path}")

        self.pet_label.setMovie(self.movie)
        self.apply_scale()
        self.movie.start()
        self.adjustSize()

    def apply_scale(self):
        if not self.movie:
            return

        original_size = self.movie.currentImage().size()
        if original_size.width() <= 0 or original_size.height() <= 0:
            # fallback before first frame is fully ready
            self.movie.start()
            self.movie.stop()
            original_size = self.movie.currentImage().size()

        if original_size.width() > 0 and original_size.height() > 0:
            scaled_w = max(32, int(original_size.width() * self.pet_scale))
            scaled_h = max(32, int(original_size.height() * self.pet_scale))
            self.movie.setScaledSize(original_size.scaled(
                scaled_w, scaled_h,
                Qt.KeepAspectRatio
            ))
            self.adjustSize()

    def show_random_joke(self):
        self.joke_label.setText(random.choice(JOKES))
        self.joke_label.show()
        self.adjustSize()
        self.hide_joke_timer.start(JOKE_VISIBLE_MS)

    def hide_joke(self):
        self.joke_label.hide()
        self.adjustSize()

    def choose_new_gif(self):
        file_path, _ = QFileDialog.getOpenFileName(
            self,
            "Choose a transparent GIF",
            str(Path.home()),
            "GIF Files (*.gif)"
        )
        if file_path:
            self.gif_path = Path(file_path)
            self.load_gif(self.gif_path)

    def bigger(self):
        self.pet_scale = min(4.0, self.pet_scale + 0.1)
        self.apply_scale()

    def smaller(self):
        self.pet_scale = max(0.2, self.pet_scale - 0.1)
        self.apply_scale()

    def reset_size(self):
        self.pet_scale = DEFAULT_SCALE
        self.apply_scale()

    def contextMenuEvent(self, event):
        menu = QMenu(self)

        tell_joke_action = QAction("Tell a joke now", self)
        tell_joke_action.triggered.connect(self.show_random_joke)
        menu.addAction(tell_joke_action)

        hide_joke_action = QAction("Hide joke", self)
        hide_joke_action.triggered.connect(self.hide_joke)
        menu.addAction(hide_joke_action)

        menu.addSeparator()

        choose_gif_action = QAction("Choose new GIF…", self)
        choose_gif_action.triggered.connect(self.choose_new_gif)
        menu.addAction(choose_gif_action)

        bigger_action = QAction("Make bigger", self)
        bigger_action.triggered.connect(self.bigger)
        menu.addAction(bigger_action)

        smaller_action = QAction("Make smaller", self)
        smaller_action.triggered.connect(self.smaller)
        menu.addAction(smaller_action)

        reset_action = QAction("Reset size", self)
        reset_action.triggered.connect(self.reset_size)
        menu.addAction(reset_action)

        menu.addSeparator()

        quit_action = QAction("Quit", self)
        quit_action.triggered.connect(QApplication.instance().quit)
        menu.addAction(quit_action)

        menu.exec(event.globalPos())

    def mousePressEvent(self, event):
        if event.button() == Qt.LeftButton:
            self.drag_offset = event.globalPosition().toPoint() - self.frameGeometry().topLeft()
            event.accept()

    def mouseMoveEvent(self, event):
        if event.buttons() & Qt.LeftButton:
            self.move(event.globalPosition().toPoint() - self.drag_offset)
            event.accept()


def resolve_start_gif() -> Path:
    if len(sys.argv) > 1:
        return Path(sys.argv[1]).expanduser().resolve()

    default = Path("pet.gif").resolve()
    if default.exists():
        return default

    app = QApplication.instance()
    if app is None:
        raise RuntimeError("QApplication must exist before picking a GIF.")

    file_path, _ = QFileDialog.getOpenFileName(
        None,
        "Choose a transparent GIF",
        str(Path.home()),
        "GIF Files (*.gif)"
    )
    if not file_path:
        raise SystemExit("No GIF selected.")
    return Path(file_path).resolve()


def main():
    app = QApplication(sys.argv)

    gif_path = resolve_start_gif()
    pet = DesktopPet(gif_path)
    pet.show()

    sys.exit(app.exec())


if __name__ == "__main__":
    main()