from abc import ABC, abstractmethod

from domain.models import GestureDto


class BaseCommands(ABC):
    @abstractmethod
    def execute(self, gesture: GestureDto) -> None:
        """Excução de comandos com gestos na mão

        Args:
            gesture (GestureDto): gesto para ser configurado
        """
        pass

    def limpar(self) -> None:
        """Libera memória para próximos gestos
        """