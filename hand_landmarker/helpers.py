from typing import List

import cv2
import numpy as np
from mediapipe.tasks import python as mp_tasks
from mediapipe.tasks.python import vision as mp_vision
from mediapipe.tasks.python.vision import HandLandmarkerResult
from mediapipe.tasks.python.components.containers import (
    Category,
    NormalizedLandmark,
    Landmark
)
import mediapipe as mp
from numpy.typing import NDArray

class HandLandmarkerResult:
    handedness: List[List[Category]]
    hand_landmarks: List[List[NormalizedLandmark]]
    hand_world_landmarks: List[List[Landmark]]

def gesture_result_callback(result: HandLandmarkerResult, 
                            output_image: mp.Image,
                            timestamp_ms: int):
    """ Registro de gestos reconhecidos pela webcam

    Args:
        result (HandLandmarkerResult): Resultado do reconhecimento de gestos
        output_image (mp.Image): Imagem de saída
        timestamp_ms (int): Timestamp em milissegundos
    """
    print("Gestos reconhecidos: ".format(result))

def read_gestures():
    """Leitura de gestos com as mãos

    Returns:
        HandLandmarkerResult: Resultado da detecção de pontos na imagem
    """
    base_options = mp_tasks.BaseOptions(model_asset_path="hand_landmarker/hand_landmarker.task")
    mp_gesture_options = mp_vision.HandLandmarkerOptions(
        base_options = base_options,
        running_mode = mp_tasks.vision.RunningMode.LIVE_STREAM,
        num_hands = 2,
        result_callback = gesture_result_callback
    ) 
    landmarker = mp_vision.HandLandmarker.create_from_options(mp_gesture_options)
    return landmarker
    
MARGIN = 10 # pixels
FONT_SIZE = 1
FONT_THICKNESS = 1
HANDEDNESS_TEXT_COLOR = (88, 205, 54) # vibrant green    

def landmarks_on_image(rgb_image, result) -> NDArray:
    """Visualização de landmarks na imagem

    Args:
        rgb_image (MatLike): imagem a ser analisada
        result (HandLandmarkerResult): resultado da detecção de pontos na imagem
        
    Returns:
        NDArray: imagem com os traços e pontos analisados visíveis
    """
    hand_landmarks_list = result.hand_landmarks
    handedness_list = result.handedness
    annoteated_image = np.copy(rgb_image)
    
    if rgb_image is None:
        raise ValueError("Imagem não pode ser vazio")
    
    # Loop through the points
    for i in range(len(hand_landmarks_list)):
        hand_landmarks = hand_landmarks_list[i]
        handedness = handedness_list[i]
        
        # Draw
        mp_vision.drawing_utils.draw_landmarks(
            annoteated_image,
            hand_landmarks,
            mp_vision.HandLandmarksConnections.HANDS_CONNECTION,
            mp_vision.drawing_styles.get_default_hand_landmarks_style(),
            mp_vision.drawing_styles.get_default_hand_connections_style()
        )
        
        # top left corner for hand bound box
        height, width, _ = annoteated_image.shape
        x_coords = [landmark.x for landmark in hand_landmarks]
        y_coords = [landmark.y for landmark in hand_landmarks]
        text_x = int(min(x_coords) * width)
        text_y = int(min(y_coords) * height) - MARGIN
        
        # draw handedness on image
        cv2.putText(annoteated_image, f"{handedness[0].category_name}",
                     (text_x, text_y), cv2.FONT_HERSHEY_DUPLEX,
                     FONT_SIZE, HANDEDNESS_TEXT_COLOR, FONT_THICKNESS, cv2.LINE_AA)
        
        return annoteated_image