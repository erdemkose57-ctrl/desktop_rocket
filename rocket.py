
import math
import sys

from PyQt6.QtCore import QPointF, Qt, QTimer
from PyQt6.QtGui import QColor, QPainter, QPolygonF
from PyQt6.QtWidgets import QApplication, QWidget

SIZE = 240


class Rocket(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowFlags(Qt.WindowType.FramelessWindowHint
                            | Qt.WindowType.WindowStaysOnTopHint)
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)
        self.resize(SIZE, SIZE)
        rad=1
        self.debug = False
        self.x, self.y = 400.0, 300.0
        self.vx, self.vy = 0.0, 0.0
        self.angle = 0.0
        self.keys = set()
        self.move(int(self.x), int(self.y))
        self.speed = 0
        self.timer = QTimer(self)
        self.timer.timeout.connect(self.tick)
        self.timer.start(16)

    def keyPressEvent(self, event):
        if event.key() == Qt.Key.Key_Escape:
            self.close()
        self.keys.add(event.key())

    def keyReleaseEvent(self, event):
        if not event.isAutoRepeat():
            self.keys.discard(event.key())



    def focusOutEvent(self, event):
        self.keys.clear()

    def tick(self):
        rad = math.radians(self.angle)
        self.x += math.sin(rad) * self.speed * 0.1
        self.y -= math.cos(rad) * self.speed * 0.1
        self.move(int(self.x), int(self.y))
        self.update()
        if Qt.Key.Key_Left in self.keys:
            self.angle -= 4
        if Qt.Key.Key_Right in self.keys:
            self.angle += 4
        if Qt.Key.Key_Up in self.keys:        
            rad = math.radians(self.angle)
            self.vx += math.sin(rad) * 0.5
            self.vy -= math.cos(rad) * 0.5
            tab_down = Qt.Key.Key_Tab in self.keys
            if tab_down and not self.tab_was_down:
                    self.debug = not self.debug
            self.tab_was_down = tab_down

        self.vy += 0.2                        
        self.vx *= 0.98                       
        self.vy *= 0.98

        self.x += self.vx
        self.y += self.vy

        floor = self.screen().availableGeometry().height() - SIZE + 80
        if self.y > floor:                    
            self.y = floor
            self.vx *= 0.95
            self.vy = 0
            self.angle *=0.7

        self.move(int(self.x), int(self.y))
        self.update()
        if self.debug:
            print(self.angle)
            print(self.y)
            print(self.x)
            print("\n")
            print("\n")

    def paintEvent(self, event):
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        p.translate(SIZE / 2, SIZE / 2)
        p.rotate(self.angle)
        p.setPen(Qt.PenStyle.NoPen)
        p.setBrush(QColor("#ff0800"))

        p.drawPolygon(QPolygonF([QPointF(0, -60), QPointF(30, 40), QPointF(-30, 40)]))


if __name__ == "__main__":
    app = QApplication(sys.argv)
    rocket = Rocket()
    rocket.show()
    sys.exit(app.exec())
