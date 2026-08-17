from app.config import settings
from app.providers.demo import DemoTextProvider, DemoImageProvider, DemoTranscriptionProvider
from app.providers.openai_provider import OpenAITextProvider, OpenAIImageProvider, OpenAITranscriptionProvider

def text_provider():
    if settings.text_provider == "openai":
        return OpenAITextProvider()
    return DemoTextProvider()

def image_provider():
    if settings.image_provider == "openai":
        return OpenAIImageProvider()
    return DemoImageProvider()

def transcription_provider():
    if settings.transcription_provider == "openai":
        return OpenAITranscriptionProvider()
    return DemoTranscriptionProvider()
