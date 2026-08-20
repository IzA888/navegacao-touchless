import cv2
import numpy as np
from mediapipe.tasks.python import vision as mp_vision
from mediapipe.tasks.python.components.containers import NormalizedLandmark
from numpy.typing import NDArray

from interface.IHandRenderer import BaseRenderer
from domain.models import FrameResultDto
from service.GestureCommands import Gesture

class HandRenderer(BaseRenderer):
    
    MARGIN = 10 # pixels
    FONT_SIZE = 1
    FONT_THICKNESS = 1
    HANDEDNESS_TEXT_COLOR = (88, 205, 54) # vibrant green    

    def render_landmarks_on_image(self, rgb_image, result: FrameResultDto,
                                  current_gesture: Gesture | str = Gesture.vazio()) -> NDArray:
        annotated_image = np.copy(rgb_image)
        
        if result.hands_count == 0:
            return annotated_image
        
        if rgb_image is None:
            raise ValueError("Imagem não pode ser vazio")
        
        # Loop through the points
        for hand in result.hands:
            # Converter Point3d para NormalizedLandmark para compatibilidade com mediapipe drawing utils
            hand_landmarks = [
                NormalizedLandmark(x=lm.x, y=lm.y, z=lm.z)
                for lm in hand.landmarks
            ]
            handedness = hand.handedness
            
            # Draw
            mp_vision.drawing_utils.draw_landmarks(
                annotated_image,
                hand_landmarks,
                mp_vision.HandLandmarksConnections.HAND_CONNECTIONS,
                mp_vision.drawing_styles.get_default_hand_landmarks_style(),
                mp_vision.drawing_styles.get_default_hand_connections_style()
            )
            
            # Painel HUD
            overlay = annotated_image.copy()
            cv2.rectangle(overlay, (10, 10), (380, 85), (0,0,0), -1)
            cv2.addWeighted(overlay, 0.6, annotated_image, 0.4, 0, annotated_image) # transparencia
            
            # Gestos
            color = (0, 255, 0) if current_gesture != Gesture.vazio() else (200, 200, 200)
            cv2.putText(
                annotated_image, f"Gestos: {current_gesture}", (20, 38),
                cv2.FONT_HERSHEY_SIMPLEX, 0.7, color, 2, cv2.LINE_AA
            )
            # Commands
            # cv2.putText(
            #     annotated_image, f"Comando: {last_command}", (20, 68),
            #     cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 1, cv2.LINE_AA
            # )
            
            
            # top left corner for hand bound box
            height, width, _ = annotated_image.shape
            x_coords = [lm.x for lm in hand.landmarks]
            y_coords = [lm.y for lm in hand.landmarks]
            text_x = int(min(x_coords) * width) if x_coords else 0
            text_y = int(min(y_coords) * height) - self.MARGIN if y_coords else 0
            
            # draw handedness on image
            cv2.putText(annotated_image, f"{handedness.label}",
                        (text_x, text_y), cv2.FONT_HERSHEY_DUPLEX,
                        self.FONT_SIZE, self.HANDEDNESS_TEXT_COLOR, self.FONT_THICKNESS, cv2.LINE_AA)
        return annotated_image