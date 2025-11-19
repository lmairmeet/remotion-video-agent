"""
AudioGenerationAgent: Creates narration and music using ElevenLabs
"""
import os
import sys
import json
import asyncio
from typing import Dict, Any, List, Optional
from datetime import datetime
import logging
import aiohttp
from pathlib import Path
import random

# Add parent directory to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent))

from config.api_config import get_elevenlabs_voice, API_ENDPOINTS

logger = logging.getLogger(__name__)

class AudioGenerationAgent:
    """
    Agent responsible for generating narration using ElevenLabs
    and selecting appropriate background music.
    """

    def __init__(self):
        self.name = "AudioGenerationAgent"
        self.elevenlabs_api_key = os.getenv("ELEVENLABS_API_KEY")
        self.elevenlabs_api_url = API_ENDPOINTS["elevenlabs"]["text_to_speech"]
        self.storage_path = Path("storage/audio")
        self.storage_path.mkdir(parents=True, exist_ok=True)

        # Voice configuration will be loaded dynamically from api_config
        self.voice_styles = ["professional", "energetic", "calm", "dynamic"]

        # Music library
        self.music_library = {
            "upbeat": [
                "upbeat_corporate_1.mp3",
                "energetic_tech_2.mp3",
                "motivational_business_3.mp3"
            ],
            "corporate": [
                "professional_theme_1.mp3",
                "business_ambient_2.mp3",
                "corporate_modern_3.mp3"
            ],
            "minimal": [
                "minimal_piano_1.mp3",
                "soft_synth_2.mp3",
                "ambient_background_3.mp3"
            ],
            "energetic": [
                "high_energy_1.mp3",
                "dynamic_electronic_2.mp3",
                "power_intro_3.mp3"
            ]
        }

    async def execute(self, script: Dict[str, Any]) -> Dict[str, Any]:
        """
        Generate narration and select background music based on script.

        Args:
            script: Video script with narration segments from ScriptWriterAgent

        Returns:
            Audio manifest with narration and music URLs
        """
        logger.info(f"Starting audio generation for {len(script['scenes'])} scenes")

        # Initialize manifest
        manifest = {
            "narration": [],
            "background_music": {},
            "metadata": {
                "total_narration_duration": 0,
                "voice_style": "",
                "music_style": script.get('music_style', 'corporate')
            }
        }

        start_time = datetime.now()

        # Extract narration segments
        narration_segments = self._extract_narration_segments(script)

        # Generate narration for all segments
        if narration_segments:
            narration_results = await self._generate_all_narration(narration_segments)
            manifest["narration"] = narration_results

            # Calculate total duration
            total_duration = sum(seg['duration'] for seg in narration_results)
            manifest["metadata"]["total_narration_duration"] = total_duration

        # Select and prepare background music
        music_style = script.get('music_style', 'corporate')
        video_duration = script['video_config']['total_duration_seconds']
        manifest["background_music"] = await self._select_background_music(music_style, video_duration)

        generation_time = (datetime.now() - start_time).total_seconds()
        logger.info(f"Audio generation complete in {generation_time:.2f} seconds")

        return manifest

    def _extract_narration_segments(self, script: Dict) -> List[Dict]:
        """Extract all narration segments from script scenes."""
        segments = []

        for scene in script['scenes']:
            if 'narration' in scene and scene['narration'].get('text'):
                segments.append({
                    "scene_id": scene['id'],
                    "text": scene['narration']['text'],
                    "voice_style": scene['narration'].get('voice_style', 'professional'),
                    "emphasis_words": scene['narration'].get('emphasis_words', []),
                    "start_time": scene['start_time'],
                    "target_duration": scene['duration']
                })

        return segments

    async def _generate_all_narration(self, segments: List[Dict]) -> List[Dict]:
        """Generate narration for all segments using ElevenLabs."""
        tasks = []

        for segment in segments:
            tasks.append(self._generate_narration_segment(segment))

        # Generate all narrations in parallel
        results = await asyncio.gather(*tasks, return_exceptions=True)

        # Process results
        narration_clips = []
        for i, result in enumerate(results):
            if isinstance(result, Exception):
                logger.error(f"Narration generation failed for segment {i}: {result}")
                # Use fallback
                result = await self._create_fallback_narration(segments[i])

            if result:
                narration_clips.append(result)

        return narration_clips

    async def _generate_narration_segment(self, segment: Dict) -> Dict:
        """Generate a single narration segment using ElevenLabs."""
        voice_style = segment['voice_style']

        # Get voice configuration from api_config
        voice_config = get_elevenlabs_voice(voice_style)
        voice_id = voice_config['id']

        # Prepare text with emphasis
        text = self._prepare_text_with_emphasis(segment['text'], segment['emphasis_words'])

        # Call ElevenLabs API
        try:
            audio_url = await self._call_elevenlabs_api(text, voice_id, segment['scene_id'])

            # Calculate actual duration (would need audio analysis in production)
            actual_duration = await self._calculate_audio_duration(audio_url)

            return {
                "scene_id": segment['scene_id'],
                "audio_url": audio_url,
                "duration": actual_duration,
                "text": segment['text'],
                "start_time": segment['start_time'],
                "voice_style": voice_style,
                "voice_id": voice_id
            }
        except Exception as e:
            logger.error(f"Failed to generate narration for scene {segment['scene_id']}: {e}")
            raise

    def _prepare_text_with_emphasis(self, text: str, emphasis_words: List[str]) -> str:
        """Add SSML tags for emphasis words."""
        if not emphasis_words:
            return text

        # Add emphasis tags (ElevenLabs supports SSML)
        for word in emphasis_words:
            if word in text:
                text = text.replace(word, f'<emphasis level="strong">{word}</emphasis>')

        return f'<speak>{text}</speak>'

    async def _call_elevenlabs_api(self, text: str, voice_id: str, scene_id: int) -> str:
        """Make API call to ElevenLabs."""
        if not self.elevenlabs_api_key:
            # Use mock response for development
            return await self._mock_elevenlabs_response(text, voice_id, scene_id)

        headers = {
            "xi-api-key": self.elevenlabs_api_key,
            "Content-Type": "application/json"
        }

        # API endpoint with voice ID
        url = f"{self.elevenlabs_api_url}/{voice_id}"

        payload = {
            "text": text,
            "model_id": "eleven_turbo_v2",
            "voice_settings": {
                "stability": 0.75,
                "similarity_boost": 0.85,
                "style": 0.50,
                "use_speaker_boost": True
            }
        }

        async with aiohttp.ClientSession() as session:
            try:
                async with session.post(
                    url,
                    headers=headers,
                    json=payload,
                    timeout=aiohttp.ClientTimeout(total=60)
                ) as response:
                    if response.status == 200:
                        # Download audio content
                        audio_content = await response.read()

                        # Save to local storage
                        filename = f"narration_scene_{scene_id}_{datetime.now().timestamp()}.mp3"
                        local_path = self.storage_path / filename
                        local_path.write_bytes(audio_content)

                        return str(local_path)
                    else:
                        error_text = await response.text()
                        raise Exception(f"ElevenLabs API error: {response.status} - {error_text}")

            except asyncio.TimeoutError:
                logger.error("ElevenLabs API timeout")
                raise
            except Exception as e:
                logger.error(f"ElevenLabs API call failed: {e}")
                raise

    async def _mock_elevenlabs_response(self, text: str, voice_id: str, scene_id: int) -> str:
        """Mock ElevenLabs response for development."""
        await asyncio.sleep(1)  # Simulate API delay

        # Return mock audio URL
        mock_filename = f"mock_narration_scene_{scene_id}_{datetime.now().timestamp()}.mp3"
        mock_path = self.storage_path / mock_filename

        # Create placeholder file
        mock_path.write_text(f"MOCK AUDIO: {text[:100]} | Voice: {voice_id}")

        return str(mock_path)

    async def _calculate_audio_duration(self, audio_path: str) -> float:
        """Calculate actual duration of audio file."""
        # In production, use audio library to get actual duration
        # For now, estimate based on text length (rough approximation)

        # Read file to estimate (mock implementation)
        path = Path(audio_path)
        if path.exists():
            text = path.read_text() if path.suffix == ".mp3" else ""
            # Rough estimate: 150 words per minute
            word_count = len(text.split()) if text else 10
            duration = (word_count / 150) * 60  # Convert to seconds
            return max(duration, 1.0)  # Minimum 1 second

        return 3.0  # Default duration

    async def _select_background_music(self, music_style: str, duration: float) -> Dict:
        """Select appropriate background music track."""
        # Get music options for style
        music_options = self.music_library.get(music_style, self.music_library['corporate'])

        # Select random track from options
        selected_track = random.choice(music_options)

        # Determine if looping is needed
        needs_loop = duration > 120  # Loop for videos longer than 2 minutes

        # Create music manifest
        music_path = self.storage_path / "music" / selected_track
        music_path.parent.mkdir(parents=True, exist_ok=True)

        # In production, this would download/copy the actual music file
        # For now, create placeholder
        if not music_path.exists():
            music_path.write_text(f"MUSIC: {selected_track}")

        return {
            "audio_url": str(music_path),
            "style": music_style,
            "volume_levels": {
                "during_narration": 0.2,   # 20% volume during speech
                "without_narration": 0.5   # 50% volume otherwise
            },
            "loop": needs_loop,
            "duration": duration + 5,  # Slight buffer
            "track_name": selected_track
        }

    async def _create_fallback_narration(self, segment: Dict) -> Dict:
        """Create fallback narration when ElevenLabs fails."""
        logger.info(f"Creating fallback narration for scene {segment['scene_id']}")

        # Use pre-recorded generic narration or TTS fallback
        fallback_path = self.storage_path / f"fallback_scene_{segment['scene_id']}.mp3"
        fallback_path.write_text(f"FALLBACK: {segment['text']}")

        return {
            "scene_id": segment['scene_id'],
            "audio_url": str(fallback_path),
            "duration": segment['target_duration'],
            "text": segment['text'],
            "start_time": segment['start_time'],
            "is_fallback": True
        }

    def get_voice_recommendations(self, webinar_type: str) -> str:
        """Get voice recommendations based on webinar type."""
        recommendations = {
            "b2b": "professional",
            "consumer": "energetic",
            "technical": "calm",
            "sales": "energetic",
            "educational": "calm",
            "marketing": "dynamic"
        }
        return recommendations.get(webinar_type.lower(), "professional")

    def get_prompt(self) -> str:
        """Return the agent prompt for Claude Agent SDK."""
        return """
        You are the AudioGenerationAgent, creating professional audio using ElevenLabs.

        OBJECTIVE: Generate natural-sounding narration and select appropriate background music.

        VOICE SELECTION:
        - "professional": Rachel (clear, authoritative female)
        - "energetic": Josh (upbeat, engaging male)
        - "calm": Bella (soothing, trustworthy female)
        - "dynamic": Adam (versatile, dynamic male)

        ELEVENLABS SETTINGS:
        - stability: 0.75 (consistent delivery)
        - similarity_boost: 0.85 (voice authenticity)
        - style: 0.50 (natural expression)
        - use_speaker_boost: True (enhanced clarity)

        EMPHASIS HANDLING:
        Use SSML tags for emphasized words:
        <emphasis level='strong'>important</emphasis>

        BACKGROUND MUSIC:
        - Match style to content (upbeat, corporate, minimal, energetic)
        - Duration >= video duration (loop if needed)
        - Professional quality, royalty-free

        VOLUME DUCKING:
        - Music during narration: 15%
        - Music without narration: 40%
        - Smooth transitions (1-2 second fades)

        QUALITY CHECKS:
        ✓ No audio artifacts (clicks, pops, distortion)
        ✓ Consistent volume levels
        ✓ Natural pacing and intonation
        ✓ Clear pronunciation
        ✓ Appropriate emotional tone

        ERROR HANDLING:
        - API failure: Retry 3x with exponential backoff
        - Voice unavailable: Use fallback voice
        - Duration mismatch: Regenerate with adjusted rate
        """