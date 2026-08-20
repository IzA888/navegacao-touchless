import math
from typing import List
from pydantic import BaseModel, Field

class Point3d(BaseModel):
    x: float
    y: float
    z: float
    
class HandednessDto(BaseModel):
    label: str
    score: float = Field(ge=0.0, le=1.0)
    
class HandDto(BaseModel):
    handedness: HandednessDto
    landmarks: List[Point3d]
    
class FrameResultDto(BaseModel):
    hands_count: int
    hands: List[HandDto]
    
class CategoryDto(BaseModel):
    name: str
    score: float = Field(ge=0.0, le=1.0)
    index: int = Field(default=-1)
    # display_name: str = Field(default="")
    
class GestureDto(BaseModel):
    gestures: List[CategoryDto]
    handedness: CategoryDto
    landmarks: List[Point3d]
    # world_landmarks: List[Point3d]
    
class GestureResultDto(BaseModel):
    hands_count: int
    hands: List[GestureDto]
    

class Gesture:
    
    @staticmethod
    def vazio():
        return "Nenhum"
    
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
            index_tip.y > pontos[6].y and
            middle_tip.y > pontos[10].y and
            ring_tip.y > pontos[14].y and
            pinky_tip.y > pontos[18].y
        )
        if is_open:
            return "Open_Palm"
            
    @staticmethod
    def close_hand(pontos: List[Point3d]):
        thumb_tip, index_tip = pontos[4], pontos[8]
        middle_tip, ring_tip, pinky_tip = pontos[12], pontos[16], pontos[20]
        is_closed = (
            # thumb_tip.y > pontos[3].y and
            index_tip.y < pontos[6].y and
            middle_tip.y < pontos[10].y and
            ring_tip.y < pontos[14].y and
            pinky_tip.y < pontos[18].y
        )
        if is_closed:
            return "Closed_Fist"
        
    @staticmethod
    def point(pontos: List[Point3d]):
        if Gesture.point_direction(pontos) is not None:
            return "Pointing"

    @staticmethod
    def point_direction(pontos: List[Point3d]):
        index_mcp, index_tip = pontos[5], pontos[8]
        other_fingers_folded = (
            pontos[12].y < pontos[10].y
            and pontos[16].y < pontos[14].y
            and pontos[20].y < pontos[18].y
        )
        if not other_fingers_folded:
            return None

        delta_x = index_tip.x - index_mcp.x
        delta_y = index_tip.y - index_mcp.y
        if abs(delta_x) >= abs(delta_y):
            return "Pointing_Right" if delta_x > 0 else "Pointing_Left"
        return "Pointing_Down" if delta_y > 0 else "Pointing_Up"
    
    @staticmethod
    def point_up(pontos: List[Point3d]):
        if Gesture.point_direction(pontos) == "Pointing_Up":
            return "Pointing_Up"
        
    
    @staticmethod
    def point_down(pontos: List[Point3d]):
        if Gesture.point_direction(pontos) == "Pointing_Down":
            return "Pointing_Down"

    @staticmethod
    def point_left(pontos: List[Point3d]):
        if Gesture.point_direction(pontos) == "Pointing_Left":
            return "Pointing_Left"

    @staticmethod
    def point_right(pontos: List[Point3d]):
        if Gesture.point_direction(pontos) == "Pointing_Right":
            return "Pointing_Right"