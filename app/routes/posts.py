from fastapi import APIRouter, HTTPException
from app.models import PostRequest, PostResponse
from app.services.ollama_service import generate_text, generate_image
from app.services.linkedin_service import post_to_linkedin
from app.validators import is_text_valid
from app.config import settings

router = APIRouter(prefix="/posts", tags=["posts"])

@router.post("/create", response_model=PostResponse)
def create_post(request: PostRequest):
    text = generate_text(request.topic, request.extra_prompt or "")
    if not text:
        raise HTTPException(status_code=500, detail="Text generation failed")
    
    if not is_text_valid(text):
        return PostResponse(text=text, images=[], status="blocked")
    
    image_paths = []
    for i in range(settings.MAX_IMAGES_PER_POST):
        prompt = f"Tech illustration for LinkedIn post about {request.topic}"
        img_path = generate_image(prompt, prefix=f"post_{i}")
        if img_path:
            image_paths.append(img_path)
    
    company_id = settings.LINKEDIN_COMPANY_ID if request.target == "company" else None
    success = post_to_linkedin(text, image_paths, target=request.target, company_id=company_id)
    status = "posted" if success else "error"
    
    return PostResponse(text=text, images=image_paths, status=status)

@router.post("/generate-only", response_model=PostResponse)
def generate_only(request: PostRequest):
    """
    Generate text and images without posting to LinkedIn.
    Useful for testing.
    """
    text = generate_text(request.topic, request.extra_prompt or "")
    if not text:
        raise HTTPException(status_code=500, detail="Text generation failed")
    
    if not is_text_valid(text):
        return PostResponse(text=text, images=[], status="blocked")
    
    image_paths = []
    for i in range(settings.MAX_IMAGES_PER_POST):
        prompt = f"Tech illustration for LinkedIn post about {request.topic}"
        img_path = generate_image(prompt, prefix=f"post_{i}")
        if img_path:
            image_paths.append(img_path)
    
    return PostResponse(text=text, images=image_paths, status="generated")
