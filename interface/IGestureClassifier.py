from abc import ABC, abstractmethod

from domain.models import HandDto, GestureResultDto


class BaseDetector(ABC):
    @abstractmethod
    def classify(self, hand:HandDto) -> GestureResultDto:
        """Identificar gestos com as mãos

        Args:
            hand (HandDto): Dados da mão identificada

        Returns:
            GestureResultDto: Resultado da classificação de gestos
        """
        pass