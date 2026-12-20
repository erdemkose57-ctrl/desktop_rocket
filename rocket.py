"erdm!"
import math
import sys
import random

from PyQt6.QtGui import QCursor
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
        self.spinmultiplier = 1.0
        self.debug = False
        self.x, self.y = 400.0, 300.0
        self.vx, self.vy = 0.0, 0.0
        self.speedmultiplier = 0.5
        self.angle = 0.0
        self.keys = set()
        self.move(int(self.x), int(self.y))

        self.timer = QTimer(self)
        self.timer.timeout.connect(self.tick)
        self.timer.start(16)
        self.thrusting = False
        self.tab_was_down = False
        self.z_was_down = False
    def keyPressEvent(self, event):
        if event.key() == Qt.Key.Key_Escape:
            QApplication.quit()
        self.keys.add(event.key())

    def keyReleaseEvent(self, event):
        if not event.isAutoRepeat():
            self.keys.discard(event.key())



    def focusOutEvent(self, event):
        self.keys.clear()

    def tick(self):
        rad = math.radians(self.angle)
        self.x += math.sin(rad) * 0.1
        self.y -= math.cos(rad) * 0.1
        self.move(int(self.x), int(self.y))
        self.update()
        if Qt.Key.Key_Left in self.keys:
            self.angle -= 4*self.spinmultiplier
        if Qt.Key.Key_Right in self.keys:
            self.angle += 4*self.spinmultiplier
        if Qt.Key.Key_Up in self.keys:        
            if Qt.Key.Key_Shift in self.keys:
                rad = math.radians(self.angle)
                self.vx += math.sin(rad) * self.speedmultiplier
                self.vy -= math.cos(rad) * self.speedmultiplier
                if self.speedmultiplier < 1.5:
                    self.speedmultiplier += 0.005
                if self.spinmultiplier < 2.0:
                    self.spinmultiplier += 0.001
            else:
                rad = math.radians(self.angle)
                self.vx += math.sin(rad) * 0.5
                self.vy -= math.cos(rad) * 0.5 
                self.speedmultiplier = 0.3
                self.spinmultiplier = 1.0




        tab_down = Qt.Key.Key_Tab in self.keys
        if tab_down and not self.tab_was_down:
            self.debug = not self.debug
        self.tab_was_down = tab_down
        self.thrusting = Qt.Key.Key_Up in self.keys
        self.vy += 0.2                        
        self.vx *= 0.97                       
        self.vy *= 0.99

        self.x += self.vx
        self.y += self.vy
        geo = self.screen().availableGeometry()
        pad = 60    #ekran ve roket arasi mesafe
        z_down = Qt.Key.Key_Z in self.keys
        self.z_was_down = z_down
        if z_down:
            QCursor.setPos(round((self.x+SIZE/2)+10), round(self.y+SIZE/2)-20)
        if self.x < geo.left() - pad:
            self.x = geo.left() - pad
            self.vx = -self.vx * 0.8
        if self.x > geo.right() - SIZE + pad:
            self.x = geo.right() - SIZE + pad
            self.vx = -self.vx * 0.8
        if self.y < geo.top() - pad:
            self.y = geo.top() - pad
            self.vy = -self.vy * 0.8    



        floor = self.screen().availableGeometry().height() - SIZE + 80
        if self.y > floor:
            self.y = floor
            if self.vy > 3:
                self.vy = -self.vy * 0.6    
                self.y -= 1 
            else:
                self.vy = 0 
            self.vx *= 0.95
            if self.y >= floor and abs(self.vx) < 1:
                self.angle *= 0.7
        self.move(int(self.x), int(self.y))
        self.update()
        if self.debug:
            print(self.angle)
            print(self.y)
            print(self.x)
            print(self.vx)
            print(self.vy)
            print("\n")
            print("\n")

    def paintEvent(self, event):
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        p.translate(SIZE / 2, SIZE / 2)
        p.rotate(self.angle)
        p.setPen(Qt.PenStyle.NoPen)
        p.setBrush(QColor("#ff0800"))
        if self.thrusting:
            length = random.randint(round(self.speedmultiplier * 50), round(self.speedmultiplier * 100))        # gitgel
            p.setBrush(QColor("#ff8a1f"))
            p.drawPolygon(QPolygonF([QPointF(-18, 40), QPointF(18, 40), QPointF(0, 40 + length)]))
        p.setBrush(QColor("#ff0800"))
        p.drawPolygon(QPolygonF([QPointF(0, -60), QPointF(30, 40), QPointF(-30, 40)]))

        

class Asteroid(QWidget):
    def __init__(self, radius=None):
        super().__init__()
        self.setWindowFlags(Qt.WindowType.FramelessWindowHint
                            | Qt.WindowType.WindowStaysOnTopHint
                            | Qt.WindowType.WindowTransparentForInput)
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)
        self.setAttribute(Qt.WidgetAttribute.WA_ShowWithoutActivating)

        self.radius = radius if radius else random.randint(30, 60)
        self.size = self.radius * 2 + 10       
        self.resize(self.size, self.size)


        geo = QApplication.primaryScreen().availableGeometry()
        self.x = random.uniform(geo.left(), geo.right() - self.size)
        self.y = random.uniform(geo.top(), geo.bottom() - self.size)


        self.vx = random.uniform(-3, 3)
        self.vy = random.uniform(-3, 3)
        self.angle = 0.0
        self.spin = random.uniform(-2, 2)

        self.points = []
        for i in range(10):
            a = math.radians(i * 36)                       # 10 derece
            r = random.uniform(0.7, 1.0) * self.radius     # bilmem
            self.points.append(QPointF(math.sin(a) * r, -math.cos(a) * r))

        self.move(int(self.x), int(self.y))
        self.timer = QTimer(self)
        self.timer.timeout.connect(self.tick)
        self.timer.start(16)

    def tick(self):
        self.x += self.vx
        self.y += self.vy
        self.angle += self.spin

        geo = self.screen().geometry()
        pad = 10    # noo
        if self.x < geo.left() - pad:
            self.x = geo.left() - pad
            self.vx = -self.vx
        if self.x > geo.right() - self.size + pad:
            self.x = geo.right() - self.size + pad
            self.vx = -self.vx
        if self.y < geo.top() - pad:
            self.y = geo.top() - pad
            self.vy = -self.vy
        if self.y > geo.bottom() - self.size + pad:
            self.y = geo.bottom() - self.size + pad
            self.vy = -self.vy

        self.move(int(self.x), int(self.y))
        self.update()
    def paintEvent(self, event):
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        p.translate(self.size / 2, self.size / 2)
        p.rotate(self.angle)
        p.setPen(QColor("#4a4f57"))
        p.setBrush(QColor("#8a8f98"))
        p.drawPolygon(QPolygonF(self.points))

if __name__ == "__main__":
     app = QApplication(sys.argv)
     rocket = Rocket()
     rocket.show()
     asteroids = [Asteroid() for _ in range(4)]   # must stay in a variable!
     for a in asteroids:
         a.show()
     sys.exit(app.exec())

