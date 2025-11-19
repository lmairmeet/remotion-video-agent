"""
API Configuration for RemotionVideoCreationAgent

This file contains API configurations and real endpoints for external services.
"""
import os
from typing import Dict, Optional

# ElevenLabs Voice IDs (actual production IDs)
ELEVENLABS_VOICES = {
    "professional": {
        "id": "EXAVITQu4vr4xnSDxMaL",  # Sarah - Professional female voice
        "name": "Sarah",
        "description": "Clear, authoritative female voice"
    },
    "energetic": {
        "id": "TxGEqnHWrfWFTfGW9XjX",  # Josh - Energetic male voice
        "name": "Josh",
        "description": "Upbeat, engaging male voice"
    },
    "calm": {
        "id": "MF3mGyEYCl7XYWbV9V6O",  # Elli - Calm female voice
        "name": "Elli",
        "description": "Soothing, trustworthy female voice"
    },
    "dynamic": {
        "id": "VR6AewLTigWG4xSOukaG",  # Arnold - Dynamic male voice
        "name": "Arnold",
        "description": "Versatile, dynamic male voice"
    },
    # Fallback to free voices if premium not available
    "free_male": {
        "id": "ErXwobaYiN019PkySvjV",  # Antoni - Free male voice
        "name": "Antoni",
        "description": "Natural male voice (free tier)"
    },
    "free_female": {
        "id": "MF3mGyEYCl7XYWbV9V6O",  # Elli - Free female voice
        "name": "Elli",
        "description": "Natural female voice (free tier)"
    }
}

# Video Generation Alternatives
VIDEO_GENERATION_APIS = {
    "fal_ai": {
        "enabled": os.getenv("FAL_KEY") is not None,
        "api_key": os.getenv("FAL_KEY"),
        "base_url": "https://queue.fal.run/fal-ai/veo3",
        "model": "veo3",
        "description": "Google Veo3 via fal.ai gateway",
        "priority": 1  # Highest priority when available
    },
    "stability_ai": {
        "enabled": os.getenv("STABILITY_API_KEY") is not None,
        "api_key": os.getenv("STABILITY_API_KEY"),
        "base_url": "https://api.stability.ai/v1/generation",
        "model": "stable-video-diffusion-img2vid-xt",
        "description": "Stability AI video generation",
        "priority": 2
    },
    "runway_ml": {
        "enabled": os.getenv("RUNWAY_API_KEY") is not None,
        "api_key": os.getenv("RUNWAY_API_KEY"),
        "base_url": "https://api.runwayml.com/v1/video",
        "model": "gen-2",
        "description": "Runway ML Gen-2 video generation",
        "priority": 3
    },
    "replicate": {
        "enabled": os.getenv("REPLICATE_API_TOKEN") is not None,
        "api_key": os.getenv("REPLICATE_API_TOKEN"),
        "base_url": "https://api.replicate.com/v1/predictions",
        "model": "stability-ai/stable-video-diffusion",
        "description": "Replicate API for video generation",
        "priority": 4
    },
    "pika_labs": {
        "enabled": os.getenv("PIKA_API_KEY") is not None,
        "api_key": os.getenv("PIKA_API_KEY"),
        "base_url": "https://api.pika.art/v1/video",
        "description": "Pika Labs video generation",
        "priority": 5
    },
    "mock": {
        "enabled": True,
        "description": "Mock video generation for development",
        "priority": 999
    }
}

def get_active_video_api() -> Optional[Dict]:
    """Get the highest priority available video generation API."""
    # Sort by priority and get first enabled API
    sorted_apis = sorted(
        VIDEO_GENERATION_APIS.items(),
        key=lambda x: x[1].get("priority", 999)
    )

    for api_name, api_config in sorted_apis:
        if api_config.get("enabled"):
            return {**api_config, "name": api_name}
    return None

def get_elevenlabs_voice(style: str = "professional") -> Dict:
    """Get ElevenLabs voice configuration for a given style."""
    # Check if we have a premium API key
    api_key = os.getenv("ELEVENLABS_API_KEY")

    if not api_key:
        # Use free voices if no API key
        return ELEVENLABS_VOICES.get("free_female")

    # Check API subscription level (this would be a real API call in production)
    # For now, try premium voices first, fallback to free
    voice = ELEVENLABS_VOICES.get(style)

    if not voice:
        # Default to professional if style not found
        voice = ELEVENLABS_VOICES.get("professional")

    return voice

# API Endpoints
API_ENDPOINTS = {
    "elevenlabs": {
        "text_to_speech": "https://api.elevenlabs.io/v1/text-to-speech",
        "voices": "https://api.elevenlabs.io/v1/voices",
        "models": "https://api.elevenlabs.io/v1/models"
    },
    "google_veo2": {
        # Veo 2 is not publicly available yet
        # These are placeholder endpoints for when it becomes available
        "generate": "https://generativelanguage.googleapis.com/v1/models/veo2:generateVideo",
        "status": "Available in limited preview only"
    }
}

# Rate Limits
RATE_LIMITS = {
    "elevenlabs": {
        "requests_per_minute": 60,
        "characters_per_month": 10000  # Free tier
    },
    "stability_ai": {
        "requests_per_minute": 30,
        "credits_per_month": 1000
    }
}

# File Size Limits
FILE_LIMITS = {
    "max_video_size_mb": 100,
    "max_audio_size_mb": 50,
    "max_image_size_mb": 10
}