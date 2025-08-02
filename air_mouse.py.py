import tkinter as tk
import itertools
import threading
import cv2
import mediapipe as mp
import pyautogui
import time
import numpy as np

# ------------------- Gesture Controller Logic -------------------
def gesture_controller():
    pyautogui.FAILSAFE = False
    screen_w, screen_h = pyautogui.size()

    mp_hands = mp.solutions.hands
    hands = mp_hands.Hands(max_num_hands=1, min_detection_confidence=0.8)
    mp_draw = mp.solutions.drawing_utils
    finger_tips = [4, 8, 12, 16, 20]

    cap = cv2.VideoCapture(0)
    cooldown = 1.0
    last_action_time = 0

    def count_fingers(hand_landmarks):
        lm = hand_landmarks.landmark
        fingers = []
        fingers.append(1 if lm[finger_tips[0]].x < lm[finger_tips[0] - 1].x else 0)
        for i in range(1, 5):
            fingers.append(1 if lm[finger_tips[i]].y < lm[finger_tips[i] - 2].y else 0)
        return fingers

    print("[INFO] Gesture control started. Press Q to quit.")

    while True:
        ret, frame = cap.read()
        if not ret:
            break

        frame = cv2.flip(frame, 1)
        rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        result = hands.process(rgb)
        current_time = time.time()

        if result.multi_hand_landmarks:
            for hand_landmarks in result.multi_hand_landmarks:
                mp_draw.draw_landmarks(frame, hand_landmarks, mp_hands.HAND_CONNECTIONS)
                fingers = count_fingers(hand_landmarks)
                total = fingers.count(1)
                index_tip = hand_landmarks.landmark[8]
                x = int(index_tip.x * screen_w)
                y = int(index_tip.y * screen_h)
                x = np.clip(x, 0, screen_w - 1)
                y = np.clip(y, 0, screen_h - 1)

                if fingers == [0, 1, 0, 0, 0]:
                    pyautogui.moveTo(x, y, duration=0)
                    cv2.putText(frame, "Mouse Move", (10, 40), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 255), 2)

                elif fingers == [0, 1, 1, 0, 0] and current_time - last_action_time > cooldown:
                    pyautogui.click()
                    last_action_time = current_time
                    cv2.putText(frame, "Mouse Click", (10, 40), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)

                elif fingers == [0, 1, 1, 1, 0] and current_time - last_action_time > cooldown:
                    pyautogui.press("left")
                    last_action_time = current_time
                    cv2.putText(frame, "Rewind", (10, 40), cv2.FONT_HERSHEY_SIMPLEX, 1, (255, 165, 0), 2)

                elif fingers == [0, 1, 1, 1, 1] and current_time - last_action_time > cooldown:
                    pyautogui.press("right")
                    last_action_time = current_time
                    cv2.putText(frame, "Fast Forward", (10, 40), cv2.FONT_HERSHEY_SIMPLEX, 1, (255, 0, 255), 2)

                elif fingers == [1, 1, 1, 1, 1] and current_time - last_action_time > cooldown:
                    pyautogui.hotkey("win", "tab")
                    last_action_time = current_time
                    cv2.putText(frame, "Tab Switch", (10, 40), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 128, 255), 2)

                cv2.putText(frame, f"Fingers: {total}", (10, 80), cv2.FONT_HERSHEY_SIMPLEX, 1, (200, 200, 200), 2)

        cv2.imshow("Gesture Controller", frame)
        if cv2.waitKey(1) & 0xFF == ord("q"):
            break

    cap.release()
    cv2.destroyAllWindows()

# ---------------- Splash + Instruction ----------------
def show_intro_splash_then_instructions():
    splash = tk.Tk()
    splash.configure(bg="#1e1e1e")
    splash.attributes("-fullscreen", True)
    splash.attributes("-alpha", 0.0)

    label = tk.Label(splash, text="Hand Gesture Mouse Controller", bg="#1e1e1e", fg="#00ffcc", font=("Segoe UI", 36, "bold"))
    label.pack(pady=50)
    caption = tk.Label(splash, text="Start your day with a smile", bg="#1e1e1e", fg="white", font=("Segoe UI", 24, "italic"))
    caption.pack()
    author = tk.Label(splash, text="By VarunThej Parimi", bg="#1e1e1e", fg="#aaaaaa", font=("Segoe UI", 20))
    author.pack(pady=50)

    loading_var = tk.StringVar(value="Starting up")
    loading_label = tk.Label(splash, textvariable=loading_var, bg="#1e1e1e", fg="white", font=("Segoe UI", 20))
    loading_label.pack()

    def fade_in(step=0):
        alpha = step / 20
        splash.attributes("-alpha", alpha)
        if step < 20:
            splash.after(50, fade_in, step + 1)
    fade_in()

    dots = itertools.cycle([".", "..", "...", "...."])
    def update_loading():
        loading_var.set("Starting up" + next(dots))
        splash.after(500, update_loading)
    update_loading()

    def go_to_instructions():
        splash.destroy()
        show_gesture_instructions()
    splash.after(4000, go_to_instructions)
    splash.mainloop()

def show_gesture_instructions():
    instruct = tk.Tk()
    instruct.title("Gesture Instructions")
    instruct.configure(bg="#121212")
    instruct.attributes("-fullscreen", True)

    title = tk.Label(instruct, text="Gesture Controls", font=("Segoe UI", 36, "bold"), fg="#00ffcc", bg="#121212")
    title.pack(pady=40)

    center_frame = tk.Frame(instruct, bg="#121212")
    center_frame.pack()

    gestures = [
        ("1 finger (index)", "Move Mouse"),
        ("2 fingers", "Click"),
        ("3 fingers", "Rewind [←]"),
        ("4 fingers", "Fast-forward [→]"),
        ("5 fingers (open palm)", "Show Windows Tabs [Win + Tab]"),
    ]
    for gesture, action in gestures:
        row = tk.Frame(center_frame, bg="#121212")
        row.pack(fill="x", pady=10, padx=100)
        tk.Label(row, text=gesture, font=("Segoe UI", 22), fg="white", bg="#121212", anchor="w", width=30).pack(side="left")
        tk.Label(row, text=action, font=("Segoe UI", 22, "bold"), fg="#00ffcc", bg="#121212", anchor="w").pack(side="left")

    footer = tk.Label(instruct, text="Click anywhere to continue...", font=("Segoe UI", 18, "italic"), fg="#aaaaaa", bg="#121212")
    footer.pack(pady=60)

    def on_click(event):
        instruct.destroy()
        # Now launch gesture controller
        gesture_controller()

    instruct.bind("<Button-1>", on_click)
    instruct.mainloop()

# -------------- MAIN ----------------
if __name__ == "__main__":
    show_intro_splash_then_instructions()
