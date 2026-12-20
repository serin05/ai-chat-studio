"""FastAPI streaming AI backend with SQLite persistence."""

import json
import os
from pathlib import Path

import requests
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse, StreamingResponse
from pydantic import BaseModel

try:
    from backend.database import clear_messages, init_db, load_messages, save_message
except ImportError:
    from database import clear_messages, init_db, load_messages, save_message

ROOT_DIR = Path(__file__).resolve().parent.parent
ENV_FILE = ROOT_DIR / ".env"
FRONTEND_INDEX = ROOT_DIR / "frontend" / "index.html"


def _load_env_file(env_path: Path) -> None:
    """Load key=value pairs from .env using python-dotenv if available, with a safe fallback."""
    try:
        from dotenv import load_dotenv

        load_dotenv(env_path)
        return
    except ImportError:
        pass

    if not env_path.exists():
        return
    for raw_line in env_path.read_text(encoding="utf-8").splitlines():
        line = raw_line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, value = line.split("=", 1)
        os.environ.setdefault(key.strip(), value.strip().strip('"').strip("'"))


_load_env_file(ENV_FILE)

DEEPSEEK_API_KEY = os.getenv("DEEPSEEK_API_KEY", "").strip()
DEEPSEEK_MODEL = os.getenv("DEEPSEEK_MODEL", "deepseek-chat").strip()
DEEPSEEK_URL = os.getenv(
    "DEEPSEEK_URL", "https://api.deepseek.com/chat/completions"
).strip()
SYSTEM_PROMPT = {"role": "system", "content": "你是一个简洁友好的 AI 助手。"}

app = FastAPI(title="AI Chat Studio API", version="0.1.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)

init_db()


class ChatInput(BaseModel):
    message: str


@app.get("/")
def serve_frontend():
    """Serve the built-in web UI directly at the root URL."""
    if FRONTEND_INDEX.exists():
        return FileResponse(FRONTEND_INDEX)
    return {"status": "ok", "docs": "/docs"}


@app.post("/chat/stream")
def chat_stream(req: ChatInput):
    """Stream LLM tokens to the browser in real time and persist completed turns."""
    db_rows = load_messages()
    messages = [SYSTEM_PROMPT]
    for row in db_rows:
        messages.append({"role": row["role"], "content": row["content"]})
    messages.append({"role": "user", "content": req.message})

    def generate():
        if not DEEPSEEK_API_KEY or DEEPSEEK_API_KEY == "your_deepseek_api_key_here":
            yield "⚠️ 请先在项目根目录的 .env 文件中配置有效的 DEEPSEEK_API_KEY。"
            return

        headers = {
            "Authorization": f"Bearer {DEEPSEEK_API_KEY}",
            "Content-Type": "application/json",
        }
        payload = {
            "model": DEEPSEEK_MODEL,
            "messages": messages,
            "stream": True,
        }
        full_reply = ""

        try:
            with requests.post(
                DEEPSEEK_URL,
                headers=headers,
                json=payload,
                stream=True,
                timeout=60,
            ) as res:
                if res.status_code != 200:
                    yield f"⚠️ 模型接口返回错误，状态码：{res.status_code}"
                    return

                for line in res.iter_lines(decode_unicode=True):
                    if not line or not line.startswith("data: "):
                        continue
                    chunk_str = line[6:].strip()
                    if chunk_str == "[DONE]":
                        break
                    chunk_data = json.loads(chunk_str)
                    delta = chunk_data["choices"][0].get("delta", {})
                    piece = delta.get("content") or ""
                    if piece:
                        full_reply += piece
                        yield piece

            if full_reply:
                save_message("user", req.message)
                save_message("assistant", full_reply)

        except requests.RequestException:
            yield "\n⚠️ 网络请求出错，请检查网络连接！"

    return StreamingResponse(generate(), media_type="text/plain; charset=utf-8")


@app.get("/history")
def get_history():
    """Return all persisted conversation turns."""
    db_rows = load_messages()
    return {"count": len(db_rows), "messages": db_rows}


@app.delete("/history")
def delete_history():
    """Clear all stored conversation turns."""
    clear_messages()
    return {"success": True, "msg": "历史记录已清空"}
