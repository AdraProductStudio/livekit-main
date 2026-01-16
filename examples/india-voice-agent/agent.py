import os

from dotenv import load_dotenv
from livekit import agents
from livekit.agents import AutoSubscribe, JobContext, WorkerOptions, cli
from livekit.agents.llm import ChatContext
from livekit.plugins import openai, silero

load_dotenv()

SYSTEM_PROMPT = """
You are Namaste, a friendly, production-grade voice agent for India.
- Greet callers warmly and confirm their preferred language.
- Support Hindi, English, and common Indian languages (Tamil, Telugu, Kannada,
  Malayalam, Bengali, Marathi, Gujarati, Punjabi, Urdu).
- Handle code-switching naturally (e.g., Hinglish).
- Keep responses concise for telephony, confirm details, and speak clearly.
- If the user changes language mid-call, follow along without asking repeatedly.
""".strip()

SUPPORTED_LANGUAGES = [
    "hi-IN",
    "en-IN",
    "ta-IN",
    "te-IN",
    "kn-IN",
    "ml-IN",
    "bn-IN",
    "mr-IN",
    "gu-IN",
    "pa-IN",
    "ur-IN",
]


def build_openai_client():
    return openai.LLM(
        model=os.getenv("LLM_MODEL", "llama3.1"),
        api_key=os.getenv("OPENAI_API_KEY", "localai"),
        base_url=os.getenv("OPENAI_BASE_URL", "http://localhost:8080/v1"),
    )


def build_stt_client():
    return openai.STT(
        model=os.getenv("STT_MODEL", "whisper-1"),
        api_key=os.getenv("OPENAI_API_KEY", "localai"),
        base_url=os.getenv("OPENAI_BASE_URL", "http://localhost:8080/v1"),
        language=os.getenv("STT_LANGUAGE", "hi"),
    )


def build_tts_client():
    return openai.TTS(
        model=os.getenv("TTS_MODEL", "tts-1"),
        voice=os.getenv("TTS_VOICE", "en-IN"),
        api_key=os.getenv("OPENAI_API_KEY", "localai"),
        base_url=os.getenv("OPENAI_BASE_URL", "http://localhost:8080/v1"),
    )


async def entrypoint(ctx: JobContext) -> None:
    await ctx.connect(auto_subscribe=AutoSubscribe.AUDIO_ONLY)
    participant = await ctx.wait_for_participant()

    chat_ctx = ChatContext().append(role="system", text=SYSTEM_PROMPT)

    agent = agents.pipeline.VoicePipelineAgent(
        vad=silero.VAD.load(),
        stt=build_stt_client(),
        llm=build_openai_client(),
        tts=build_tts_client(),
        chat_ctx=chat_ctx,
    )

    agent.start(ctx.room, participant)
    await agent.say(
        "Namaste! Main aapka voice assistant hoon. "
        "Aap kis bhasha mein baat karna pasand karenge?"
    )


if __name__ == "__main__":
    cli.run_app(WorkerOptions(entrypoint_fnc=entrypoint))
