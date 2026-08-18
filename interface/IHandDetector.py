from abc import ABC, abstractmethod

from numpy.typing import NDArray
from domain.models import FrameResultDto


class BaseDetector(ABC):
    @abstractmethod
    def process_frame(self, rgb_frame: NDArray) -> None:
        """Envia o frame para ser processado

        Args:
            rgb_frame (NDArray): frame
        """
        pass
    
    @abstractmethod
    def get_latest_result(self) -> FrameResultDto:
        """Retorna os dados processados

        Returns:
            FrameResultDTO: DTO do frame processado
        """
        pass
    
    @abstractmethod
    def close(self) -> None:
        """Encerra o processamento do frame
        """
        pass