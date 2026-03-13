import cv2
import numpy as np
import mediapipe as mp
import math
import time


class OnAirDraw:
    """
    ON AIR Draw  Conference Edition
    Final industrial-grade implementation
    """

    # ================= CONFIG =================
    WIDTH = 1280
    HEIGHT = 720
    TOOLBAR_HEIGHT = 80

    PINCH_THRESHOLD = 0.03
    UNDO_LIMIT = 10

    MIN_SPEED = 1
    MAX_SPEED = 40

    SIZE_CHANGE_COOLDOWN = 0.6  # seconds

    COLORS = [
        ("RED", (0, 0, 255)),
        ("GREEN", (0, 255, 0)),
        ("BLUE", (255, 0, 0)),
        ("YELLOW", (0, 255, 255)),
    ]

    def __init__(self):
        # Camera
        self.cap = cv2.VideoCapture(0)

        # MediaPipe
        self.mp_hands = mp.solutions.hands
        self.hands = self.mp_hands.Hands(
            max_num_hands=1,
            min_detection_confidence=0.7,
            min_tracking_confidence=0.7,
        )
        self.drawer = mp.solutions.drawing_utils

        # Canvas
        self.canvas = np.zeros((self.HEIGHT, self.WIDTH, 3), dtype=np.uint8)
        self.undo_stack = []

        # Drawing state
        self.prev_x = None
        self.prev_y = None
        self.prev_time = None

        # Modes
        self.selected_color = 0
        self.eraser_mode = False

        # Sizes
        self.brush_sizes = [8, 12, 18]
        self.eraser_sizes = [25, 40, 60]
        self.brush_index = 1
        self.eraser_index = 1

        # UI state
        self.last_size_change_time = 0.0
        self.size_display_alpha = 0.0
        self.size_display_target = 0.0

    # ================= UI HELPERS =================
    @staticmethod
    def rounded_rect(img, p1, p2, color, r=15):
        x1, y1 = p1
        x2, y2 = p2
        cv2.rectangle(img, (x1 + r, y1), (x2 - r, y2), color, -1)
        cv2.rectangle(img, (x1, y1 + r), (x2, y2 - r), color, -1)
        for cx, cy in [
            (x1 + r, y1 + r),
            (x2 - r, y1 + r),
            (x1 + r, y2 - r),
            (x2 - r, y2 - r),
        ]:
            cv2.circle(img, (cx, cy), r, color, -1)

    def can_change_size(self):
        now = time.time()
        if now - self.last_size_change_time > self.SIZE_CHANGE_COOLDOWN:
            self.last_size_change_time = now
            return True
        return False

    def draw_toolbar(self, frame):
        overlay = frame.copy()
        cv2.rectangle(
            overlay, (0, 0), (self.WIDTH, self.TOOLBAR_HEIGHT), (30, 30, 30), -1
        )
        frame[:] = cv2.addWeighted(overlay, 0.85, frame, 0.15, 0)

        x = 20
        y1, y2 = 15, 65
        w = 130

        # Colors
        for i, (name, bgr) in enumerate(self.COLORS):
            self.rounded_rect(frame, (x, y1), (x + w, y2), bgr)
            cv2.putText(frame, name, (x + 15, y1 + 35),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2)
            if i == self.selected_color and not self.eraser_mode:
                cv2.circle(frame, (x + w - 20, y1 + 25), 10, (255, 255, 255), 3)
            x += w + 10

        # Erase
        self.rounded_rect(frame, (x, y1), (x + w, y2), (50, 50, 50))
        cv2.putText(frame, "ERASE", (x + 25, y1 + 35),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2)
        if self.eraser_mode:
            cv2.circle(frame, (x + w - 20, y1 + 25), 10, (255, 255, 255), 3)

        # UNDO
        ux1 = x + w + 15
        ux2 = ux1 + 120
        self.rounded_rect(frame, (ux1, y1), (ux2, y2), (70, 70, 70))
        cv2.putText(frame, "UNDO", (ux1 + 30, y1 + 35),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2)

        # CLEAR
        cx1 = ux2 + 15
        cx2 = cx1 + 120
        self.rounded_rect(frame, (cx1, y1), (cx2, y2), (120, 60, 60))
        cv2.putText(frame, "CLEAR", (cx1 + 25, y1 + 35),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2)

        # BRUSH +
        bx1 = cx2 + 15
        bx2 = bx1 + 120
        self.rounded_rect(frame, (bx1, y1), (bx2, y2), (90, 90, 90))
        cv2.putText(frame, "BRUSH +", (bx1 + 15, y1 + 35),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2)

        # ERASE +
        ex1 = bx2 + 15
        ex2 = ex1 + 120
        self.rounded_rect(frame, (ex1, y1), (ex2, y2), (90, 90, 90))
        cv2.putText(frame, "ERASE +", (ex1 + 15, y1 + 35),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2)

    def draw_size_indicator(self, frame):
        self.size_display_alpha += (
            self.size_display_target - self.size_display_alpha
        ) * 0.15

        if self.size_display_alpha < 0.05:
            return

        overlay = frame.copy()
        h, w = frame.shape[:2]

        cv2.rectangle(
            overlay, (w - 380, h - 110), (w - 20, h - 40), (20, 20, 20), -1
        )

        text = f"BRUSH: {self.brush_sizes[self.brush_index]}   ERASER: {self.eraser_sizes[self.eraser_index]}"
        cv2.putText(
            overlay, text, (w - 360, h - 70),
            cv2.FONT_HERSHEY_SIMPLEX, 0.8, (255, 255, 255), 2
        )

        frame[:] = cv2.addWeighted(
            overlay, self.size_display_alpha, frame, 1 - self.size_display_alpha, 0
        )

        if self.size_display_alpha > 0.95:
            self.size_display_target = 0.0

    # ================= CORE =================
    @staticmethod
    def distance(p1, p2):
        return math.hypot(p1.x - p2.x, p1.y - p2.y)

    def dynamic_thickness(self, base, x, y):
        if self.prev_x is None or self.prev_time is None:
            self.prev_time = time.time()
            return base

        dt = max(time.time() - self.prev_time, 0.001)
        dist = math.hypot(x - self.prev_x, y - self.prev_y)
        speed = dist / dt

        speed = max(self.MIN_SPEED, min(speed, self.MAX_SPEED))
        factor = 1 - (speed / self.MAX_SPEED)

        self.prev_time = time.time()
        return max(1, int(base * (0.6 + factor)))

    # ================= MAIN LOOP =================
    def run(self):
        while True:
            ret, frame = self.cap.read()
            if not ret:
                break

            frame = cv2.flip(frame, 1)
            frame = cv2.resize(frame, (self.WIDTH, self.HEIGHT))
            rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)

            self.draw_toolbar(frame)
            results = self.hands.process(rgb)

            if results.multi_hand_landmarks:
                lm = results.multi_hand_landmarks[0].landmark

                index_up = lm[8].y < lm[6].y
                middle_up = lm[12].y < lm[10].y
                ring_up = lm[16].y < lm[14].y

                x = int(lm[8].x * self.WIDTH)
                y = int(lm[8].y * self.HEIGHT)

                # Laser
                if self.distance(lm[4], lm[8]) < self.PINCH_THRESHOLD:
                    cv2.circle(frame, (x, y), 12, (0, 0, 255), -1)
                    self.prev_x = self.prev_y = self.prev_time = None

                # Toolbar interaction
                elif index_up and middle_up and y < self.TOOLBAR_HEIGHT:
                    box = (x - 20) // 140

                    if 0 <= box < len(self.COLORS):
                        self.selected_color = box
                        self.eraser_mode = False
                    elif box == len(self.COLORS):
                        self.eraser_mode = True
                    elif box == len(self.COLORS) + 1 and self.undo_stack:
                        self.canvas = self.undo_stack.pop()
                    elif box == len(self.COLORS) + 2 and self.can_change_size():
                        self.undo_stack.append(self.canvas.copy())
                        self.canvas[:] = 0
                    elif box == len(self.COLORS) + 3 and self.can_change_size():
                        self.brush_index = (self.brush_index + 1) % len(self.brush_sizes)
                        self.size_display_target = 1.0
                    elif box == len(self.COLORS) + 4 and self.can_change_size():
                        self.eraser_index = (self.eraser_index + 1) % len(self.eraser_sizes)
                        self.size_display_target = 1.0

                    self.prev_x = self.prev_y = self.prev_time = None

                # Erase
                elif index_up and middle_up and ring_up:
                    if self.prev_x is None:
                        self.prev_x, self.prev_y = x, y
                        self.prev_time = time.time()

                    size = self.dynamic_thickness(self.eraser_sizes[self.eraser_index], x, y)
                    cv2.line(self.canvas, (self.prev_x, self.prev_y), (x, y),
                             (0, 0, 0), size)
                    self.prev_x, self.prev_y = x, y

                # Draw
                elif index_up and not middle_up:
                    if self.prev_x is None:
                        self.undo_stack.append(self.canvas.copy())
                        if len(self.undo_stack) > self.UNDO_LIMIT:
                            self.undo_stack.pop(0)
                        self.prev_x, self.prev_y = x, y
                        self.prev_time = time.time()

                    size = self.dynamic_thickness(self.brush_sizes[self.brush_index], x, y)
                    color = self.COLORS[self.selected_color][1]
                    cv2.line(self.canvas, (self.prev_x, self.prev_y), (x, y), color, size)
                    self.prev_x, self.prev_y = x, y

                else:
                    self.prev_x = self.prev_y = self.prev_time = None

                self.drawer.draw_landmarks(
                    frame, results.multi_hand_landmarks[0],
                    self.mp_hands.HAND_CONNECTIONS
                )

            self.draw_size_indicator(frame)

            output = cv2.addWeighted(frame, 1, self.canvas, 1, 0)
            cv2.imshow("ON AIR Drawq", output)

            if cv2.waitKey(1) & 0xFF == ord("q"):
                break

        self.cap.release()
        cv2.destroyAllWindows()


if __name__ == "__main__":
    OnAirDraw().run()