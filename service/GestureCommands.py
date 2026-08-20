import time
import pyautogui as pg
from domain.models import Gesture, GestureDto, Point3d
from interface.IGestureCommands import BaseCommands
    

class GestureCommands(BaseCommands):
    
    def __init__(self, cooldown_sec: float = 0.5) -> None:
        self.last_gesture: GestureDto | None
        self.last_exec_time: float = 0
        self.cooldown_sec: float = cooldown_sec
        self.screen_w, self.screen_h = pg.size()
        self.margin: float = 0.15
        self.smoothing: float = 0.3
        
        #prosição no centro da tela
        self._prev_x: float = self.screen_w / 2
        self._prev_y: float = self.screen_h / 2
        
    def _move_cursor(self, index_tip: Point3d) -> None:
        # normalizar
        norm_x = (index_tip.x - self.margin) / (1.0 - 2 * self.margin)
        norm_y = (index_tip.y - self.margin) / (1.0 - 2 * self.margin)
        
        norm_x = max(0.0, min(1.0,norm_x))
        norm_y = max(0.0, min(1.0,norm_y))
        
        #mapear monitor
        target_x = norm_x * self.screen_w
        target_y = norm_y * self.screen_h
        
        # filtro de suavização
        smooth_x = self._prev_x + (target_x - self._prev_x) * self.smoothing
        smooth_y = self._prev_y + (target_y - self._prev_y) * self.smoothing
        
        self._prev_x, self._prev_y = smooth_x, smooth_y
        
        pg.moveTo(int(smooth_x), int(smooth_y))

        
    def execute(self, gesture: GestureDto) -> str:
        current_time = time.time()
        
        # if gesture == self.last_gesture:
        #     return
        
        # evitar falsos positivos
        if (current_time - self.last_exec_time) < self.cooldown_sec:
            return ""
    
        self.last_gesture = gesture
        self.last_exec_time = current_time
        
        if Gesture.open_hand(gesture.landmarks) == "Open_Palm":
            return "Mão aberta - Aguardando comandos"  
        elif Gesture.pinch(gesture.landmarks):
            pg.click()
            return "Pinça - Click no mouse"
        elif Gesture.close_hand(gesture.landmarks) == "Closed_Fist":
            pg.rightClick()
            return "Mão fechada - click direito"
        elif Gesture.point_up(gesture.landmarks) == "Pointing_Up":
            pg.scroll(300)
            return "Para cima - rolar a tela"
        elif Gesture.point_down(gesture.landmarks) == "Pointing_Down":
            pg.scroll(-300)
            return "Para baixo - rolar a tela"
        elif Gesture.point(gesture.landmarks) == "Pointing":
            self._move_cursor(gesture.landmarks[0])
            return "Apontando"

        return ""
            
    def limpar(self) -> None:
        self.last_gesture = None
        
    