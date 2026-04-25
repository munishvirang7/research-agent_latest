"""
model_config.py
Central registry of all supported LLM providers and models.
The app auto-detects which providers are available based on .env keys.
"""

import os
from dotenv import load_dotenv
load_dotenv()

# ─── Full model registry ───────────────────────────────────────────────────────
MODEL_REGISTRY = {
    "openai": {
        "label":   "OpenAI",
        "env_key": "OPENAI_API_KEY",
        "icon":    "🟢",
        "models": [
            {"label": "GPT-4o (Best Quality)",      "value": "gpt-4o"},
            {"label": "GPT-4o Mini (Fast & Cheap)", "value": "gpt-4o-mini"},
            {"label": "GPT-4 Turbo",                "value": "gpt-4-turbo"},
        ]
    },
    "anthropic": {
        "label":   "Anthropic (Claude)",
        "env_key": "ANTHROPIC_API_KEY",
        "icon":    "🟠",
        "models": [
            {"label": "Claude Opus 4.5 (Best for Writing)", "value": "anthropic/claude-opus-4-5"},
            {"label": "Claude Sonnet 4.5 (Balanced)",       "value": "anthropic/claude-sonnet-4-5"},
            {"label": "Claude Haiku 4.5 (Fast & Cheap)",    "value": "anthropic/claude-haiku-4-5-20251001"},
        ]
    },
}

# ─── Agent definitions (for per-agent model selection) ────────────────────────
AGENT_DEFINITIONS = [
    {
        "key":         "literature",
        "label":       "🔍 Literature Discovery",
        "description": "Finds relevant academic papers",
        "recommended": "fast",
    },
    {
        "key":         "reference_finder",
        "label":       "📚 Reference Finder",
        "description": "Identifies citations",
        "recommended": "fast",
    },
    {
        "key":         "validator",
        "label":       "✅ Reference Validator",
        "description": "Verifies citations via CrossRef",
        "recommended": "fast",
    },
    {
        "key":         "data_analyst",
        "label":       "📊 Clinical Data Analyst",
        "description": "Interprets clinical data",
        "recommended": "balanced",
    },
    {
        "key":         "synthesizer",
        "label":       "🔬 Research Synthesizer",
        "description": "Synthesizes findings",
        "recommended": "balanced",
    },
    {
        "key":         "writer",
        "label":       "✍️ Paper Writer",
        "description": "Writes the full paper",
        "recommended": "best",
    },
    {
        "key":         "humanisation",
        "label":       "🧑‍💼 Humanisation",
        "description": "Refines language and voice",
        "recommended": "best",
    },
]


def get_available_providers() -> dict:
    """Return only providers that have a valid API key in .env."""
    available = {}
    for provider_key, config in MODEL_REGISTRY.items():
        key_value = os.getenv(config["env_key"], "").strip()
        if key_value and not key_value.startswith("your_"):
            available[provider_key] = config
    return available


def get_all_model_options(available_providers: dict) -> list:
    """Flatten all models from available providers into a single list for dropdowns."""
    options = []
    for provider_key, config in available_providers.items():
        for model in config["models"]:
            options.append({
                "label": f"{config['icon']} {config['label']} — {model['label']}",
                "value": model["value"],
                "provider": provider_key,
            })
    return options


def get_default_model(available_providers: dict) -> str:
    """Return the best default model from available providers."""
    priority = [
        ("openai",    "gpt-4o"),
        ("anthropic", "anthropic/claude-opus-4-5"),
    ]
    for provider, model in priority:
        if provider in available_providers:
            return model
    return "gpt-4o"  # fallback