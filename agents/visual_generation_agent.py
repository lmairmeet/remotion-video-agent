"""
VisualGenerationAgent: Generates video clips using AI video generation APIs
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

# Add parent directory to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent))

from config.api_config import get_active_video_api, VIDEO_GENERATION_APIS

logger = logging.getLogger(__name__)

class VisualGenerationAgent:
    """
    Agent responsible for generating video clips and visual assets
    using Google Veo 2 API.
    """

    def __init__(self):
        self.name = "VisualGenerationAgent"

        # Get active video generation API
        self.video_api = get_active_video_api()

        if self.video_api and self.video_api['name'] != 'mock':
            logger.info(f"Using {self.video_api['name']} for video generation")
        else:
            logger.warning("No video generation API configured, using mock/fallback")

        self.storage_path = Path("storage/video_clips")
        self.storage_path.mkdir(parents=True, exist_ok=True)

        # Style enhancement mappings
        self.style_modifiers = {
            "professional": "professional lighting, clean composition, corporate aesthetic, steady camera",
            "dynamic": "dynamic camera movement, energetic motion, vibrant colors, fast pacing",
            "minimal": "minimalist design, soft lighting, clean backgrounds, subtle motion",
            "bold": "bold colors, dramatic lighting, strong contrasts, impactful visuals",
            "energetic": "high energy, quick cuts, bright colors, active movement"
        }

    async def execute(self, script: Dict[str, Any], assets: Dict[str, Any]) -> Dict[str, Any]:
        """
        Generate video clips based on script scene descriptions.

        Args:
            script: Video script with scene descriptions from ScriptWriterAgent
            assets: Additional assets like speaker images

        Returns:
            Asset manifest with video clip URLs and metadata
        """
        logger.info(f"Starting visual generation for {len(script['scenes'])} scenes")

        video_config = script['video_config']
        scenes = script['scenes']

        # Initialize manifest
        manifest = {
            "video_clips": [],
            "images": [],
            "metadata": {
                "total_clips": 0,
                "total_duration": 0,
                "generation_time_seconds": 0
            }
        }

        start_time = datetime.now()

        # Process each scene
        tasks = []
        for scene in scenes:
            if self._requires_veo2_generation(scene):
                tasks.append(self._generate_scene_video(scene, video_config))

        # Generate all videos in parallel
        if tasks:
            video_results = await asyncio.gather(*tasks, return_exceptions=True)

            for result in video_results:
                if isinstance(result, Exception):
                    logger.error(f"Video generation failed: {result}")
                    # Use fallback
                    result = await self._create_fallback_video(scene, video_config)

                if result:
                    manifest["video_clips"].append(result)

        # Process speaker images
        if assets.get('speakers'):
            for speaker in assets['speakers']:
                if speaker.get('headshot_url'):
                    image_result = await self._process_speaker_image(speaker)
                    if image_result:
                        manifest["images"].append(image_result)

        # Calculate metadata
        generation_time = (datetime.now() - start_time).total_seconds()
        manifest["metadata"]["total_clips"] = len(manifest["video_clips"])
        manifest["metadata"]["total_duration"] = sum(clip["duration"] for clip in manifest["video_clips"])
        manifest["metadata"]["generation_time_seconds"] = generation_time

        logger.info(f"Visual generation complete: {manifest['metadata']['total_clips']} clips generated")
        return manifest

    def _requires_veo2_generation(self, scene: Dict) -> bool:
        """Check if scene requires Veo 2 generation or can use static assets."""
        scene_type = scene['visuals'].get('type', '')

        # These types don't need Veo 2 generation
        static_types = ['title_card', 'speaker_intro', 'cta']

        return scene_type not in static_types

    async def _generate_scene_video(self, scene: Dict, video_config: Dict) -> Dict:
        """Generate a single video clip using Veo 2."""
        scene_id = scene['id']
        duration = scene['duration']
        description = scene['visuals']['description']

        # Create enhanced prompt
        prompt = self._create_veo2_prompt(scene, video_config)

        # Call Veo 2 API
        try:
            video_url = await self._call_veo2_api(prompt, duration, video_config)

            return {
                "scene_id": scene_id,
                "clip_url": video_url,
                "duration": duration,
                "resolution": self._get_resolution(video_config['aspect_ratio']),
                "format": "mp4",
                "prompt": prompt['prompt']
            }
        except Exception as e:
            logger.error(f"Failed to generate video for scene {scene_id}: {e}")
            raise

    def _create_veo2_prompt(self, scene: Dict, video_config: Dict) -> Dict:
        """Create enhanced prompt for Veo 2 generation."""
        base_description = scene['visuals']['description']
        style = video_config.get('style', 'professional')
        aspect_ratio = video_config.get('aspect_ratio', '16:9')

        # Get style modifiers
        style_modifiers = self.style_modifiers.get(style, self.style_modifiers['professional'])

        # Build enhanced prompt
        enhanced_prompt = f"{base_description}, {style_modifiers}"

        # Add specific requirements based on scene type
        scene_type = scene['visuals'].get('type', '')
        if scene_type == 'action_shot':
            enhanced_prompt += ", smooth camera work, cinematic quality"
        elif scene_type == 'info_graphic':
            enhanced_prompt += ", clean data visualization, modern design, animated elements"

        # Add quality and technical specs
        enhanced_prompt += ", 4K quality, sharp focus, high detail"

        return {
            "prompt": enhanced_prompt,
            "duration_seconds": scene['duration'],
            "aspect_ratio": aspect_ratio,
            "quality": "high",
            "style_preset": style,
            "camera_movement": self._determine_camera_movement(scene_type)
        }

    def _determine_camera_movement(self, scene_type: str) -> str:
        """Determine appropriate camera movement for scene type."""
        movement_map = {
            "action_shot": "dynamic",
            "info_graphic": "smooth",
            "title_card": "static",
            "speaker_intro": "smooth",
            "cta": "static"
        }
        return movement_map.get(scene_type, "smooth")

    def _adapt_payload_for_api(self, prompt: Dict, duration: int) -> Dict:
        """Adapt the payload format based on the video generation API being used."""
        api_name = self.video_api.get('name', 'mock')

        if api_name == 'fal_ai':
            # fal.ai Veo3 format
            return {
                "prompt": prompt['prompt'],
                "duration": duration,  # Veo3 supports various durations
                "aspect_ratio": prompt.get('aspect_ratio', '16:9'),
                "seed": None  # Let it be random for variety
            }

        elif api_name == 'stability_ai':
            # Stability AI format
            return {
                "text_prompts": [{
                    "text": prompt['prompt'],
                    "weight": 1
                }],
                "cfg_scale": 10,
                "clip_guidance_preset": "FAST_BLUE",
                "height": 1080,
                "width": 1920 if prompt['aspect_ratio'] == "16:9" else 1080,
                "samples": 1,
                "steps": 30
            }

        elif api_name == 'runway_ml':
            # Runway ML Gen-2 format
            return {
                "text_prompt": prompt['prompt'],
                "model": "gen2",
                "duration": duration,
                "resolution": "1080p",
                "aspect_ratio": prompt['aspect_ratio']
            }

        elif api_name == 'replicate':
            # Replicate format for Stable Video Diffusion
            return {
                "version": "3f0457e4619daac51203dedb472816fd4af51f3149fa7a9e0b5ffcf1b8172438",
                "input": {
                    "prompt": prompt['prompt'],
                    "num_frames": duration * 8,  # Approximate frames
                    "num_inference_steps": 25,
                    "fps": 8
                }
            }

        elif api_name == 'pika_labs':
            # Pika Labs format
            return {
                "prompt": prompt['prompt'],
                "duration": duration,
                "style": prompt['style_preset'],
                "aspect_ratio": prompt['aspect_ratio'],
                "camera": prompt['camera_movement']
            }

        else:
            # Default/Generic format
            return {
                "prompt": prompt['prompt'],
                "duration_seconds": duration,
                "aspect_ratio": prompt['aspect_ratio'],
                "quality": prompt['quality'],
                "style_preset": prompt['style_preset'],
                "camera_movement": prompt['camera_movement'],
                "output_format": "mp4"
            }

    async def _call_veo2_api(self, prompt: Dict, duration: int, config: Dict) -> str:
        """Make API call to video generation service."""
        if not self.video_api or self.video_api['name'] == 'mock':
            # Use mock response for development
            return await self._mock_veo2_response(prompt, duration)

        # Special handling for fal.ai
        if self.video_api['name'] == 'fal_ai':
            return await self._call_fal_ai_veo3(prompt, duration)

        # Standard API call for other providers
        headers = {
            "Authorization": f"Bearer {self.video_api['api_key']}",
            "Content-Type": "application/json"
        }

        # Adapt payload based on the API being used
        payload = self._adapt_payload_for_api(prompt, duration)

        async with aiohttp.ClientSession() as session:
            try:
                async with session.post(
                    self.video_api['base_url'],
                    headers=headers,
                    json=payload,
                    timeout=aiohttp.ClientTimeout(total=300)  # 5 minute timeout
                ) as response:
                    if response.status == 200:
                        result = await response.json()
                        video_url = result.get('video_url')

                        # Download and store locally
                        local_path = await self._download_video(video_url, prompt['prompt'][:50])
                        return local_path
                    else:
                        error_text = await response.text()
                        raise Exception(f"Video API error: {response.status} - {error_text}")

            except asyncio.TimeoutError:
                logger.error("Video API timeout")
                raise
            except Exception as e:
                logger.error(f"Video API call failed: {e}")
                raise

    async def _call_fal_ai_veo3(self, prompt: Dict, duration: int) -> str:
        """Call fal.ai Veo3 API with queue-based system."""
        headers = {
            "Authorization": f"Key {self.video_api['api_key']}",
            "Content-Type": "application/json"
        }

        # Prepare payload for fal.ai
        payload = {
            "input": {
                "prompt": prompt['prompt'],
                "duration": duration,
                "aspect_ratio": prompt.get('aspect_ratio', '16:9')
            }
        }

        async with aiohttp.ClientSession() as session:
            try:
                # Submit job to queue
                async with session.post(
                    self.video_api['base_url'],
                    headers=headers,
                    json=payload,
                    timeout=aiohttp.ClientTimeout(total=30)
                ) as response:
                    if response.status not in [200, 201]:
                        error_text = await response.text()
                        raise Exception(f"fal.ai submission error: {response.status} - {error_text}")

                    result = await response.json()
                    request_id = result.get('request_id') or result.get('id')

                # Poll for completion
                status_url = f"https://queue.fal.run/fal-ai/veo3/requests/{request_id}/status"
                result_url = f"https://queue.fal.run/fal-ai/veo3/requests/{request_id}"

                max_polls = 60  # Max 5 minutes (60 * 5 seconds)
                poll_count = 0

                while poll_count < max_polls:
                    await asyncio.sleep(5)  # Poll every 5 seconds

                    async with session.get(
                        status_url,
                        headers=headers
                    ) as status_response:
                        if status_response.status == 200:
                            status_data = await status_response.json()
                            status = status_data.get('status')

                            if status == 'COMPLETED':
                                # Get the final result
                                async with session.get(
                                    result_url,
                                    headers=headers
                                ) as result_response:
                                    if result_response.status == 200:
                                        final_result = await result_response.json()
                                        video_url = final_result.get('output', {}).get('video_url')

                                        if video_url:
                                            # Download and store locally
                                            local_path = await self._download_video(
                                                video_url,
                                                f"veo3_{prompt['prompt'][:30]}"
                                            )
                                            return local_path
                                        else:
                                            raise Exception("No video URL in fal.ai response")

                            elif status in ['FAILED', 'CANCELLED']:
                                raise Exception(f"fal.ai job failed with status: {status}")

                    poll_count += 1

                raise Exception("fal.ai job timed out after 5 minutes")

            except Exception as e:
                logger.error(f"fal.ai Veo3 call failed: {e}")
                raise

    async def _mock_veo2_response(self, prompt: Dict, duration: int) -> str:
        """Mock Veo 2 response for development."""
        await asyncio.sleep(2)  # Simulate API delay

        # Return mock video URL
        mock_filename = f"mock_video_{datetime.now().timestamp()}.mp4"
        mock_path = self.storage_path / mock_filename

        # Create placeholder file
        mock_path.write_text(f"MOCK VIDEO: {prompt['prompt'][:100]}")

        return str(mock_path)

    async def _download_video(self, url: str, identifier: str) -> str:
        """Download video from URL and store locally."""
        filename = f"scene_{identifier}_{datetime.now().timestamp()}.mp4"
        local_path = self.storage_path / filename

        async with aiohttp.ClientSession() as session:
            async with session.get(url) as response:
                if response.status == 200:
                    content = await response.read()
                    local_path.write_bytes(content)
                    return str(local_path)
                else:
                    raise Exception(f"Failed to download video: {response.status}")

    async def _create_fallback_video(self, scene: Dict, video_config: Dict) -> Dict:
        """Create fallback video when Veo 2 generation fails."""
        logger.info(f"Creating fallback for scene {scene['id']}")

        # Use stock video or static image with animation
        # This would connect to a stock video library or generate simple animations

        return {
            "scene_id": scene['id'],
            "clip_url": f"fallback/scene_{scene['id']}.mp4",
            "duration": scene['duration'],
            "resolution": "1920x1080",
            "format": "mp4",
            "is_fallback": True
        }

    async def _process_speaker_image(self, speaker: Dict) -> Dict:
        """Process and download speaker headshot image."""
        headshot_url = speaker.get('headshot_url')
        if not headshot_url:
            return None

        try:
            # Download image
            filename = f"speaker_{speaker['name'].replace(' ', '_')}.jpg"
            local_path = self.storage_path / filename

            async with aiohttp.ClientSession() as session:
                async with session.get(headshot_url) as response:
                    if response.status == 200:
                        content = await response.read()
                        local_path.write_bytes(content)

                        return {
                            "type": "speaker_headshot",
                            "speaker_name": speaker['name'],
                            "url": str(local_path),
                            "resolution": "800x800"  # Would detect actual resolution
                        }
        except Exception as e:
            logger.error(f"Failed to download speaker image: {e}")
            return None

    def _get_resolution(self, aspect_ratio: str) -> str:
        """Get resolution based on aspect ratio."""
        resolutions = {
            "16:9": "1920x1080",
            "9:16": "1080x1920",
            "1:1": "1080x1080",
            "4:3": "1440x1080"
        }
        return resolutions.get(aspect_ratio, "1920x1080")

    def get_prompt(self) -> str:
        """Return the agent prompt for Claude Agent SDK."""
        return """
        You are the VisualGenerationAgent, responsible for generating professional video clips using Google Veo 2.

        OBJECTIVE: Generate high-quality video clips for each scene that requires dynamic visuals.

        SCENE TYPE HANDLING:
        - "title_card": Use text overlays in Remotion (no Veo 2)
        - "speaker_intro": Use static speaker image (no Veo 2)
        - "action_shot": Generate with Veo 2
        - "info_graphic": Generate with Veo 2 (animated graphics)
        - "cta": Use Remotion animations (no Veo 2)

        VEO 2 PROMPT ENGINEERING:
        Enhance prompts with:
        - Style modifiers (professional, dynamic, minimal, bold)
        - Resolution requirements (4K quality, sharp focus)
        - Camera movement (smooth, dynamic, static)
        - Mood and atmosphere

        QUALITY VALIDATION:
        ✓ Resolution matches requirement (min 1080p)
        ✓ Duration matches scene timing (±0.5s acceptable)
        ✓ No visual artifacts or glitches
        ✓ Appropriate for professional context
        ✓ Matches scene description intent

        FALLBACKS:
        1. Retry with simplified prompt
        2. Try alternative style preset
        3. Use stock video library
        4. Static image with Remotion animation

        ERROR HANDLING:
        - Generation timeout (>5 min): Retry once, then fallback
        - Quality too low: Regenerate with higher quality
        - Wrong duration: Trim or loop in Remotion
        - Inappropriate content: Flag and use alternative
        """