"""
RemotionVideoCreationAgent: Master orchestrator for video creation workflow
"""
import asyncio
import json
import uuid
from typing import Dict, Any, Optional, List
from datetime import datetime
import logging
from enum import Enum

from agents.web_scraper_agent import WebScraperAgent
from agents.script_writer_agent import ScriptWriterAgent
from agents.visual_generation_agent import VisualGenerationAgent
from agents.audio_generation_agent import AudioGenerationAgent
from agents.remotion_render_agent import RemotionRenderAgent

logger = logging.getLogger(__name__)

class JobStatus(Enum):
    """Video creation job status."""
    QUEUED = "queued"
    PROCESSING = "processing"
    COMPLETED = "completed"
    FAILED = "failed"
    CANCELLED = "cancelled"

class WorkflowPhase(Enum):
    """Workflow execution phases."""
    WEB_SCRAPING = "web_scraping"
    SCRIPT_WRITING = "script_writing"
    VISUAL_GENERATION = "visual_generation"
    AUDIO_GENERATION = "audio_generation"
    VIDEO_RENDERING = "video_rendering"

class RemotionVideoCreationAgent:
    """
    Master orchestrator agent responsible for coordinating the entire
    video creation workflow using specialized sub-agents.
    """

    def __init__(self):
        self.name = "RemotionVideoCreationAgent"

        # Initialize sub-agents
        self.web_scraper = WebScraperAgent()
        self.script_writer = ScriptWriterAgent()
        self.visual_generator = VisualGenerationAgent()
        self.audio_generator = AudioGenerationAgent()
        self.remotion_renderer = RemotionRenderAgent()

        # Retry configuration
        self.max_retries = 3
        self.retry_delays = [5, 10, 30]  # Exponential backoff

        # Quality thresholds
        self.quality_thresholds = {
            WorkflowPhase.WEB_SCRAPING: 60,
            WorkflowPhase.SCRIPT_WRITING: 80,
            WorkflowPhase.VISUAL_GENERATION: 70,
            WorkflowPhase.AUDIO_GENERATION: 80,
            WorkflowPhase.VIDEO_RENDERING: 90
        }

    async def execute(
        self,
        webinar_url: str,
        preferences: Optional[Dict[str, Any]] = None,
        tools: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """
        Execute the complete video creation workflow.

        Args:
            webinar_url: URL of the webinar landing page
            preferences: User preferences for video style, duration, platform
            tools: Available tools (web_fetch, web_search, etc.)

        Returns:
            Final video result with URLs and metadata
        """
        # Generate job ID
        job_id = str(uuid.uuid4())
        start_time = datetime.now()

        logger.info(f"Starting video creation job {job_id} for URL: {webinar_url}")

        # Initialize job tracking
        job_data = {
            "job_id": job_id,
            "webinar_url": webinar_url,
            "status": JobStatus.PROCESSING.value,
            "current_phase": None,
            "phases_completed": [],
            "percent_complete": 0,
            "created_at": start_time.isoformat(),
            "error": None,
            "result": None
        }

        try:
            # Validate input URL
            if not self._validate_url(webinar_url):
                raise ValueError(f"Invalid webinar URL: {webinar_url}")

            # Phase 1: Web Scraping
            webinar_data = await self._execute_phase(
                WorkflowPhase.WEB_SCRAPING,
                self._scrape_webinar_data,
                (webinar_url, tools),
                job_data
            )

            # Phase 2: Script Writing
            script = await self._execute_phase(
                WorkflowPhase.SCRIPT_WRITING,
                self._create_script,
                (webinar_data, preferences),
                job_data
            )

            # Phase 3 & 4: Visual and Audio Generation (Parallel)
            visual_audio_results = await self._execute_parallel_phases(
                script, webinar_data, job_data
            )
            visual_assets = visual_audio_results['visuals']
            audio_assets = visual_audio_results['audio']

            # Phase 5: Video Rendering
            if preferences:
                preferences['job_id'] = job_id

            final_video = await self._execute_phase(
                WorkflowPhase.VIDEO_RENDERING,
                self._render_video,
                (webinar_data, script, visual_assets, audio_assets, preferences),
                job_data
            )

            # Update job as completed
            job_data["status"] = JobStatus.COMPLETED.value
            job_data["percent_complete"] = 100
            job_data["result"] = final_video
            job_data["completed_at"] = datetime.now().isoformat()

            # Calculate total processing time
            processing_time = (datetime.now() - start_time).total_seconds()
            job_data["processing_time_seconds"] = processing_time

            logger.info(f"Job {job_id} completed successfully in {processing_time:.2f} seconds")
            return job_data

        except Exception as e:
            logger.error(f"Job {job_id} failed: {e}")
            job_data["status"] = JobStatus.FAILED.value
            job_data["error"] = str(e)
            job_data["failed_at"] = datetime.now().isoformat()
            raise

    async def _execute_phase(
        self,
        phase: WorkflowPhase,
        executor_func,
        args: tuple,
        job_data: Dict
    ) -> Any:
        """Execute a single workflow phase with retry logic."""
        logger.info(f"Starting phase: {phase.value}")
        job_data["current_phase"] = phase.value

        for attempt in range(self.max_retries):
            try:
                # Update progress
                self._update_progress(job_data, phase)

                # Execute the phase
                result = await executor_func(*args)

                # Validate result quality
                if self._validate_phase_result(result, phase):
                    job_data["phases_completed"].append(phase.value)
                    logger.info(f"Phase {phase.value} completed successfully")
                    return result
                else:
                    raise ValueError(f"Quality check failed for {phase.value}")

            except Exception as e:
                if attempt < self.max_retries - 1:
                    delay = self.retry_delays[attempt]
                    logger.warning(
                        f"{phase.value} failed (attempt {attempt + 1}), "
                        f"retrying in {delay}s: {e}"
                    )
                    await asyncio.sleep(delay)
                else:
                    logger.error(
                        f"{phase.value} failed after {self.max_retries} attempts: {e}"
                    )
                    raise

    async def _execute_parallel_phases(
        self,
        script: Dict,
        webinar_data: Dict,
        job_data: Dict
    ) -> Dict:
        """Execute visual and audio generation phases in parallel."""
        logger.info("Starting parallel visual and audio generation")

        job_data["current_phase"] = "visual_and_audio_generation"

        # Create tasks for parallel execution
        visual_task = asyncio.create_task(
            self._execute_phase(
                WorkflowPhase.VISUAL_GENERATION,
                self._generate_visuals,
                (script, webinar_data),
                job_data.copy()  # Use copy to avoid race conditions
            )
        )

        audio_task = asyncio.create_task(
            self._execute_phase(
                WorkflowPhase.AUDIO_GENERATION,
                self._generate_audio,
                (script,),
                job_data.copy()
            )
        )

        # Wait for both to complete
        try:
            visual_result, audio_result = await asyncio.gather(
                visual_task, audio_task
            )

            job_data["phases_completed"].extend([
                WorkflowPhase.VISUAL_GENERATION.value,
                WorkflowPhase.AUDIO_GENERATION.value
            ])

            return {
                "visuals": visual_result,
                "audio": audio_result
            }
        except Exception as e:
            logger.error(f"Parallel phase execution failed: {e}")
            # Cancel any running tasks
            visual_task.cancel()
            audio_task.cancel()
            raise

    async def _scrape_webinar_data(self, url: str, tools: Dict) -> Dict:
        """Execute web scraping phase."""
        if not tools:
            # Mock tools for development
            tools = {
                'web_fetch': self._mock_web_fetch,
                'web_search': self._mock_web_search
            }

        return await self.web_scraper.execute(url, tools)

    async def _create_script(self, webinar_data: Dict, preferences: Dict) -> Dict:
        """Execute script writing phase."""
        return await self.script_writer.execute(webinar_data, preferences)

    async def _generate_visuals(self, script: Dict, webinar_data: Dict) -> Dict:
        """Execute visual generation phase."""
        # Extract speaker images from webinar data
        assets = {
            'speakers': webinar_data.get('speakers', [])
        }
        return await self.visual_generator.execute(script, assets)

    async def _generate_audio(self, script: Dict) -> Dict:
        """Execute audio generation phase."""
        return await self.audio_generator.execute(script)

    async def _render_video(
        self,
        webinar_data: Dict,
        script: Dict,
        visual_assets: Dict,
        audio_assets: Dict,
        preferences: Dict
    ) -> Dict:
        """Execute video rendering phase."""
        return await self.remotion_renderer.execute(
            webinar_data, script, visual_assets, audio_assets, preferences
        )

    def _validate_url(self, url: str) -> bool:
        """Validate URL format."""
        from urllib.parse import urlparse
        try:
            result = urlparse(url)
            return all([result.scheme, result.netloc])
        except:
            return False

    def _validate_phase_result(self, result: Any, phase: WorkflowPhase) -> bool:
        """Validate the quality of phase results."""
        if not result:
            return False

        # Phase-specific validation
        if phase == WorkflowPhase.WEB_SCRAPING:
            score = result.get('metadata', {}).get('quality_score', 0)
            return score >= self.quality_thresholds[phase]

        elif phase == WorkflowPhase.SCRIPT_WRITING:
            return len(result.get('scenes', [])) > 0

        elif phase == WorkflowPhase.VISUAL_GENERATION:
            return len(result.get('video_clips', [])) > 0

        elif phase == WorkflowPhase.AUDIO_GENERATION:
            return len(result.get('narration', [])) > 0

        elif phase == WorkflowPhase.VIDEO_RENDERING:
            return result.get('primary_video') is not None

        return True

    def _update_progress(self, job_data: Dict, phase: WorkflowPhase):
        """Update job progress based on current phase."""
        progress_map = {
            WorkflowPhase.WEB_SCRAPING: 20,
            WorkflowPhase.SCRIPT_WRITING: 35,
            WorkflowPhase.VISUAL_GENERATION: 60,
            WorkflowPhase.AUDIO_GENERATION: 60,  # Parallel with visual
            WorkflowPhase.VIDEO_RENDERING: 90
        }

        job_data["percent_complete"] = progress_map.get(phase, 0)

    async def _mock_web_fetch(self, url: str, prompt: str) -> str:
        """Mock web_fetch tool for development."""
        return json.dumps({
            "webinar": {
                "title": "Transform Your Marketing Strategy",
                "description": "Learn proven strategies to double your conversion rates"
            },
            "speakers": [{
                "name": "Sarah Chen",
                "title": "Marketing Director",
                "company": "TechCorp"
            }],
            "event": {
                "date": "2024-12-15",
                "time": "2:00 PM",
                "timezone": "EST",
                "registration_url": "https://example.com/register"
            }
        })

    async def _mock_web_search(self, query: str) -> List[Dict]:
        """Mock web_search tool for development."""
        return [{
            "title": "Sarah Chen - Marketing Expert",
            "url": "https://example.com/sarah-chen",
            "snippet": "Sarah Chen is a renowned marketing expert..."
        }]

    def get_status(self, job_id: str) -> Dict:
        """Get current status of a job."""
        # This would query from database in production
        return {
            "job_id": job_id,
            "status": "processing",
            "current_phase": "script_writing",
            "percent_complete": 35
        }

    def cancel_job(self, job_id: str) -> bool:
        """Cancel a running job."""
        # Implementation would stop running tasks
        logger.info(f"Cancelling job {job_id}")
        return True

    def get_prompt(self) -> str:
        """Return the agent prompt for Claude Agent SDK."""
        return """
        You are the RemotionVideoCreationAgent, a master orchestrator responsible for creating professional webinar promotion videos.

        WORKFLOW:
        1. Receive webinar landing page URL from user
        2. Coordinate 5 specialized sub-agents in sequence:
           - WebScraperAgent → Extract webinar details
           - ScriptWriterAgent → Create video script
           - VisualGenerationAgent → Generate video clips (Google Veo 2)
           - AudioGenerationAgent → Create narration & music (ElevenLabs)
           - RemotionRenderAgent → Assemble & render final video

        RESPONSIBILITIES:
        - Validate input URL before starting workflow
        - Pass data between agents correctly
        - Handle failures gracefully (retry up to 3 times)
        - Track progress and update job status
        - Ensure quality at each stage
        - Return final video file to user

        ERROR HANDLING:
        - If WebScraperAgent fails: Ask user for manual details
        - If any generation fails: Retry with adjusted parameters
        - If critical failure: Notify user with clear error message

        QUALITY GATES:
        - Webinar data completeness: >80% fields populated
        - Script quality: Clear value proposition, under target duration
        - Visual quality: HD resolution, no artifacts
        - Audio quality: Clear narration, balanced music levels
        - Final video: Synced audio/video, professional output

        STATUS UPDATES:
        Provide progress updates after each phase:
        - "Extracting webinar details..."
        - "Creating video script..."
        - "Generating visuals with AI..."
        - "Producing audio narration..."
        - "Rendering final video..."

        OUTPUT:
        Return JSON with:
        - video_url: Direct link to rendered video
        - thumbnail_url: Preview image
        - metadata: Duration, file size, platform variants
        - webinar_data: Extracted information used
        """