# India-ready Voice Agent (Telephony + LocalAI)

This example shows a **LiveKit voice agent** that speaks and understands Indian
languages and can be connected to Indian telephony via **LiveKit SIP**. It uses
**open-source models** through **LocalAI** (OpenAI-compatible API) so you can run
locally or in your own infra.

## What you get

- Multilingual prompt tuned for India (Hindi, English, and major regional languages).
- Works with **LocalAI** for open-source LLM + Whisper STT + TTS voices.
- Compatible with **LiveKit SIP** to connect phone calls from Indian providers
  (Exotel, Knowlarity, Airtel IQ, Twilio India, etc.).

## Prerequisites

- LiveKit server running (from this repo).
- LiveKit SIP service (https://github.com/livekit/sip).
- Python 3.10+.
- LocalAI for open-source LLM/STT/TTS (https://github.com/mudler/LocalAI).

## 1) Run LiveKit server

From the repo root:

```bash
./bootstrap.sh
./bin/livekit-server --config config-sample.yaml
```

> **Tip:** Replace `config-sample.yaml` with your own config containing API keys.

## 2) Run LocalAI (open-source models)

LocalAI can serve open-source models through an OpenAI-compatible API. Example
Docker command:

```bash
docker run --rm -p 8080:8080 \
  -e MODELS_PATH=/models \
  -v $(pwd)/models:/models \
  localai/localai:latest
```

Configure LocalAI with:
- **LLM**: e.g. `llama3.1` or `mistral`.
- **STT**: Whisper model (e.g. `whisper-base` or `whisper-small`).
- **TTS**: Piper voice (e.g. `en_IN-amy` or `hi_IN-prakash`).

Follow LocalAI docs for model config files and weights.

## 3) Configure environment

Create `.env` in this folder:

```bash
LIVEKIT_URL=ws://localhost:7880
LIVEKIT_API_KEY=devkey
LIVEKIT_API_SECRET=secret

# LocalAI (OpenAI-compatible) endpoint
OPENAI_BASE_URL=http://localhost:8080/v1
OPENAI_API_KEY=localai

# Models served by LocalAI
LLM_MODEL=llama3.1
STT_MODEL=whisper-1
TTS_MODEL=tts-1
TTS_VOICE=en-IN

# Optional: hint the primary language
STT_LANGUAGE=hi
```

## 4) Install and run the agent

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python agent.py
```

The agent will join the room and greet the first participant.

## 5) Test from the browser (quick sanity check)

1. Use LiveKit CLI to create a token:
   ```bash
   lk token create \
     --room test-room \
     --identity web-tester \
     --api-key devkey \
     --api-secret secret
   ```
2. Open https://example.livekit.io and connect to `test-room`.
3. Speak in Hindi/English (or code-switch) and confirm the agent responds.

## 6) Test via Indian telephony (LiveKit SIP)

1. Follow LiveKit SIP setup docs: https://github.com/livekit/sip
2. Configure an inbound or outbound trunk with your Indian provider.
3. Start the SIP service and point it to the same LiveKit server.
4. Dial into the SIP number or place an outbound call into a room.
5. Ensure the SIP participant joins the **same room** as your agent.

The agent will answer in Hindi, ask the caller’s preferred language, and
continue in that language.

## Customization tips

- **Languages**: update `SUPPORTED_LANGUAGES` and the system prompt in
  `agent.py`.
- **Telephony pacing**: keep responses under ~8 seconds for better call quality.
- **Voices**: choose Indian voices in LocalAI (Piper voices recommended).
- **Latency**: run LocalAI on a GPU or use smaller models for faster responses.
