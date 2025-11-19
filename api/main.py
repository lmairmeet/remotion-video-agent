"""
FastAPI server for RemotionVideoCreationAgent
"""
import os
import sys
import asyncio
from typing import Optional, List
from datetime import datetime
from pathlib import Path
from dotenv import load_dotenv

# Add parent directory to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent))

# Load environment variables from .env.local if it exists, otherwise .env
if Path('.env.local').exists():
    load_dotenv('.env.local')
else:
    load_dotenv()

from fastapi import FastAPI, HTTPException, BackgroundTasks, Request
from fastapi.responses import RedirectResponse, FileResponse
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, HttpUrl
from celery import Celery
import redis
import json

from agents.orchestrator import RemotionVideoCreationAgent, JobStatus

# Initialize FastAPI app
app = FastAPI(
    title="Remotion Video Creation API",
    description="AI-powered webinar promotion video generator",
    version="1.0.0"
)

# CORS configuration
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Configure appropriately for production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize Redis for job tracking
redis_client = redis.Redis(
    host=os.getenv("REDIS_HOST", "localhost"),
    port=int(os.getenv("REDIS_PORT", 6379)),
    db=0,
    decode_responses=True
)

# Initialize Celery for background tasks
celery_app = Celery(
    'api.main',
    broker=os.getenv("REDIS_URL", "redis://localhost:6379/0"),
    backend=os.getenv("REDIS_URL", "redis://localhost:6379/0")
)

# Initialize orchestrator
orchestrator = RemotionVideoCreationAgent()

# Request/Response Models
class VideoPreferences(BaseModel):
    """User preferences for video creation."""
    target_platform: Optional[str] = "instagram"
    aspect_ratio: Optional[str] = None
    duration_seconds: Optional[int] = 30
    style: Optional[str] = "professional"
    voice_style: Optional[str] = "professional"
    music_style: Optional[str] = "corporate"
    variants: Optional[List[str]] = None

class CreateVideoRequest(BaseModel):
    """Request model for video creation."""
    webinar_url: HttpUrl
    preferences: Optional[VideoPreferences] = None
    callback_url: Optional[HttpUrl] = None

class CreateVideoResponse(BaseModel):
    """Response model for video creation."""
    job_id: str
    status: str
    estimated_completion_time: str
    status_url: str

class JobStatusResponse(BaseModel):
    """Response model for job status."""
    job_id: str
    status: str
    progress: Optional[dict] = None
    result: Optional[dict] = None
    error: Optional[str] = None

class JobListResponse(BaseModel):
    """Response model for job listing."""
    jobs: List[dict]
    total: int
    limit: int
    offset: int

# Celery Tasks
@celery_app.task(bind=True, max_retries=3)
def create_video_task(self, job_id: str, webinar_url: str, preferences: dict = None):
    """Background task to create video."""
    try:
        # Run orchestrator
        result = asyncio.run(
            orchestrator.execute(
                webinar_url=webinar_url,
                preferences=preferences
            )
        )

        # Store result in Redis
        redis_client.set(f"job:{job_id}:result", json.dumps(result))
        redis_client.set(f"job:{job_id}:status", JobStatus.COMPLETED.value)

        return result

    except Exception as exc:
        # Store error
        redis_client.set(f"job:{job_id}:status", JobStatus.FAILED.value)
        redis_client.set(f"job:{job_id}:error", str(exc))

        # Retry with exponential backoff
        raise self.retry(exc=exc, countdown=60 * (2 ** self.request.retries))

# API Endpoints
@app.get("/")
async def root():
    """Root endpoint."""
    return {
        "service": "Remotion Video Creation API",
        "version": "1.0.0",
        "status": "running",
        "documentation": "/docs"
    }

@app.get("/health")
async def health_check():
    """Health check endpoint."""
    checks = {
        "api": "healthy",
        "redis": "unknown",
        "storage": "unknown"
    }

    # Check Redis
    try:
        redis_client.ping()
        checks["redis"] = "healthy"
    except:
        checks["redis"] = "unhealthy"

    # Check storage
    try:
        storage_path = Path("storage")
        if storage_path.exists() and storage_path.is_dir():
            checks["storage"] = "healthy"
    except:
        checks["storage"] = "unhealthy"

    status = "healthy" if all(v == "healthy" for v in checks.values()) else "degraded"

    return {
        "status": status,
        "checks": checks,
        "timestamp": datetime.utcnow().isoformat()
    }

