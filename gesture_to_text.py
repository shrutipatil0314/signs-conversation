import cv2
import mediapipe as mp

mp_hands = mp.solutions.hands
hands = mp_hands.Hands()
mp_draw = mp.solutions.drawing_utils

cap = cv2.VideoCapture(0)

def finger_is_open(lm, tip_id, pip_id):
    return lm[tip_id].y < lm[pip_id].y

while True:
    success, img = cap.read()
    if not success:
        break

    img_rgb = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
    results = hands.process(img_rgb)

    text = ""

    if results.multi_hand_landmarks:
        for handLms in results.multi_hand_landmarks:
            mp_draw.draw_landmarks(img, handLms, mp_hands.HAND_CONNECTIONS)
            lm = handLms.landmark

            # Check fingers
            thumb_open = lm[4].x < lm[3].x   # crude left-hand check
            index_open = finger_is_open(lm, 8, 6)
            middle_open = finger_is_open(lm, 12, 10)
            ring_open = finger_is_open(lm, 16, 14)
            pinky_open = finger_is_open(lm, 20, 18)

            # Gesture rules
            if index_open and middle_open and ring_open and pinky_open and thumb_open:
                text = "Hello 👋"   # all fingers open
            elif thumb_open and not index_open and not middle_open and not ring_open and not pinky_open:
                text = "Yes 👍"     # only thumb open
            elif not thumb_open and not index_open and not middle_open and not ring_open and not pinky_open:
                text = "No ❌"      # fist
            elif index_open and middle_open and not ring_open and not pinky_open:
                text = "Peace ✌️"  # index + middle open
            elif pinky_open and thumb_open and not index_open and not middle_open and not ring_open:
                text = "Love 🤟"    # ILY sign
            elif index_open and not middle_open and not ring_open and not pinky_open:
                text = "Point 👉"   # index only
            elif palm_facing := (lm[0].z < lm[9].z):
                text = "Stop ✋"    # palm facing camera

    if text:
        cv2.putText(img, text, (20, 50),
                    cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)

    cv2.imshow("Gesture to Text", img)

    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

cap.release()
cv2.destroyAllWindows()

