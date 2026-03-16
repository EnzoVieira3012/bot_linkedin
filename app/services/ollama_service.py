import requests
import subprocess
import base64
from pathlib import Path
from app.config import settings
from app.utils.helpers import timestamp, setup_logger

logger = setup_logger(__name__)

OLLAMA_HOST = "http://host.docker.internal:11434"
# OLLAMA_HOST = "http://localhost:11434"

def generate_text_requests(topic: str, extra_prompt: str = "") -> str:
    """
    Generate a LinkedIn post text via Ollama's HTTP API.
    """
    prompt = (f"Write a professional LinkedIn post about: {topic}. {extra_prompt}. "
              f"Keep it under {settings.MAX_POST_LENGTH} characters.")
    logger.info(f"Generating text (requests) for topic: {topic}")

    try:
        response = requests.post(
            f"{OLLAMA_HOST}/api/generate",
            json={"model": settings.TEXT_MODEL, "prompt": prompt, "stream": False},
            timeout=120
        )
        response.raise_for_status()
        data = response.json()
        text = data.get("response", "").strip()
        if len(text) > settings.MAX_POST_LENGTH:
            text = text[:settings.MAX_POST_LENGTH].rsplit(' ', 1)[0] + "..."
        return text
    except Exception as e:
        logger.error(f"Error generating text via requests: {e}")
        return ""

def generate_image_requests(prompt: str, prefix: str = "post") -> str:
    """
    Generate an image via Ollama's HTTP API (expects base64 in response).
    Returns the file path or empty string on failure.
    """
    ts = timestamp()
    filename = f"{prefix}_{ts}.png"
    filepath = settings.IMAGES_DIR / filename

    logger.info(f"Generating image (requests) for prompt: {prompt}")
    try:
        response = requests.post(
            f"{OLLAMA_HOST}/api/generate",
            json={"model": settings.IMAGE_MODEL, "prompt": prompt, "stream": False},
            timeout=300
        )
        response.raise_for_status()
        data = response.json()
        img_data = data.get("response") or data.get("image")
        if img_data:
            image_bytes = base64.b64decode(img_data)
            with open(filepath, "wb") as f:
                f.write(image_bytes)
            logger.info(f"Image saved to {filepath}")
            return str(filepath)
        else:
            logger.error("No image data in response")
            return ""
    except Exception as e:
        logger.error(f"Error generating image via requests: {e}")
        return ""

def generate_text_subprocess(topic: str, extra_prompt: str = "") -> str:
    """
    Generate a LinkedIn post text using the 'ollama' command line tool.
    """
    prompt = (f"Write a professional LinkedIn post about: {topic}. {extra_prompt}. "
              f"Keep it under {settings.MAX_POST_LENGTH} characters.")
    logger.info(f"Generating text (subprocess) for topic: {topic}")

    try:
        result = subprocess.run(
            ["ollama", "run", settings.TEXT_MODEL, prompt],
            capture_output=True,
            text=True,
            check=True,
            timeout=120
        )
        text = result.stdout.strip()
        if len(text) > settings.MAX_POST_LENGTH:
            text = text[:settings.MAX_POST_LENGTH].rsplit(' ', 1)[0] + "..."
        return text
    except subprocess.TimeoutExpired:
        logger.error("Text generation timed out (subprocess)")
        return ""
    except Exception as e:
        logger.error(f"Error generating text via subprocess: {e}")
        return ""

def generate_image_subprocess(prompt: str, prefix: str = "post") -> str:
    """
    Generate an image using the 'ollama' command line tool.
    The image is saved directly to disk.
    """
    ts = timestamp()
    filename = f"{prefix}_{ts}.png"
    filepath = settings.IMAGES_DIR / filename

    logger.info(f"Generating image (subprocess) for prompt: {prompt}")
    try:
        with open(filepath, "wb") as f:
            subprocess.run(
                ["ollama", "run", settings.IMAGE_MODEL, prompt],
                stdout=f,
                check=True,
                timeout=300
            )
        logger.info(f"Image saved to {filepath}")
        return str(filepath)
    except subprocess.TimeoutExpired:
        logger.error("Image generation timed out (subprocess)")
        return ""
    except Exception as e:
        logger.error(f"Error generating image via subprocess: {e}")
        return ""

def generate_text(topic: str, extra_prompt: str = "") -> str:
    """
    Unified text generation – delegates to the appropriate implementation.
    Set OLLAMA_USE_REQUESTS=True in your .env to use HTTP requests (Docker),
    otherwise subprocess is used.
    """
    if settings.OLLAMA_USE_REQUESTS:
        return generate_text_requests(topic, extra_prompt)
    else:
        return generate_text_subprocess(topic, extra_prompt)

def generate_image(prompt: str, prefix: str = "post") -> str:
    """
    Unified image generation – delegates to the appropriate implementation.
    """
    if settings.OLLAMA_USE_REQUESTS:
        return generate_image_requests(prompt, prefix)
    else:
        return generate_image_subprocess(prompt, prefix)
