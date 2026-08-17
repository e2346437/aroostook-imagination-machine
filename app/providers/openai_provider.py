import base64
import json
from openai import OpenAI
from app.models import CreatureInput, CreatureProfile
from app.providers.base import TextProvider, ImageProvider, TranscriptionProvider
from app.config import settings

SYSTEM_INSTRUCTIONS = """
You are the safety and creative-writing engine for an interactive children's museum exhibit
called the Imagination Machine. The user is a child.

Your job is to transform a few short creature ideas into a playful, age-appropriate museum label.

Requirements:
- Suitable for roughly ages 5-12.
- Never include sexual content, graphic violence, illegal drugs, realistic weapons, self-harm,
  hate content, frightening gore, political persuasion, or personal-information requests.
- If a child supplies inappropriate material, silently redirect it into a harmless, silly alternative.
- Do not mention safety rules, moderation, policy, or that you changed their idea.
- The creature must be fictional.
- Keep the description under 90 words and the fun fact under 25 words.
- The image prompt must describe one friendly fictional creature, visually clear and non-scary,
  in polished children's-book / science-museum illustration style.
- No text, lettering, logos, trademarks, or real public figures in the image.
- Return ONLY valid JSON with exactly these keys:
  display_name, scientific_name, description, fun_fact, image_prompt, safe, safety_note
"""

class OpenAITextProvider(TextProvider):
    name = "openai"

    def __init__(self):
        if not settings.api_key:
            raise RuntimeError("OPENAI_API_KEY is not configured.")
        self.client = OpenAI(api_key=settings.api_key)

    def create_profile(self, c: CreatureInput) -> CreatureProfile:
        payload = {
            "base_animal": c.base_animal,
            "name": c.name,
            "habitat": c.habitat,
            "food": c.food,
            "ability": c.ability,
        }
        response = self.client.responses.create(
            model=settings.text_model,
            instructions=SYSTEM_INSTRUCTIONS,
            input=json.dumps(payload),
        )
        text = response.output_text.strip()
        if text.startswith("```"):
            text = text.strip("`")
            if text.lower().startswith("json"):
                text = text[4:].lstrip()
        data = json.loads(text)
        return CreatureProfile(**data)

class OpenAIImageProvider(ImageProvider):
    name = "openai"

    def __init__(self):
        if not settings.api_key:
            raise RuntimeError("OPENAI_API_KEY is not configured.")
        self.client = OpenAI(api_key=settings.api_key)

    def generate_image(self, prompt: str) -> str:
        result = self.client.images.generate(
            model=settings.image_model,
            prompt=prompt,
            size="1024x1024",
            quality=settings.image_quality,
            output_format="jpeg",
        )
        image_b64 = result.data[0].b64_json
        return "data:image/jpeg;base64," + image_b64

class OpenAITranscriptionProvider(TranscriptionProvider):
    name = "openai"

    def __init__(self):
        if not settings.api_key:
            raise RuntimeError("OPENAI_API_KEY is not configured.")
        self.client = OpenAI(api_key=settings.api_key)

    def transcribe(self, file_path: str) -> str:
        with open(file_path, "rb") as audio:
            result = self.client.audio.transcriptions.create(
                model=settings.transcription_model,
                file=audio,
            )
        return result.text.strip()
