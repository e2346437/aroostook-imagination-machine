from abc import ABC, abstractmethod
from app.models import CreatureInput, CreatureProfile

class TextProvider(ABC):
    name = "base"

    @abstractmethod
    def create_profile(self, creature: CreatureInput) -> CreatureProfile:
        raise NotImplementedError

class ImageProvider(ABC):
    name = "base"

    @abstractmethod
    def generate_image(self, prompt: str) -> str:
        '''Return a data URL suitable for an <img> src.'''
        raise NotImplementedError

class TranscriptionProvider(ABC):
    name = "base"

    @abstractmethod
    def transcribe(self, file_path: str) -> str:
        raise NotImplementedError
