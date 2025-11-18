"""
M5Avatar for PySide6
Converted from C++ m5avatar library
"""

import sys
import math
import random
from typing import Optional
from PySide6.QtWidgets import QApplication, QWidget
from PySide6.QtCore import QTimer, Qt, QRectF, QPointF
from PySide6.QtGui import QPainter, QColor, QPen, QBrush, QPainterPath
from enum import Enum


class Expression(Enum):
    """表情の種類"""
    Happy = 0
    Angry = 1
    Sad = 2
    Doubt = 3
    Sleepy = 4
    Neutral = 5


class BoundingRect:
    """描画範囲を表すクラス"""
    def __init__(self, top: int = 0, left: int = 0, width: int = 0, height: int = 0):
        self.top = top
        self.left = left
        self.width = width
        self.height = height
    
    def get_top(self) -> int:
        return self.top
    
    def get_left(self) -> int:
        return self.left
    
    def get_right(self) -> int:
        return self.left + self.width
    
    def get_bottom(self) -> int:
        return self.top + self.height
    
    def get_center_x(self) -> int:
        return self.left + self.width // 2
    
    def get_center_y(self) -> int:
        return self.top + self.height // 2
    
    def get_width(self) -> int:
        return self.width
    
    def get_height(self) -> int:
        return self.height
    
    def set_position(self, top: int, left: int):
        self.top = top
        self.left = left
    
    def set_size(self, width: int, height: int):
        self.width = width
        self.height = height


class Gaze:
    """視線を表すクラス"""
    def __init__(self, vertical: float = 0.0, horizontal: float = 0.0):
        self.v = vertical
        self.h = horizontal
    
    def get_vertical(self) -> float:
        return self.v
    
    def get_horizontal(self) -> float:
        return self.h


class ColorPalette:
    """カラーパレット"""
    def __init__(self):
        self.colors = {
            "primary": QColor(255, 255, 255),
            "secondary": QColor(0, 0, 0),
            "background": QColor(0, 0, 0),
            "balloon_f": QColor(0, 0, 0),
            "balloon_b": QColor(255, 255, 255)
        }
    
    def get(self, key: str) -> QColor:
        return self.colors.get(key, QColor(0, 0, 0))
    
    def set(self, key: str, color: QColor):
        self.colors[key] = color


class DrawContext:
    """描画コンテキスト"""
    def __init__(self, expression: Expression, breath: float, 
                 palette: ColorPalette, right_gaze: Gaze, right_eye_open: float,
                 left_gaze: Gaze, left_eye_open: float, mouth_open: float):
        self.expression = expression
        self.breath = breath
        self.palette = palette
        self.right_gaze = right_gaze
        self.right_eye_open = right_eye_open
        self.left_gaze = left_gaze
        self.left_eye_open = left_eye_open
        self.mouth_open = mouth_open
        self.rotation = 0.0
        self.scale = 1.0
    
    def get_expression(self) -> Expression:
        return self.expression
    
    def get_breath(self) -> float:
        return self.breath
    
    def get_right_gaze(self) -> Gaze:
        return self.right_gaze
    
    def get_right_eye_open_ratio(self) -> float:
        return self.right_eye_open
    
    def get_left_gaze(self) -> Gaze:
        return self.left_gaze
    
    def get_left_eye_open_ratio(self) -> float:
        return self.left_eye_open
    
    def get_mouth_open_ratio(self) -> float:
        return self.mouth_open
    
    def get_color_palette(self) -> ColorPalette:
        return self.palette
    
    def get_scale(self) -> float:
        return self.scale
    
    def get_rotation(self) -> float:
        return self.rotation


class Drawable:
    """描画可能オブジェクトの基底クラス"""
    def draw(self, painter: QPainter, rect: BoundingRect, ctx: DrawContext):
        pass


