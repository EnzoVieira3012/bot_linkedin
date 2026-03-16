import schedule
import time
import random
from collections import deque
from app.services.ollama_service import generate_text, generate_image
from app.services.linkedin_service import post_to_linkedin
from app.validators import is_text_valid
from app.utils.helpers import setup_logger

logger = setup_logger(__name__)

TECH_CATEGORIES = {
    "frontend": [
        "HTML", "CSS", "JavaScript", "React", "Next.js", "Vue.js", "Angular",
        "Svelte", "Tailwind CSS", "Bootstrap", "Material UI", "Shadcn UI"
    ],
    "backend": [
        "Node.js", "Express.js", "NestJS", "Fastify", "Python", "Django",
        "FastAPI", "Flask", "Java", "Spring Boot", "C#", "ASP.NET", "PHP",
        "Laravel", "Go", "Rust"
    ],
    "database_sql": [
        "PostgreSQL", "MySQL", "SQLite", "Microsoft SQL Server"
    ],
    "database_nosql": [
        "MongoDB", "Redis", "Cassandra", "Firebase Firestore"
    ],
    "orm": [
        "Prisma", "Sequelize", "TypeORM", "SQLAlchemy"
    ],
    "auth": [
        "JWT", "OAuth 2.0", "Auth0", "Firebase Authentication"
    ],
    "api": [
        "REST API", "GraphQL", "gRPC", "WebSockets"
    ],
    "devops": [
        "Docker", "Kubernetes", "AWS", "GCP", "Azure", "Vercel", "Netlify",
        "Railway", "Render"
    ],
    "tools": [
        "Git", "GitHub", "GitLab", "Jest", "PyTest", "Cypress"
    ],
    "stack": [
        "MERN Stack", "T3 Stack", "Python Stack (FastAPI, PostgreSQL, React)"
    ]
}

ANGLES = [
    "best practices",
    "common mistakes to avoid",
    "getting started tutorial",
    "advanced tips and tricks",
    "comparison with alternatives",
    "real-world use case",
    "performance optimization",
    "security considerations",
    "integration with other tools",
    "future trends and roadmap",
    "how to scale",
    "testing strategies",
    "debugging techniques",
    "architecture patterns",
    "deployment strategies"
]

HISTORY_SIZE = 20
recent_topics = deque(maxlen=HISTORY_SIZE)

def generate_unique_topic():
    """
    Generates a unique topic (technology + angle) not present in recent history.
    Returns a tuple: (full_topic, technology, angle)
    """
    attempts = 0
    max_attempts = 100
    while attempts < max_attempts:
        category = random.choice(list(TECH_CATEGORIES.keys()))
        tech = random.choice(TECH_CATEGORIES[category])
        angle = random.choice(ANGLES)
        topic = f"{tech}: {angle}"
        if topic not in recent_topics:
            recent_topics.append(topic)
            return topic, tech, angle
        attempts += 1
    category = random.choice(list(TECH_CATEGORIES.keys()))
    tech = random.choice(TECH_CATEGORIES[category])
    angle = random.choice(ANGLES)
    topic = f"{tech}: {angle}"
    recent_topics.append(topic)
    return topic, tech, angle

def daily_task():
    """Run once a day to generate and post content."""
    topic, tech, angle = generate_unique_topic()
    logger.info(f"Daily task started for topic: {topic}")

    text = generate_text(topic, extra_prompt=f"Write about {topic}. Focus on practical insights.")
    if not text:
        logger.error("Failed to generate text, aborting post.")
        return

    if not is_text_valid(text):
        logger.warning("Generated text contains forbidden words, aborting.")
        return

    image_prompts = [
        f"Professional illustration about {topic}, tech style",
        f"Abstract representation of {tech} concept: {angle}"
    ]
    image_paths = []
    for prompt in image_prompts:
        img_path = generate_image(prompt, prefix="post")
        if img_path:
            image_paths.append(img_path)

    success = post_to_linkedin(text, image_paths, target="profile")
    if success:
        logger.info("Daily task completed successfully.")
    else:
        logger.error("Daily task failed at posting stage.")

def start_scheduler():
    """Start the scheduler in a separate thread."""
    schedule.every().day.at("09:00").do(daily_task)
    logger.info("Scheduler started. Waiting for next run...")
    while True:
        schedule.run_pending()
        time.sleep(60)
