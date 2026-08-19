from abc import ABC, abstractmethod
from typing import Any

from numpy.typing import NDArray

from domain.models import GestureResultDto


class BaseClassifier(ABC):
    @abstractmethod
    def classify(self, hand: NDArray) -> None:
        """Identificar gestos com as mãos

        Args:
            hand (HandDto): Dados da mão identificada

        Returns:
            GestureResultDto: Resultado da classificação de gestos
        """
        pass
    
    @abstractmethod
    def get_latest_result(self) -> GestureResultDto:
        """Retorna os dados processados

        Returns:
            GestureResultDto: Resultado mais recente da classificação
        """
        pass
    
    @abstractmethod
    def close(self) -> None:
        """Encerra o processamento do frame
        """
        pass