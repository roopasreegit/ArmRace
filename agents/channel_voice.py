"""
Voice channel agent.

Two steps: (1) LLM drafts a short, spoken-style Hinglish script, (2) gTTS
converts it to an audio file. gTTS needs internet access (it calls Google's
translate-TTS endpoint) — this WILL fail in a locked-down sandbox with no
general internet egress, so this agent must be real-call-tested on your own
machine, same as Email/SMS.

Script is written primarily in Hindi (Devanagari) since gTTS pronounces
Hindi text far more naturally with lang='hi' than it does romanized
Hinglish typed in Latin script — a real product would consider a dedicated
Hinglish TTS model, but for a 3-day build this is a reasonable, honest
scope cut worth stating explicitly.
"""

import os
import uuid
from gtts import gTTS

from llm_client import chat
from models.schemas import RecoveryCase, DraftedMessage, Channel

SYSTEM_PROMPT = """You write short spoken scripts (in Hindi, Devanagari script) for an
automated voice call recovering a failed subscription payment. Keep it under 40 words,
warm and conversational (like a helpful phone call, not a robot). Mention the amount in
rupees and that they can pay via the link that will be shared by SMS after the call.
Output ONLY the Hindi script, nothing else."""

AUDIO_DIR = "generated_audio"
os.makedirs(AUDIO_DIR, exist_ok=True)


def draft_voice(case: RecoveryCase, payment_link: str = "[PAYMENT_LINK]") -> DraftedMessage:
    user_prompt = (
        f"Payment of INR {case.amount_due:.2f} failed. "
        f"Reason: {case.failure_reason.value.replace('_', ' ')}. "
        f"Attempt #{case.contact_count + 1} of 3."
    )
    script = chat(SYSTEM_PROMPT, user_prompt, max_tokens=150, temperature=0.7)

    audio_filename = f"{case.case_id}_{uuid.uuid4().hex[:6]}.mp3"
    audio_path = os.path.join(AUDIO_DIR, audio_filename)

    tts = gTTS(text=script, lang="hi")
    tts.save(audio_path)

    return DraftedMessage(
        case_id=case.case_id,
        channel=Channel.VOICE,
        content=script,
        audio_path=audio_path,
    )
