from PySide6.QtCore import Qt, QPoint
from PySide6.QtGui import QPainter, QPen, QColor, QPalette, QIcon, QPixmap, QBrush, QPolygon
from shapes import Shape

def create_icon(shape_name):
    pixmap = QPixmap(32, 32)
    pixmap.fill(QColor("#343333"))

    painter = QPainter(pixmap)
    Shape.registry[shape_name].draw_icon(painter)

    painter.end()

    return QIcon(pixmap)