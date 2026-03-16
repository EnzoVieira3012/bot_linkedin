from fastapi import FastAPI
from app.routes import posts, health
from app.services.scheduler_service import start_scheduler
import threading
from app.utils.helpers import setup_logger

logger = setup_logger(__name__)

app = FastAPI(title="LinkedIn Bot for Programming Posts")

app.include_router(posts.router)
app.include_router(health.router)

scheduler_thread = threading.Thread(target=start_scheduler, daemon=True)
scheduler_thread.start()
logger.info("Scheduler thread started")

@app.on_event("shutdown")
def shutdown_event():
    logger.info("Shutting down...")
