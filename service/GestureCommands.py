import math
import time
from typing import List
import pyautogui as pg
from domain.models import GestureDto, Point3d
from interface.IGestureCommands import BaseCommands

class Gesture:
    @staticmethod
    def pinch(pontos: List[Point3d]):
        thumb_tip, index_tip = pontos[4], pontos[8]
        dist_pinch = math.hypot(thumb_tip.x -index_tip.x, thumb_tip.y - index_tip.y)
        if dist_pinch < 0.05:
            return "Pinch"
        
    @staticmethod
    def open_hand(pontos: List[Point3d]):
        thumb_tip, index_tip = pontos[4], pontos[8]
        middle_tip, ring_tip, pinky_tip = pontos[12], pontos[16], pontos[20]
        is_open = (
            # thumb_tip.y < pontos[3].y and
            index_tip.y < pontos[6].y and
            middle_tip.y < pontos[10].y and
            ring_tip.y < pontos[14].y and
            pinky_tip.y < pontos[18].y
        )
        if is_open:
            return "Open_Palm"
            
    @staticmethod
    def close_hand(pontos: List[Point3d]):
        thumb_tip, index_tip = pontos[4], pontos[8]
        middle_tip, ring_tip, pinky_tip = pontos[12], pontos[16], pontos[20]
        is_closed = (
            # thumb_tip.y > pontos[3].y and
            index_tip.y > pontos[6].y and
            middle_tip.y > pontos[10].y and
            ring_tip.y > pontos[14].y and
            pinky_tip.y > pontos[18].y
        )
        if is_closed:
            return "Closed_Fist"
    
    @staticmethod
    def point_up(pontos: List[Point3d]):
        thumb_tip, index_tip = pontos[4], pontos[8]
        middle_tip, ring_tip, pinky_tip = pontos[12], pontos[16], pontos[20]
        is_point = (
            # thumb_tip.y > pontos[3].y and
            middle_tip.y > pontos[10].y and
            ring_tip.y > pontos[14].y and
            pinky_tip.y > pontos[18].y
        )
        if is_point and index_tip.y < pontos[6].y:
            return "Pointing_Up"
        
    @staticmethod
    def point(pontos: List[Point3d]):
        thumb_tip, index_tip = pontos[4], pontos[8]
        middle_tip, ring_tip, pinky_tip = pontos[12], pontos[16], pontos[20]
        is_point = (
            # thumb_tip.y > pontos[3].y and
            middle_tip.y > pontos[10].y and
            ring_tip.y > pontos[14].y and
            pinky_tip.y > pontos[18].y
        )
        if is_point:
            return "Pointing"
    

class GestureCommands(BaseCommands):
    
    def __init__(self, cooldown_sec: float = 0.5) -> None:
        self.last_gesture: GestureDto | None
        self.last_exec_time: float = 0
        self.cooldown_sec: float = cooldown_sec
        
    def execute(self, gesture: GestureDto) -> None:
        current_time = time.time()
        
        # if gesture == self.last_gesture:
        #     return
        
        # evitar falsos positivos
        if (current_time - self.last_exec_time) < self.cooldown_sec:
            return
    
        self.last_gesture = gesture
        self.last_exec_time = current_time
        
        if Gesture.open_hand(gesture.landmarks) == "Open_Palm":
            print("Mão aberta - Aguardando comandos")
            pg.displayMousePosition
            
        if Gesture.pinch(gesture.landmarks):
            print("Pinça - Click no mouse")
            pg.displayMousePosition
            pg.click()
            
        if Gesture.close_hand(gesture.landmarks) == "Closed_Fist":
            print("Mão fechada - click duplo")
            pg.displayMousePosition
            pg.doubleClick()
            
        if Gesture.point_up(gesture.landmarks) == "Pointing_Up":
            print("Para cima - rolar a tela")
            pg.displayMousePosition
            pg.hscroll
            
        if Gesture.point(gesture.landmarks) == "Pointing":
            pg.displayMousePosition
            pg.center
            
    def limpar(self) -> None:
        self.last_gesture = None