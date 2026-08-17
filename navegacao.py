import time

import cv2
import mediapipe as mp

from hand_landmarker.helpers import landmarks_on_image, read_gestures


"""Inicialização de webcam e leitura de gestos para navegação"""

ip_url = "http://10.15.3.243:8080/video"
cap = cv2.VideoCapture(ip_url)

if not cap.isOpened():
    print("Não foi possível abrir a webcam")
    exit()

landmark = read_gestures()

while cap.isOpened():
    success, frame = cap.read()
    if not success:
        print("Algum problema")
        break 
    
    rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    mp_image = mp.Image(image_format=mp.ImageFormat.SRGB, data=rgb_frame)
    img = landmarks_on_image(rgb_frame, detection_results)
    detection_results = landmark.detect_async(mp_image, (int(time.time() * 1000))) # tempo em milissegundos

    cv2.imshow("Navegação por gestos.", cv2.cvtColor(img, cv2.COLOR_RGB2BGR))
    
    key = cv2.waitKey(1) & 0xFF
    if key == 27: # ESC
        break
    
cap.release()
cv2.destroyAllWindows()