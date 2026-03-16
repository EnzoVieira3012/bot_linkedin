import os
from pathlib import Path
from dotenv import load_dotenv

load_dotenv()

class Settings:
    BASE_DIR = Path(__file__).parent.parent
    POSTS_DIR = BASE_DIR / "posts" / "text"
    IMAGES_DIR = BASE_DIR / "posts" / "images"

    POSTS_DIR.mkdir(parents=True, exist_ok=True)
    IMAGES_DIR.mkdir(parents=True, exist_ok=True)

    LINKEDIN_EMAIL = os.getenv("LINKEDIN_EMAIL", "")
    LINKEDIN_PASSWORD = os.getenv("LINKEDIN_PASSWORD", "")
    LINKEDIN_COMPANY_ID = os.getenv("LINKEDIN_COMPANY_ID", "")

    FORBIDDEN_WORDS = [
        "hack", "hacker", "hacking", "hackear", "invade", "invasion",
        "bypass", "exploit", "zero day", "crack", "cracking",
        "privilege escalation", "backdoor", "rootkit", "keylogger",
        "payload", "reverse shell", "shell reversa",
        "malware", "virus", "trojan", "spyware", "adware", "worm",
        "ransomware", "botnet", "cryptominer", "stealer", "dropper",
        "malicious code", "malicious script",
        "steal password", "steal credentials", "credential harvesting",
        "credential stuffing", "dump database", "password dump",
        "data leak", "data breach", "exfiltrate data",
        "phishing", "fake login", "fake page", "scam", "fraud",
        "social engineering", "spoofing", "email spoofing",
        "credit card fraud", "carding", "bank fraud", "money laundering",
        "ddos", "dos attack", "flood attack", "syn flood", "udp flood",
        "ping flood", "botnet attack", "take down site",
        "crack software", "pirated software", "keygen", "license bypass",
        "illegal activity", "cybercrime", "dark web", "illegal market",
        "sql injection", "xss", "cross site scripting", "csrf",
        "command injection", "directory traversal", "path traversal",
        "remote code execution", "rce", "buffer overflow",
        "spam", "mass spam", "spam bot", "aggressive scraping",
        "illegal scraping", "private data scraping"
    ]

    MAX_POST_LENGTH = int(os.getenv("MAX_POST_LENGTH", 2800))
    MAX_IMAGES_PER_POST = int(os.getenv("MAX_IMAGES_PER_POST", 2))

    TEXT_MODEL = os.getenv("TEXT_MODEL", "llama2")
    IMAGE_MODEL = os.getenv("IMAGE_MODEL", "stable-diffusion")

    OLLAMA_USE_REQUESTS = os.getenv("OLLAMA_USE_REQUESTS", "False").lower() == "true"

settings = Settings()
