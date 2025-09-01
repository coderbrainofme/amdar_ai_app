import os
from typing import Dict, List


def _fallback_answer(query: str, retrieved_schemes: List[Dict]) -> str:
    lines = [
        "Here are the most relevant schemes I found:",
    ]
    for i, s in enumerate(retrieved_schemes, 1):
        lines.append(f"\n{i}. {s.get('title','')}")
        if s.get("description"):
            lines.append(f"   Summary: {s['description']}")
        if s.get("eligibility"):
            lines.append(f"   Eligibility: {s['eligibility']}")
        if s.get("benefits"):
            lines.append(f"   Benefits: {s['benefits']}")
        if s.get("documents"):
            lines.append(f"   Documents: {s['documents']}")
        if s.get("how_to_apply"):
            lines.append(f"   How to apply: {s['how_to_apply']}")

    lines.append("\nReply is based on available scheme data. For more details or to apply, use the official portals or local office.")
    return "\n".join(lines)


def generate_answer(query: str, retrieved_schemes: List[Dict], history: List[Dict]) -> str:
    # Optional: Use OpenAI if configured, else deterministic template
    api_key = os.getenv("OPENAI_API_KEY")
    if api_key:
        try:
            from openai import OpenAI  # type: ignore

            client = OpenAI(api_key=api_key)
            context_bits = []
            for s in retrieved_schemes:
                context_bits.append(
                    "\n".join(
                        [
                            f"Title: {s.get('title','')}",
                            f"Description: {s.get('description','')}",
                            f"Eligibility: {s.get('eligibility','')}",
                            f"Benefits: {s.get('benefits','')}",
                            f"Documents: {s.get('documents','')}",
                            f"How to apply: {s.get('how_to_apply','')}",
                        ]
                    )
                )

            sys_prompt = (
                "You are a helpful assistant for citizens in Maharashtra seeking information about government schemes. "
                "Answer clearly and concisely based only on the provided scheme context. "
                "If not sure, say so and suggest how to verify via official portals or local offices."
            )
            messages = (
                [{"role": "system", "content": sys_prompt}] + history +
                [
                    {
                        "role": "user",
                        "content": f"User question: {query}\n\nContext:\n" + "\n\n".join(context_bits),
                    }
                ]
            )

            # Model name may vary; adjust as needed
            resp = client.chat.completions.create(
                model="gpt-4o-mini",
                messages=messages,
                temperature=0.2,
            )
            return resp.choices[0].message.content or _fallback_answer(query, retrieved_schemes)
        except Exception:
            # Fallback if OpenAI not installed/available
            return _fallback_answer(query, retrieved_schemes)

    # Deterministic answer without external API
    return _fallback_answer(query, retrieved_schemes)

