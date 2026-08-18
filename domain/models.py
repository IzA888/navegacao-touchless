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