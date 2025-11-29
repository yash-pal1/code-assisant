from fastapi import APIRouter, HTTPException
import traceback
from pathlib import Path
import uuid

from git import Repo
from langchain_text_splitters import RecursiveCharacterTextSplitter

from backend.ca_app.models import (
    ChatRequest,
    ChatResponse,
    RetrievedChunk,
    IngestGithubRequest,
)
from backend.ca_app.rag import rag_answer, embed_text
from backend.ca_app.vectorstore import add_documents

router = APIRouter()

splitter = RecursiveCharacterTextSplitter(
    chunk_size=800,
    chunk_overlap=100,
)

CODE_EXT = [
    ".py", ".js", ".ts", ".tsx", ".jsx",
    ".java", ".go", ".rs", ".cpp", ".c", ".cs", ".php"
]


@router.post("/chat", response_model=ChatResponse)
def chat(request: ChatRequest):
    try:
        answer, chunks = rag_answer(
            request.message,
            request.top_k,
            request.filters,
        )
        ctx = [RetrievedChunk(content=d, metadata=m) for d, m in chunks]
        return ChatResponse(answer=answer, context=ctx)
    except Exception as e:
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/ingest/github")
def ingest_repo(req: IngestGithubRequest):
    repo_name = req.repo_name or req.repo_url.rstrip("/").split("/")[-1].replace(".git", "")
    base_dir = Path("data/github_repos")
    base_dir.mkdir(parents=True, exist_ok=True)

    repo_dir = base_dir / repo_name

    if not repo_dir.exists():
        Repo.clone_from(req.repo_url, repo_dir)

    files = [
        p for p in repo_dir.rglob("*")
        if p.is_file() and p.suffix.lower() in CODE_EXT
    ]

    ids, docs, embeds, metas = [], [], [], []

    for fp in files:
        try:
            content = fp.read_text(encoding="utf-8", errors="ignore")
        except Exception:
            continue

        chunks = splitter.split_text(content)

        for ch in chunks:
            cid = str(uuid.uuid4())
            ids.append(cid)
            docs.append(ch)
            embeds.append(embed_text(ch))
            metas.append({
                "repo_name": repo_name,
                "file_path": str(fp.relative_to(repo_dir)),
                "source": "github",
            })

    add_documents(ids, docs, embeds, metas)

    return {"status": "ok", "repo": repo_name, "files": len(files), "chunks": len(docs)}