class Eye(Drawable):
    """目を描画するクラス"""
    def __init__(self, radius: int = 8, is_left: bool = False):
        self.r = radius
        self.is_left = is_left
    
    def draw(self, painter: QPainter, rect: BoundingRect, ctx: DrawContext):
        exp = ctx.get_expression()
        cx = rect.get_center_x()
        cy = rect.get_center_y()
        
        gaze = ctx.get_left_gaze() if self.is_left else ctx.get_right_gaze()
        open_ratio = ctx.get_left_eye_open_ratio() if self.is_left else ctx.get_right_eye_open_ratio()
        
        offset_x = gaze.get_horizontal() * 3
        offset_y = gaze.get_vertical() * 3
        
        primary_color = ctx.get_color_palette().get("primary")
        bg_color = ctx.get_color_palette().get("background")
        
        painter.setPen(Qt.NoPen)
        painter.setBrush(QBrush(primary_color))
        
        if open_ratio > 0:
            # 目を開いている
            painter.drawEllipse(QPointF(cx + offset_x, cy + offset_y), self.r, self.r)
            
            # 表情に応じた目の形状
            if exp == Expression.Angry or exp == Expression.Sad:
                painter.setBrush(QBrush(bg_color))
                x0 = cx + offset_x - self.r
                y0 = cy + offset_y - self.r
                x1 = x0 + self.r * 2
                y1 = y0
                x2 = x0 if (self.is_left != (exp == Expression.Sad)) else x1
                y2 = y0 + self.r
                
                path = QPainterPath()
                path.moveTo(x0, y0)
                path.lineTo(x1, y1)
                path.lineTo(x2, y2)
                path.closeSubpath()
                painter.drawPath(path)
            
            elif exp == Expression.Happy or exp == Expression.Sleepy:
                painter.setBrush(QBrush(bg_color))
                x0 = cx + offset_x - self.r
                y0 = cy + offset_y - self.r
                if exp == Expression.Happy:
                    y0 += self.r
                    painter.drawEllipse(QPointF(cx + offset_x, cy + offset_y), 
                                      self.r / 1.5, self.r / 1.5)
                painter.drawRect(x0, y0, self.r * 2 + 4, self.r + 2)
        else:
            # 目を閉じている
            x1 = cx - self.r + offset_x
            y1 = cy - 2 + offset_y
            w = self.r * 2
            h = 4
            painter.drawRect(x1, y1, w, h)


class Eyebrow(Drawable):
    """眉を描画するクラス"""
    def __init__(self, width: int = 32, height: int = 2, is_left: bool = False):
        self.width = width
        self.height = height
        self.is_left = is_left
    
    def draw(self, painter: QPainter, rect: BoundingRect, ctx: DrawContext):
        if self.width == 0 or self.height == 0:
            return
        
        exp = ctx.get_expression()
        cx = rect.get_left()
        cy = rect.get_top()
        primary_color = ctx.get_color_palette().get("primary")
        
        painter.setPen(Qt.NoPen)
        painter.setBrush(QBrush(primary_color))
        
        if exp == Expression.Angry or exp == Expression.Sad:
            a = -1 if (self.is_left ^ (exp == Expression.Sad)) else 1
            dx = a * 3
            dy = a * 5
            
            x1 = cx - self.width // 2
            x2 = x1 - dx
            x4 = cx + self.width // 2
            x3 = x4 + dx
            y1 = cy - self.height // 2 - dy
            y2 = cy + self.height // 2 - dy
            y3 = cy - self.height // 2 + dy
            y4 = cy + self.height // 2 + dy
            
            path = QPainterPath()
            path.moveTo(x1, y1)
            path.lineTo(x2, y2)
            path.lineTo(x3, y3)
            path.closeSubpath()
            painter.drawPath(path)
            
            path = QPainterPath()
            path.moveTo(x2, y2)
            path.lineTo(x3, y3)
            path.lineTo(x4, y4)
            path.closeSubpath()
            painter.drawPath(path)
        else:
            x1 = cx - self.width // 2
            y1 = cy - self.height // 2
            if exp == Expression.Happy:
                y1 -= 5
            painter.drawRect(x1, y1, self.width, self.height)


class Mouth(Drawable):
    """口を描画するクラス"""
    def __init__(self, min_width: int = 50, max_width: int = 90, 
                 min_height: int = 4, max_height: int = 60):
        self.min_width = min_width
        self.max_width = max_width
        self.min_height = min_height
        self.max_height = max_height
    
    def draw(self, painter: QPainter, rect: BoundingRect, ctx: DrawContext):
        primary_color = ctx.get_color_palette().get("primary")
        breath = min(1.0, ctx.get_breath())
        open_ratio = ctx.get_mouth_open_ratio()
        
        h = self.min_height + (self.max_height - self.min_height) * open_ratio
        w = self.min_width + (self.max_width - self.min_width) * (1 - open_ratio)
        x = rect.get_left() - w // 2
        y = rect.get_top() - h // 2 + breath * 2
        
        painter.setPen(Qt.NoPen)
        painter.setBrush(QBrush(primary_color))
        painter.drawRect(int(x), int(y), int(w), int(h))


