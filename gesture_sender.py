
import cv2
import mediapipe as mp
import socket

WSL_IP = "172.27.180.129"
PORT = 5005

sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)

mp_hands = mp.solutions.hands
mp_draw = mp.solutions.drawing_utils

hands = mp_hands.Hands(
    max_num_hands=1,
    model_complexity=0,
    min_detection_confidence=0.7,
    min_tracking_confidence=0.7
)

cap = cv2.VideoCapture(0, cv2.CAP_DSHOW)

cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)
candidate = None
stable_frames = 0
required_frames = 5

try:
    while True:
        success, frame = cap.read()

        if not success:
            break

        frame = cv2.flip(frame, 1)
        rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        results = hands.process(rgb)

        command = "STOP"

        if results.multi_hand_landmarks:
            for hand in results.multi_hand_landmarks:

                mp_draw.draw_landmarks(
                    frame,
                    hand,
                    mp_hands.HAND_CONNECTIONS
                )

                lm = hand.landmark

                fingers = [
                    lm[tip].y < lm[tip - 2].y
                    for tip in [8, 12, 16, 20]
                ]

                if fingers == [True, False, False, False]:
                    command = "RIGHT"

                elif fingers == [True, True, False, False]:
                    command = "LEFT"

                elif fingers == [True, True, True, True]:
                    command = "STOP"

                elif not any(fingers):
                    if lm[4].y < lm[2].y - 0.08:
                        command = "FORWARD"

                    elif lm[4].y > lm[2].y + 0.08:
                        command = "BACKWARD"

        raw_command = command

        if raw_command == candidate:
            stable_frames += 1
        else:
            candidate = raw_command
            stable_frames = 1

        if raw_command == "STOP":
            command = "STOP"
        elif stable_frames >= required_frames:
            command = raw_command
        else:
            command = "STOP"

        sock.sendto(command.encode(), (WSL_IP, PORT))
        color = (0, 0, 255) if command == "STOP" else (0, 255, 0)

        cv2.putText(
            frame, command, (20, 50),
            cv2.FONT_HERSHEY_SIMPLEX,
            1.2, color, 3
        )

        cv2.imshow("GestureFarm - Vision Control", frame)

        if cv2.waitKey(1) & 0xFF == ord("q"):
            break

finally:
    sock.sendto(b"STOP", (WSL_IP, PORT))
    hands.close()
    cap.release()
    cv2.destroyAllWindows()
    sock.close()