@app.post("/api/v1/videos/create", response_model=CreateVideoResponse, status_code=202)
async def create_video(request: CreateVideoRequest, background_tasks: BackgroundTasks):
    """
    Create a new video generation job.

    This endpoint accepts a webinar URL and optional preferences,
    then queues the video creation task for background processing.
    """
    # Generate job ID
    import uuid
    job_id = str(uuid.uuid4())

    # Store initial job data
    job_data = {
        "job_id": job_id,
        "webinar_url": str(request.webinar_url),
        "preferences": request.preferences.dict() if request.preferences else {},
        "status": JobStatus.QUEUED.value,
        "created_at": datetime.utcnow().isoformat(),
        "callback_url": str(request.callback_url) if request.callback_url else None
    }

    # Store in Redis
    redis_client.set(f"job:{job_id}:data", json.dumps(job_data))
    redis_client.set(f"job:{job_id}:status", JobStatus.QUEUED.value)
    redis_client.expire(f"job:{job_id}:data", 86400)  # Expire after 24 hours
    redis_client.expire(f"job:{job_id}:status", 86400)

    # Queue task
    create_video_task.delay(
        job_id=job_id,
        webinar_url=str(request.webinar_url),
        preferences=request.preferences.dict() if request.preferences else None
    )

    # Calculate estimated completion time (3-7 minutes)
    from datetime import timedelta
    estimated_time = datetime.utcnow() + timedelta(minutes=5)

    return CreateVideoResponse(
        job_id=job_id,
        status=JobStatus.QUEUED.value,
        estimated_completion_time=estimated_time.isoformat(),
        status_url=f"/api/v1/videos/status/{job_id}"
    )

@app.get("/api/v1/videos/status/{job_id}", response_model=JobStatusResponse)
async def get_job_status(job_id: str):
    """
    Get the status of a video generation job.

    Returns current status, progress information, and results when complete.
    """
    # Get job status from Redis
    status = redis_client.get(f"job:{job_id}:status")

    if not status:
        raise HTTPException(status_code=404, detail="Job not found")

    # Get job data
    job_data_str = redis_client.get(f"job:{job_id}:data")
    job_data = json.loads(job_data_str) if job_data_str else {}

    response = {
        "job_id": job_id,
        "status": status
    }

    # Add progress information if processing
    if status == JobStatus.PROCESSING.value:
        progress = redis_client.get(f"job:{job_id}:progress")
        if progress:
            response["progress"] = json.loads(progress)

    # Add result if completed
    elif status == JobStatus.COMPLETED.value:
        result_str = redis_client.get(f"job:{job_id}:result")
        if result_str:
            result = json.loads(result_str)
            response["result"] = {
                "video_url": result.get("result", {}).get("primary_video", {}).get("url"),
                "thumbnail_url": result.get("result", {}).get("thumbnail_url"),
                "duration_seconds": result.get("result", {}).get("metadata", {}).get("total_duration_seconds"),
                "variants": result.get("result", {}).get("variants", [])
            }

    # Add error if failed
    elif status == JobStatus.FAILED.value:
        error = redis_client.get(f"job:{job_id}:error")
        response["error"] = error

    return JobStatusResponse(**response)

@app.get("/api/v1/videos/download/{job_id}")
async def download_video(job_id: str, variant: Optional[str] = None):
    """
    Download the generated video file.

    Redirects to a signed URL or serves the file directly.
    """
    # Check job status
    status = redis_client.get(f"job:{job_id}:status")

    if not status:
        raise HTTPException(status_code=404, detail="Job not found")

    if status != JobStatus.COMPLETED.value:
        raise HTTPException(status_code=400, detail=f"Job status is {status}, not completed")

    # Get result
    result_str = redis_client.get(f"job:{job_id}:result")
    if not result_str:
        raise HTTPException(status_code=404, detail="Result not found")

    result = json.loads(result_str)

    # Find video file
    video_url = None
    if variant:
        # Find specific variant
        for v in result.get("result", {}).get("variants", []):
            if v.get("variant") == variant:
                video_url = v.get("url")
                break
    else:
        # Use primary video
        video_url = result.get("result", {}).get("primary_video", {}).get("url")

    if not video_url:
        raise HTTPException(status_code=404, detail="Video file not found")

    # Check if file exists locally
    video_path = Path(video_url)
    if video_path.exists():
        return FileResponse(
            path=video_path,
            media_type="video/mp4",
            filename=f"webinar_promo_{job_id}.mp4"
        )

    # Otherwise redirect to cloud storage URL
    return RedirectResponse(url=video_url, status_code=302)