class Face:
    """顔を描画するクラス"""
    def __init__(self):
        self.mouth = Mouth(50, 90, 4, 60)
        self.mouth_pos = BoundingRect(148, 163, 0, 0)
        
        self.eye_r = Eye(8, False)
        self.eye_r_pos = BoundingRect(93, 90, 0, 0)
        
        self.eye_l = Eye(8, True)
        self.eye_l_pos = BoundingRect(96, 230, 0, 0)
        
        self.eyebrow_r = Eyebrow(32, 2, False)
        self.eyebrow_r_pos = BoundingRect(67, 96, 0, 0)
        
        self.eyebrow_l = Eyebrow(32, 2, True)
        self.eyebrow_l_pos = BoundingRect(72, 230, 0, 0)
        
        self.bounding_rect = BoundingRect(0, 0, 320, 240)
    
    def get_bounding_rect(self) -> BoundingRect:
        return self.bounding_rect
    
    def draw(self, painter: QPainter, ctx: DrawContext):
        breath = min(1.0, ctx.get_breath())
        
        # 口を描画
        rect = BoundingRect(
            self.mouth_pos.get_top() + int(breath * 3),
            self.mouth_pos.get_left(),
            self.mouth_pos.get_width(),
            self.mouth_pos.get_height()
        )
        self.mouth.draw(painter, rect, ctx)
        
        # 右目を描画
        rect = BoundingRect(
            self.eye_r_pos.get_top() + int(breath * 3),
            self.eye_r_pos.get_left(),
            self.eye_r_pos.get_width(),
            self.eye_r_pos.get_height()
        )
        self.eye_r.draw(painter, rect, ctx)
        
        # 左目を描画
        rect = BoundingRect(
            self.eye_l_pos.get_top() + int(breath * 3),
            self.eye_l_pos.get_left(),
            self.eye_l_pos.get_width(),
            self.eye_l_pos.get_height()
        )
        self.eye_l.draw(painter, rect, ctx)
        
        # 右眉を描画
        rect = BoundingRect(
            self.eyebrow_r_pos.get_top() + int(breath * 3),
            self.eyebrow_r_pos.get_left(),
            self.eyebrow_r_pos.get_width(),
            self.eyebrow_r_pos.get_height()
        )
        self.eyebrow_r.draw(painter, rect, ctx)
        
        # 左眉を描画
        rect = BoundingRect(
            self.eyebrow_l_pos.get_top() + int(breath * 3),
            self.eyebrow_l_pos.get_left(),
            self.eyebrow_l_pos.get_width(),
            self.eyebrow_l_pos.get_height()
        )
        self.eyebrow_l.draw(painter, rect, ctx)


class Avatar:
    """アバターのメインクラス"""
    def __init__(self, face: Optional[Face] = None):
        self.face = face if face else Face()
        self.expression = Expression.Neutral
        self.breath = 0.0
        
        self.left_eye_open_ratio = 1.0
        self.left_gaze_v = 0.0
        self.left_gaze_h = 0.0
        
        self.right_eye_open_ratio = 1.0
        self.right_gaze_v = 0.0
        self.right_gaze_h = 0.0
        
        self.is_auto_blink = True
        self.mouth_open_ratio = 0.0
        
        self.rotation = 0.0
        self.scale = 1.0
        self.palette = ColorPalette()
    
    def get_face(self) -> Face:
        return self.face
    
    def set_expression(self, expression: Expression):
        self.expression = expression
    
    def get_expression(self) -> Expression:
        return self.expression
    
    def set_breath(self, breath: float):
        self.breath = breath
    
    def get_breath(self) -> float:
        return self.breath
    
    def set_right_gaze(self, vertical: float, horizontal: float):
        self.right_gaze_v = vertical
        self.right_gaze_h = horizontal
    
    def set_left_gaze(self, vertical: float, horizontal: float):
        self.left_gaze_v = vertical
        self.left_gaze_h = horizontal
    
    def set_eye_open_ratio(self, ratio: float):
        self.set_right_eye_open_ratio(ratio)
        self.set_left_eye_open_ratio(ratio)
    
    def set_left_eye_open_ratio(self, ratio: float):
        self.left_eye_open_ratio = ratio
    
    def get_left_eye_open_ratio(self) -> float:
        return self.left_eye_open_ratio
    
    def set_right_eye_open_ratio(self, ratio: float):
        self.right_eye_open_ratio = ratio
    
    def get_right_eye_open_ratio(self) -> float:
        return self.right_eye_open_ratio
    
    def set_mouth_open_ratio(self, ratio: float):
        self.mouth_open_ratio = ratio
    
    def set_scale(self, scale: float):
        self.scale = scale
    
    def set_position(self, top: int, left: int):
        self.face.get_bounding_rect().set_position(top, left)
    
    def set_color_palette(self, palette: ColorPalette):
        self.palette = palette
    
    def get_color_palette(self) -> ColorPalette:
        return self.palette
    
    def draw(self, painter: QPainter):
        right_gaze = Gaze(self.right_gaze_v, self.right_gaze_h)
        left_gaze = Gaze(self.left_gaze_v, self.left_gaze_h)
        
        ctx = DrawContext(
            self.expression,
            self.breath,
            self.palette,
            right_gaze,
            self.right_eye_open_ratio,
            left_gaze,
            self.left_eye_open_ratio,
            self.mouth_open_ratio
        )
        
        ctx.scale = self.scale
        ctx.rotation = self.rotation
        
        self.face.draw(painter, ctx)


