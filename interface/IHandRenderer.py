from abc import ABC, abstractmethod

from numpy.typing import NDArray

from domain.models import FrameResultDto
from service.GestureCommands import Gesture


class BaseRenderer(ABC):
    @abstractmethod
    def render_landmarks_on_image(self, rgb_image, result: FrameResultDto,
                                  current_gesture: Gesture | str = Gesture.vazio()) -> NDArray:
        """Desenha as conexões e articulações da mão

        Args:
            rgb_image (MatLike): imagem a ser analisada
            result (FrameResultDTO): resultado da detecção de pontos na imagem
            current_gesture (Gesture | str): gesto atualmente identificado,
                utilizado para orientar a renderização. Por padrão, considera-se
                que nenhum gesto foi detectado.
            
        Returns:
            NDArray: imagem com os traços e pontos analisados visíveis
        """
        pass