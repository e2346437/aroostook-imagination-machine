import html
import urllib.parse
from app.models import CreatureInput, CreatureProfile
from app.providers.base import TextProvider, ImageProvider, TranscriptionProvider

class DemoTextProvider(TextProvider):
    name = "demo"

    def create_profile(self, c: CreatureInput) -> CreatureProfile:
        display_name = c.name.strip().title()
        scientific = display_name.replace(" ", "") + " fantasticus"
        description = (
            f"The {display_name} is a friendly imaginary creature found in {c.habitat}. "
            f"It is famous for eating {c.food} and for its remarkable ability to {c.ability}. "
            "Museum scientists are still trying to figure out how it became so wonderfully strange."
        )
        fun_fact = f"Fun fact: no two {display_name}s have exactly the same imagination spots."
        image_prompt = (
            f"A cheerful children's museum illustration of an imaginary creature named {display_name}. "
            f"Base inspiration: {c.base_animal}. Habitat: {c.habitat}. Favorite food: {c.food}. "
            f"Special ability: {c.ability}. Friendly, whimsical, colorful, non-scary, children's book art, "
            "single creature, simple scenic background, no text, no logos."
        )
        return CreatureProfile(
            display_name=display_name,
            scientific_name=scientific,
            description=description,
            fun_fact=fun_fact,
            image_prompt=image_prompt,
        )

class DemoImageProvider(ImageProvider):
    name = "demo"

    def generate_image(self, prompt: str) -> str:
        # SVG placeholder intentionally generated locally so demo mode works offline.
        safe = html.escape(prompt[:150])
        svg = f"""
        <svg xmlns="http://www.w3.org/2000/svg" width="1024" height="1024">
          <defs>
            <linearGradient id="g" x1="0" x2="1" y1="0" y2="1">
              <stop offset="0%" stop-color="#9be7ff"/>
              <stop offset="100%" stop-color="#ffe29a"/>
            </linearGradient>
          </defs>
          <rect width="1024" height="1024" fill="url(#g)"/>
          <circle cx="512" cy="410" r="225" fill="#805ad5" opacity=".92"/>
          <circle cx="425" cy="360" r="32" fill="white"/>
          <circle cx="599" cy="360" r="32" fill="white"/>
          <circle cx="425" cy="360" r="13" fill="#222"/>
          <circle cx="599" cy="360" r="13" fill="#222"/>
          <path d="M420 480 Q512 570 604 480" fill="none" stroke="white" stroke-width="20" stroke-linecap="round"/>
          <path d="M350 220 Q285 120 215 200 M674 220 Q739 120 809 200" fill="none" stroke="#805ad5" stroke-width="40" stroke-linecap="round"/>
          <text x="512" y="760" text-anchor="middle" font-family="Arial" font-size="50" font-weight="bold" fill="#222">
            DEMO CREATURE
          </text>
          <text x="512" y="825" text-anchor="middle" font-family="Arial" font-size="28" fill="#333">
            OpenAI image generation is off
          </text>
        </svg>
        """
        return "data:image/svg+xml;charset=utf-8," + urllib.parse.quote(svg)

class DemoTranscriptionProvider(TranscriptionProvider):
    name = "demo"

    def transcribe(self, file_path: str) -> str:
        return "Demo microphone input"
