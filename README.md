# Python LinkedIn Bot

Automated LinkedIn posting bot that generates professional tech content using AI (Ollama) and publishes it to your profile or company page. Features infinite topic generation, image creation, scheduling, and content filtering.

Developed by **[Enzo Vieira](https://github.com/EnzoVieira3012)** – Full Stack Developer (eSoluções – Software & Tecnologia)

---

## 🌐 Access

| Environment | URL | Swagger Docs |
|-------------|-----|--------------|
| Local | `http://localhost:8000` | `http://localhost:8000/docs` |
| Production (example) | `https://your-domain.com` | `https://your-domain.com/docs` |

> The interactive Swagger documentation is available by default (no authentication required). You can explore all endpoints directly from your browser.

---

## 📋 About the Project

This bot automates the creation and publishing of LinkedIn posts for developers and tech companies. It integrates:

- **AI text generation** using Ollama (LLaMA, Mistral, etc.)
- **AI image generation** using Stable Diffusion or similar models
- **Selenium automation** to post on LinkedIn (profile or company page)
- **Daily scheduler** with infinite topic variations (technology + angle)
- **Content filtering** – blocks posts containing forbidden keywords
- **Test endpoint** – generate content without publishing

The bot is built with **FastAPI**, runs as a background service, and can be deployed via Docker.

---

## 🚀 Technologies Used

- **FastAPI** – Web framework for the API
- **Uvicorn** – ASGI server
- **Pydantic** – Data validation
- **Selenium** – Browser automation for LinkedIn
- **WebDriver Manager** – Automatic ChromeDriver management
- **Schedule** – In‑memory task scheduler
- **Requests** / **Subprocess** – Communication with Ollama
- **Python‑Dotenv** – Environment configuration
- **Docker** – Containerization (includes Chrome)

---

## 📁 Project Structure (Detailed)

```
bot_linkedin/
├── app/
│   ├── __init__.py
│   ├── main.py                         # FastAPI app, scheduler thread
│   ├── config.py                        # Settings from .env
│   ├── models.py                         # Pydantic models (PostRequest, PostResponse)
│   ├── validators.py                      # Forbidden words filter
│   ├── routes/
│   │   ├── __init__.py
│   │   ├── health.py                       # HEAD /health
│   │   └── posts.py                         # POST /posts/create, POST /posts/generate-only
│   ├── services/
│   │   ├── __init__.py
│   │   ├── ollama_service.py                 # Text/image generation (requests/subprocess)
│   │   ├── linkedin_service.py                # Selenium posting (profile/company)
│   │   └── scheduler_service.py                # Daily infinite topic generation
│   └── utils/
│       ├── __init__.py
│       └── helpers.py                          # Logger, timestamp
├── docker/
│   ├── Dockerfile
│   └── docker-compose.yml
├── posts/                                   # Generated content
│   ├── images/
│   └── text/
├── .env.example
├── .gitignore
├── LICENSE
├── README.md
└── requirements.txt
```

---

## ⚙️ Setup

### Prerequisites

- **Python 3.11+** (if running locally)
- **Ollama** installed and running with desired models (e.g., `llama2`, `stable-diffusion`)
- **Google Chrome** (for Selenium; included in Docker)
- **LinkedIn account** (credentials for the bot)

### Step‑by‑Step

1. **Clone the repository**:
   ```bash
   git clone https://github.com/EnzoVieira3012/bot_linkedin.git
   cd bot_linkedin
   ```

2. **Create a `.env` file** from the example:
   ```bash
   cp .env.example .env
   ```

3. **Edit the `.env` file** with your credentials and preferences:

   | Variable | Description | Example |
   |----------|-------------|---------|
   | `LINKEDIN_EMAIL` | Your LinkedIn email | `user@example.com` |
   | `LINKEDIN_PASSWORD` | Your LinkedIn password | `yourpassword` |
   | `LINKEDIN_COMPANY_ID` | (Optional) Company ID for posting as a page | `12345678` |
   | `MAX_POST_LENGTH` | Max characters for generated text | `2800` |
   | `MAX_IMAGES_PER_POST` | Max images to attach | `2` |
   | `TEXT_MODEL` | Ollama model for text | `llama2` |
   | `IMAGE_MODEL` | Ollama model for images | `stable-diffusion` |
   | `OLLAMA_USE_REQUESTS` | Use HTTP API (`True`) or subprocess (`False`) | `False` (set `True` for Docker) |

   > **Important:** `OLLAMA_USE_REQUESTS=True` is required when running inside Docker to connect to the host’s Ollama via `host.docker.internal:11434`.

4. **Install dependencies** (local):
   ```bash
   pip install -r requirements.txt
   ```

5. **Start the server**:
   ```bash
   uvicorn app.main:app --reload
   ```

   The API will be available at `http://localhost:8000`.

---

## 📚 API Endpoints

### Health Check

#### `HEAD /health`

Returns HTTP 200 if the service is alive. No body.

---

### Posts

All endpoints accept and return JSON.

#### `POST /posts/create`

Generates text + images and publishes to LinkedIn.

**Request body (JSON):**
```json
{
  "topic": "Docker",
  "extra_prompt": "Focus on practical examples",
  "target": "profile"        // "profile" or "company"
}
```

- `topic` – required
- `extra_prompt` – optional (additional instructions for the AI)
- `target` – optional, defaults to `"profile"`. Use `"company"` to post as a page (requires `LINKEDIN_COMPANY_ID` in `.env`).

**Response (200 OK):**
```json
{
  "text": "Generated post content...",
  "images": ["posts/images/post_0_20250316_120000.png", "posts/images/post_1_20250316_120001.png"],
  "status": "posted"   // "posted", "blocked", or "error"
}
```

- `status: "blocked"` means the text contained forbidden words (no post was attempted).
- `status: "error"` means posting failed (check logs).

#### `POST /posts/generate-only`

Same as above but does **not** publish to LinkedIn. Useful for testing.

**Request body:** same as `/create`

**Response (200 OK):**
```json
{
  "text": "...",
  "images": ["..."],
  "status": "generated"
}
```

---

## 🔁 Scheduler (Automatic Daily Posts)

The bot runs a background thread that posts once a day at **09:00** (local time of the server). It uses an **infinite topic generator** that combines:

- A **technology** from a predefined list (frontend, backend, databases, DevOps, etc.)
- An **angle** (e.g., "best practices", "getting started tutorial", "performance optimization")

Topics are stored in a **history deque** to avoid repeating the same combination in the last 20 posts. The generated text and images are then posted to your LinkedIn **profile** (hard‑coded as `target="profile"`).

### Topic Generation Example

```
React: best practices
Docker: common mistakes to avoid
PostgreSQL: performance optimization
MERN Stack: deployment strategies
...
```

With ~60 technologies × 15 angles = **900 unique combinations**, plus the AI's inherent variability, the bot can run for years without repeating content.

---

## 🛡️ Content Filtering

Forbidden words and phrases are defined in `config.py` under `FORBIDDEN_WORDS`. The validator uses regex with word boundaries for single words and simple substring matching for phrases. If a generated text contains any forbidden term, the post is **blocked** (status `"blocked"` in the response and no LinkedIn action).

You can extend the list as needed.

---

## 🐳 Docker Deployment

The project includes a `Dockerfile` and `docker-compose.yml` for easy containerization.

1. **Build and run with Docker Compose**:
   ```bash
   cd docker
   docker-compose up --build
   ```

   This will:
   - Build the image with Chrome and ChromeDriver
   - Mount the `posts/` directory for persistent storage
   - Pass your `.env` variables
   - Expose port 8000

2. **Environment inside the container**:
   - `OLLAMA_USE_REQUESTS` should be `True` to reach the host's Ollama at `http://host.docker.internal:11434`.
   - Ensure Ollama is running on your host machine.

---

## 🔗 Important Notes

- **Headless Chrome** – Selenium runs in headless mode. The options `--no-sandbox`, `--disable-dev-shm-usage` are essential for Docker environments.
- **Ollama timeouts** – Text generation is set to 120s, image generation to 300s. Adjust if your hardware is slower.
- **Company posts** – The bot attempts to click the share button on the company page. LinkedIn’s UI may change; if posting fails, check the logs and update selectors if necessary.
- **Scheduler** – The scheduler runs in a daemon thread, so it stops when the main process terminates. For production, consider using an external scheduler (e.g., cron) or a persistent task queue.

---

## 🧪 Testing Without Posting

Use the `/posts/generate-only` endpoint to verify that text and images are generated correctly. You can inspect the generated files in the `posts/images/` directory.

---

## 👥 Author & Contact

**Enzo Vieira**  
- GitHub: [EnzoVieira3012](https://github.com/EnzoVieira3012)  
- Email: [enzovieira.trabalho@outlook.com](mailto:enzovieira.trabalho@outlook.com)  
- LinkedIn: [enzovieiratrabalho](https://www.linkedin.com/in/enzovieiratrabalho/)  

Project repository: [github.com/EnzoVieira3012/bot_linkedin](https://github.com/EnzoVieira3012/bot_linkedin.git)

---

## 📄 License

This project is licensed under a **Custom Non‑Commercial Open Source License**.  
See the [LICENSE](LICENSE) file for details.

**Copyright (c) 2026 EnzoVieira3012**  
All rights reserved. Commercial use is strictly prohibited without explicit written permission.

---

**Built with ❤️ by Enzo Vieira** – Automate your LinkedIn presence like a pro.