from abc import ABC, abstractmethod

from numpy.typing import NDArray

from domain.models import FrameResultDto


class BaseRenderer(ABC):
    @abstractmethod
    def render_landmarks_on_image(self, rgb_image, result: FrameResultDto) -> NDArray:
        """Desenha as conexões e articulações da mão

        Args:
            rgb_image (MatLike): imagem a ser analisada
            result (FrameResultDTO): resultado da detecção de pontos na imagem
            
        Returns:
            NDArray: imagem com os traços e pontos analisados visíveis
        """
        pass