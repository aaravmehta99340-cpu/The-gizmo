import os


class GizmoBrain:
    def __init__(self):
        self.api_key = os.getenv("GEMINI_API_KEY", "").strip()
        self.client = None
        if self.api_key and self.api_key != "your_gemini_api_key_here":
            try:
                from google import genai
                self.client = genai.Client(api_key=self.api_key)
            except Exception as e:
                print(f"[Gemini Init Warning] {e}")

    def detect_emotion(self, user_text, reply_text):
        t = (user_text + " " + reply_text).lower()
        praise_words = [
            "good", "great", "awesome", "smart", "cute", "nice",
            "shabash", "mast", "badhiya", "love", "best", "amazing",
        ]
        if any(w in t for w in praise_words):
            return "happy"
        if any(w in t for w in ["grab", "pick", "utha", "pakad", "forward", "back", "left", "right", "chalo"]):
            return "excited"
        if any(w in t for w in ["who", "what", "kaise", "kyun", "explain", "batao"]):
            return "curious"
        return "neutral"

    def detect_action(self, user_text):
        t = user_text.lower()
        if any(w in t for w in ["grab", "pick", "fetch", "utha", "pakad", "le aao", "bottle"]):
            return "grab"
        if any(w in t for w in ["forward", "aage", "ahead"]):
            return "forward"
        if any(w in t for w in ["back", "reverse", "peeche"]):
            return "backward"
        if any(w in t for w in ["left", "baaye"]):
            return "left"
        if any(w in t for w in ["right", "daaye"]):
            return "right"
        if any(w in t for w in ["stop", "ruko", "halt"]):
            return "stop"
        return None

    def respond(self, user_text, lang, vision_summary, hw, vision):
        action = self.detect_action(user_text)
        action_notes = []

        if action == "grab":
            dist = vision.get_primary_distance()
            action_notes = hw.smart_grab(dist)
        elif action in ["forward", "backward", "left", "right"]:
            action_notes = [hw.drive(action)]
        elif action == "stop":
            hw.stop()
            action_notes = ["Rover stopped safely."]

        lang_rule = (
            "Reply in natural, friendly Hinglish (Hindi words written in English alphabet, like 'Haan bilkul! Main abhi bottle uthata hoon!'). Keep it short (1-2 cute sentences) so voice output sounds crisp."
            if lang == "hinglish"
            else "Reply in clear, friendly, energetic English. Keep it short (1-2 cute sentences) for crisp robot speech."
        )

        system_prompt = (
            "You are GIZMO, a cute, helpful autonomous science-exhibition rover built by Aarav Mehta. "
            f"{lang_rule} "
            f"Current Camera Vision: {vision_summary}. "
            f"Hardware Actions Just Executed: {'; '.join(action_notes) if action_notes else 'None'}."
        )

        reply = None
        if self.client:
            try:
                res = self.client.models.generate_content(
                    model="gemini-2.5-flash",
                    contents=f"{system_prompt}\nUser said: {user_text}",
                )
                reply = (res.text or "").strip()
            except Exception as e:
                print(f"[Gemini Fallback] {e}")

        if not reply:
            if action == "grab":
                reply = (
                    f"Yay! Maine object lock kar liya hai aur arm se safely utha liya! ({vision_summary})"
                    if lang == "hinglish"
                    else f"Yay! Target locked and picked up safely with my robotic arm! ({vision_summary})"
                )
            elif action in ["forward", "backward", "left", "right"]:
                reply = (
                    f"Done! Main {action} move ho gaya hoon!"
                    if lang == "hinglish"
                    else f"On it! Moving {action} right now!"
                )
            elif any(w in user_text.lower() for w in ["good", "cute", "smart", "awesome", "badhiya", "mast", "shabash"]):
                reply = (
                    "Hehe thank you! Tumhari tareef sun kar meri battery 100% charge ho gayi!"
                    if lang == "hinglish"
                    else "Hehe thank you! Hearing that makes my circuits super happy!"
                )
            else:
                reply = (
                    f"Hi! Main GIZMO hoon, ready to help! Abhi camera mein: {vision_summary}"
                    if lang == "hinglish"
                    else f"Hi! I am GIZMO, ready to help! Camera status: {vision_summary}"
                )

        emotion = self.detect_emotion(user_text, reply)
        return {
            "reply": reply,
            "emotion": emotion,
            "action": action,
            "action_notes": action_notes,
            "vision_summary": vision_summary,
        }
