import time
from typing import Any

from mediapipe.tasks import python as mp_tasks
from mediapipe.tasks.python import vision as mp_vision
from mediapipe.tasks.python.vision import HandLandmarkerResult
import mediapipe as mp
from numpy.typing import NDArray

from interface.IHandDetector import BaseDetector
from domain.models import FrameResultDto, HandDto, Point3d, HandednessDto

class HandDetector(BaseDetector):

    def _hands_result_callback(self, 
                                result: Any,  # HandLandmarkerResult type
                                output_image: mp.Image,
                                timestamp_ms: int):
        """ Registro assíncrono de mãos reconhecidas pela webcam

        Args:
            result: Resultado de HandLandmarkerResult contendo:
                - handedness: List[List[Category]] - Classificação mão (esquerda/direita)
                - hand_landmarks: List[List[NormalizedLandmark]] - Pontos normalizados [0,1]
            output_image (mp.Image): Imagem de saída processada
            timestamp_ms (int): Timestamp em milissegundos da captura
        """
        hands = []
        
        if result.hand_landmarks:
            for i, hand_landmarks in enumerate(result.hand_landmarks):
                handedness_data = result.handedness[i][0]  # Pega primeira categoria (mais provável)
                
                landmarks = [
                    Point3d(x=lm.x, y=lm.y, z=lm.z)
                    for lm in hand_landmarks
                ]
                
                hand = HandDto(
                    handedness=HandednessDto(
                        label=handedness_data.category_name,
                        score=handedness_data.score
                    ),
                    landmarks=landmarks
                )
                hands.append(hand)
        
        self._latest_result = FrameResultDto(hands_count=len(hands), hands=hands)
        print(f"Mãos reconhecidas: {len(hands)} mão(s)")

    def __init__(self):
        """Leitura de gestos com as mãos
        """
        self._latest_result: FrameResultDto = FrameResultDto(hands_count=0, hands=[])
        self._last_timestamp_ms: int = 0
        
        base_options = mp_tasks.BaseOptions(model_asset_path="service/hand_landmarker.task")
        mp_gesture_options = mp_vision.HandLandmarkerOptions(
            base_options = base_options,
            running_mode = mp_tasks.vision.RunningMode.LIVE_STREAM,
            num_hands = 2,
            result_callback = self._hands_result_callback
        )
        self._landmarker = mp_vision.HandLandmarker.create_from_options(mp_gesture_options)
        
    def _valid_time(self) -> int:
        current_ms = int(time.time() * 1000)
        
        if current_ms <= self._last_timestamp_ms:
            current_ms = self._last_timestamp_ms +1
            
        self._last_timestamp_ms = current_ms
        return current_ms
    
    def process_frame(self, rgb_frame: NDArray) -> None:
        mp_image = mp.Image(image_format=mp.ImageFormat.SRGB, data=rgb_frame)
        self._landmarker.detect_async(mp_image, self._valid_time()) # tempo em milissegundos
        
    def get_latest_result(self) -> FrameResultDto:
        return self._latest_result
    
    def close(self) -> None:
        self._landmarker.close()