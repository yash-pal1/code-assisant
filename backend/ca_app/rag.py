from typing import List, Dict, Tuple, Any

from sentence_transformers import SentenceTransformer
from transformers import AutoTokenizer, AutoModelForCausalLM
import torch

from backend.ca_app.config import get_settings
from backend.ca_app import vectorstore

settings = get_settings()
embedding_model = SentenceTransformer(settings.embedding_model)

tokenizer = AutoTokenizer.from_pretrained(settings.llm_model)
llm_model = AutoModelForCausalLM.from_pretrained(
    settings.llm_model,
    device_map="auto",  # tries GPU if available, otherwise CPU
)


def embed_text(text: str) -> List[float]:
    vec = embedding_model.encode(text, convert_to_numpy=True)
    return vec.tolist()


def retrieve_relevant_chunks(
        query: str,
        top_k: int = 5,
        filters: Dict[str, Any] | None = None,
):
    qemb = embed_text(query)
    return vectorstore.query_documents(qemb, top_k=top_k, filters=filters)


def build_prompt(query: str, chunks: List[Tuple[str, Dict[str, Any]]]) -> str:
    if not chunks:
        context_block = "(No relevant snippets found.)"
    else:
        parts = []
        for i, (doc, meta) in enumerate(chunks):
            repo = meta.get("repo_name", "unknown")
            path = meta.get("file_path", "")
            parts.append(f"[{i + 1}] File: {path} | Repo: {repo}\n{doc}")
        context_block = "\n\n".join(parts)

    return f"""
You are an expert software engineer.

CONTEXT:
{context_block}

QUESTION:
{query}

INSTRUCTIONS:
- Use ONLY the context if possible.
- If it is not available, reply: "I do not see this clearly in the provided code context."
- Do NOT repeat the question.
- Do NOT repeat the context.
- Provide a concise, correct answer.

ANSWER:
""".strip()


def generate_answer(prompt: str) -> str:
    device = llm_model.device

    inputs = tokenizer(
        prompt,
        return_tensors="pt",
        truncation=True,
        max_length=2048,
    ).to(device)

    with torch.no_grad():
        output_ids = llm_model.generate(
            **inputs,
            max_new_tokens=512,
            temperature=0.3,
            do_sample=False,
        )

    full_text = tokenizer.decode(output_ids[0], skip_special_tokens=True)

    return full_text


def rag_answer(
        query: str,
        top_k: int = 5,
        filters: Dict[str, Any] | None = None,
):
    chunks = retrieve_relevant_chunks(query, top_k=top_k, filters=filters)
    prompt = build_prompt(query, chunks)
    answer = generate_answer(prompt)
    return answer, chunks