@app.get("/api/v1/videos/list", response_model=JobListResponse)
async def list_jobs(limit: int = 10, offset: int = 0):
    """
    List all video generation jobs.

    Returns paginated list of jobs with their status.
    """
    # Get all job keys from Redis
    job_keys = redis_client.keys("job:*:data")

    # Parse job IDs
    job_ids = [key.split(":")[1] for key in job_keys]

    # Sort by creation time (newest first)
    jobs = []
    for job_id in job_ids:
        job_data_str = redis_client.get(f"job:{job_id}:data")
        if job_data_str:
            job_data = json.loads(job_data_str)
            status = redis_client.get(f"job:{job_id}:status")
            job_data["status"] = status
            jobs.append(job_data)

    # Sort by created_at
    jobs.sort(key=lambda x: x.get("created_at", ""), reverse=True)

    # Apply pagination
    paginated_jobs = jobs[offset:offset + limit]

    return JobListResponse(
        jobs=paginated_jobs,
        total=len(jobs),
        limit=limit,
        offset=offset
    )

@app.delete("/api/v1/videos/{job_id}")
async def cancel_job(job_id: str):
    """
    Cancel a running video generation job.
    """
    # Get current status
    status = redis_client.get(f"job:{job_id}:status")

    if not status:
        raise HTTPException(status_code=404, detail="Job not found")

    if status in [JobStatus.COMPLETED.value, JobStatus.FAILED.value]:
        raise HTTPException(status_code=400, detail=f"Cannot cancel job with status {status}")

    # Update status
    redis_client.set(f"job:{job_id}:status", JobStatus.CANCELLED.value)

    # Try to revoke Celery task
    from celery.result import AsyncResult
    task = AsyncResult(job_id, app=celery_app)
    task.revoke(terminate=True)

    return {
        "job_id": job_id,
        "status": JobStatus.CANCELLED.value,
        "message": "Job cancelled successfully"
    }

@app.post("/api/v1/videos/{job_id}/retry")
async def retry_job(job_id: str):
    """
    Retry a failed video generation job.
    """
    # Get current status
    status = redis_client.get(f"job:{job_id}:status")

    if not status:
        raise HTTPException(status_code=404, detail="Job not found")

    if status != JobStatus.FAILED.value:
        raise HTTPException(status_code=400, detail=f"Can only retry failed jobs, current status is {status}")

    # Get original job data
    job_data_str = redis_client.get(f"job:{job_id}:data")
    if not job_data_str:
        raise HTTPException(status_code=404, detail="Job data not found")

    job_data = json.loads(job_data_str)

    # Reset status and requeue
    redis_client.set(f"job:{job_id}:status", JobStatus.QUEUED.value)
    redis_client.delete(f"job:{job_id}:error")

    # Requeue task
    create_video_task.delay(
        job_id=job_id,
        webinar_url=job_data["webinar_url"],
        preferences=job_data.get("preferences")
    )

    return {
        "job_id": job_id,
        "status": JobStatus.QUEUED.value,
        "message": "Job requeued successfully"
    }

# Webhook endpoint for job completion callbacks
@app.post("/webhook/job-complete")
async def job_complete_webhook(job_id: str, request: Request):
    """
    Internal webhook called when a job completes.
    Triggers user callback if configured.
    """
    # Get job data
    job_data_str = redis_client.get(f"job:{job_id}:data")
    if not job_data_str:
        return {"status": "ignored", "reason": "Job not found"}

    job_data = json.loads(job_data_str)
    callback_url = job_data.get("callback_url")

    if callback_url:
        # Send callback to user
        import httpx
        async with httpx.AsyncClient() as client:
            try:
                result_str = redis_client.get(f"job:{job_id}:result")
                result = json.loads(result_str) if result_str else {}

                await client.post(
                    callback_url,
                    json={
                        "job_id": job_id,
                        "status": JobStatus.COMPLETED.value,
                        "result": result
                    }
                )
                return {"status": "callback_sent"}
            except Exception as e:
                return {"status": "callback_failed", "error": str(e)}

    return {"status": "no_callback"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        app,
        host=os.getenv("API_HOST", "0.0.0.0"),
        port=int(os.getenv("API_PORT", 8000))
    )