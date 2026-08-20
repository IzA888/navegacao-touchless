import math
import time
from typing import Any, List, Optional

from mediapipe.tasks.python import vision as mp_vision
from mediapipe.tasks import python as mp_tasks
import mediapipe as mp
from numpy.typing import NDArray

from domain.models import CategoryDto, GestureDto, GestureResultDto, Point3d
from interface.IGestureClassifier import BaseClassifier

class GestureClassifier(BaseClassifier):
    
    def _gesture_result_callback(self, 
                                    result: Any,  # GestureLandmarkerResult type
                                    output_image: mp.Image,
                                    timestamp_ms: int):
            """ Registro assíncrono de gestos reconhecidos pela webcam
    
            Args:
                result: Resultado de GestureLandmarkerResult contendo:
                    - handedness: List[List[Category]] - Classificação mão (esquerda/direita)
                    - hand_landmarks: List[List[NormalizedLandmark]] - Pontos normalizados [0,1]
                    - hand_world_landmarks: List[List[Landmark]] - Coordenadas 3D do mundo
                output_image (mp.Image): Imagem de saída processada
                timestamp_ms (int): Timestamp em milissegundos da captura
            """
            gestures = []
            
            if result:
                for i, hand_landmarks in enumerate(result.hand_landmarks):
                    
                    # mapeia landamrks normalizados
                    g_landmarks = [
                        Point3d(x=lm.x, y=lm.y, z=lm.z)
                        for lm in hand_landmarks
                    ]
                    
                    # mapeia gestos
                    gesture = [ 
                        CategoryDto(
                            name=g.category_name,
                            score=g.score,
                            index=g.index,
                            # display_name=g.display_name
                        )
                        for g in result.gestures[i]
                    ] if result.gestures and len(result.gestures) > i else []
                    
                    # mapeia lateralidade
                    cat_hadedness = result.handedness[i][0]
                    g_handedness = CategoryDto(
                        name=cat_hadedness.category_name,
                        score=cat_hadedness.score,
                        index=cat_hadedness.index,
                        # display_name=cat_hadedness.display_name
                    )
            
                    #mapeia world landmarks
                    # g_world_landmarks = []
                    # if result.world_landmarks and len(result.world_landmarks) > i:
                    #     g_world_landmarks = [
                    #         Point3d(x=wlm.x, y=wlm.y, z=wlm.z)
                    #         for wlm in result.world_landmarks[i]
                    #     ]
                    
                    gestures.append(
                        GestureDto(
                            gestures=gesture,
                            handedness=g_handedness,
                            landmarks=g_landmarks,
                            # world_landmarks=g_world_landmarks
                        )
                    )
            self._latest_result = GestureResultDto(hands_count=len(gestures), hands=gestures)
            print(f"Gestos reconhecidos: {len(gestures)}")
    
    def __init__(self):
        self._latest_result: GestureResultDto = GestureResultDto(hands_count=0, hands=[])
        self._candidate_gesture: Optional[GestureDto] = None
        self.current_gesture: Optional[GestureDto] = None
        self._candidate_count: int = 0
        self._required_stable_frames = 5
        self._last_timestamp_ms: int = 0
        
        base_options = mp_tasks.BaseOptions(model_asset_path="service/gesture_recognizer.task")
        mp_gesture_options = mp_vision.GestureRecognizerOptions(
            base_options = base_options,
            running_mode = mp_tasks.vision.RunningMode.LIVE_STREAM,
            num_hands = 2,
            result_callback = self._gesture_result_callback
        )
        self._recognizer = mp_vision.GestureRecognizer.create_from_options(mp_gesture_options)
        
    def _valid_time(self) -> int:
        current_ms = int(time.time() * 1000)

        
        if current_ms <= self._last_timestamp_ms:
            current_ms = self._last_timestamp_ms +1
            
        self._last_timestamp_ms = current_ms
        return current_ms
    
    def classify(self, hand: NDArray) -> None:
        mp_image = mp.Image(image_format=mp.ImageFormat.SRGB, data=hand)
        self._recognizer.recognize_async(mp_image, self._valid_time()) # tempo em milissegundos


    def get_latest_result(self) -> GestureResultDto:
        return self._latest_result
    
    def close(self) -> None:
        self._recognizer.close()
        
    def update(self, raw_gesture: GestureDto) -> bool:
        # gesto detectado, reseta contagem
        if raw_gesture != self._candidate_gesture:
            self._candidate_gesture = raw_gesture
            self._candidate_count = 1
            return False
        
        # mesmo candidato, incrementa
        self._candidate_count += 1
        
        # confirma se atingir frames estáveis
        if self._candidate_count >= self._required_stable_frames:
            if self.current_gesture != self._candidate_gesture:
                self.current_gesture = self._candidate_gesture
                return True
            
        return False