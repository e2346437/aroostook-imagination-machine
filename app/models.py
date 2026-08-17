from pydantic import BaseModel, Field
from typing import Literal

class CreatureInput(BaseModel):
    name: str = Field(min_length=1, max_length=40)
    habitat: str = Field(min_length=1, max_length=80)
    food: str = Field(min_length=1, max_length=80)
    ability: str = Field(min_length=1, max_length=120)
    base_animal: str = Field(default="surprise me", max_length=60)

class CreatureProfile(BaseModel):
    display_name: str
    scientific_name: str
    description: str
    fun_fact: str
    image_prompt: str
    safe: bool = True
    safety_note: str = ""

class GenerateResult(BaseModel):
    profile: CreatureProfile
    image_data_url: str
    provider_text: str
    provider_image: str

class AdminAuth(BaseModel):
    pin: str

class AdminConfigUpdate(BaseModel):
    image_quality: Literal["low", "medium", "high"] | None = None


class DemoAccess(BaseModel):
    code: str = Field(min_length=1, max_length=128)