class AvatarWidget(QWidget):
    """アバターを表示するウィジェット"""
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setMinimumSize(320, 240)
        self.avatar = Avatar()
        
        # アニメーション用のタイマー
        self.facial_timer = QTimer(self)
        self.facial_timer.timeout.connect(self.update_facial)
        self.facial_timer.start(33)  # 約30fps
        
        # 瞬き用の変数
        self.saccade_interval = 1000
        self.blink_interval = 1000
        self.last_saccade_time = 0
        self.last_blink_time = 0
        self.eye_open = True
        self.breath_count = 0
        
        # 背景色を設定
        self.setAutoFillBackground(True)
        palette = self.palette()
        palette.setColor(self.backgroundRole(), Qt.black)
        self.setPalette(palette)
    
    def update_facial(self):
        """顔のアニメーションを更新"""
        import time
        current_time = int(time.time() * 1000)
        
        # サッカード（視線移動）
        if current_time - self.last_saccade_time > self.saccade_interval:
            vertical = random.random() * 2 - 1
            horizontal = random.random() * 2 - 1
            self.avatar.set_right_gaze(vertical, horizontal)
            self.avatar.set_left_gaze(vertical, horizontal)
            self.saccade_interval = 500 + random.randint(0, 19) * 100
            self.last_saccade_time = current_time
        
        # 瞬き
        if current_time - self.last_blink_time > self.blink_interval:
            if self.eye_open:
                self.avatar.set_eye_open_ratio(1.0)
                self.blink_interval = 2500 + random.randint(0, 19) * 100
            else:
                self.avatar.set_eye_open_ratio(0.0)
                self.blink_interval = 300 + random.randint(0, 19) * 10
            self.eye_open = not self.eye_open
            self.last_blink_time = current_time
        
        # 呼吸
        self.breath_count = (self.breath_count + 1) % 100
        breath = math.sin(self.breath_count * 2 * math.pi / 100.0)
        self.avatar.set_breath(breath)
        
        self.update()
    
    def paintEvent(self, event):
        """描画イベント"""
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)
        
        # スケーリングを適用
        r = self.avatar.get_face().get_bounding_rect()
        scale_w = self.width() / r.get_width()
        scale_h = self.height() / r.get_height()
        scale = min(scale_w, scale_h)
        
        painter.translate(self.width() / 2, self.height() / 2)
        painter.scale(scale, scale)
        painter.translate(-r.get_width() / 2, -r.get_height() / 2)
        
        self.avatar.draw(painter)
    
    def set_expression(self, expression: Expression):
        """表情を設定"""
        self.avatar.set_expression(expression)
        self.update()


def main():
    app = QApplication(sys.argv)
    
    widget = AvatarWidget()
    widget.setWindowTitle("M5Avatar - PySide6")
    widget.resize(640, 480)
    widget.show()
    
    # 表情を変更するテスト用タイマー
    def change_expression():
        expressions = list(Expression)
        expr = random.choice(expressions)
        widget.set_expression(expr)
    
    expr_timer = QTimer()
    expr_timer.timeout.connect(change_expression)
    expr_timer.start(5000)  # 5秒ごとに表情変更
    
    sys.exit(app.exec())


if __name__ == "__main__":
    main()