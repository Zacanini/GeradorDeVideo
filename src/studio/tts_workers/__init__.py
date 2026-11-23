"""Workers de voz neural. Rodam no python do venv isolado de cada motor (/opt/tts/<motor>), não no do studio.

Contrato: `python <worker>.py jobs.json` com {"jobs": [{"text", "out", ...}], ...opções}. Cada job vira um WAV mono
PCM16; o worker imprime uma linha JSON por job ({"out", "audio_s", "seconds"}) e carrega o modelo uma vez só.
"""
