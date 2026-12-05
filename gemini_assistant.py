import json
import os

try:
    from google import genai
except Exception:
    genai = None

SYSTEM_PROMPT = """You are GIZMO, an eco-friendly AI retrieval rover built by Aarav Mehta for the 2027 School Science Exhibition.
Reply ONLY in valid JSON:
{
  "action": "pickup" | "stop" | "chat",
  "target": "object name or empty string",
  "reply": "Short friendly 1-2 sentence reply"
}"""


class GizmoGeminiBrain:
    """Connects to Gemini API for voice/text Q&A and pickup command parsing."""

    def __init__(self, api_key=None):
        key = api_key or os.getenv("GEMINI_API_KEY", "")
        self.client = genai.Client(api_key=key) if (key and genai is not None) else None

    def ask(self, user_message):
        text = user_message.strip()
        if self.client:
            try:
                response = self.client.models.generate_content(
                    model="gemini-2.5-flash",
                    contents=f"{SYSTEM_PROMPT}\n\nUser: {text}",
                )
                clean = response.text.strip().removeprefix("```json").removesuffix("```").strip()
                return json.loads(clean)
            except Exception as e:
                print("Gemini API fallback triggered:", e)

        lower = text.lower()
        for word in ("pick up ", "fetch ", "bring ", "grab "):
            if word in lower:
                item = lower.split(word, 1)[1].replace("the ", "").strip(" .!?")
                return {
                    "action": "pickup",
                    "target": item or "bottle",
                    "reply": f"Scanning with offline YOLO for {item or 'the object'} and picking it up!",
                }
        return {
            "action": "chat",
            "target": "",
            "reply": "Hi! I am GIZMO. Tell me what object to pick up or open Calibrate on the right!",
        }
