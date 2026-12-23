#!/usr/bin/env python3
"""Document Extraction Starter Kit — MIT CLI and generic form profile.

Sends text to an operator-configured OpenAI-compatible model endpoint and
prints parsed JSON. The default endpoint is loopback; explicit opt-in permits
remote endpoints. The reference local MLX setup needs no provider API key.
"""
import argparse
import json
import os
import sys
from pathlib import Path
from urllib.parse import urlparse

import requests

DEFAULT_ENDPOINT = os.environ.get(
    "DOC_EXTRACT_ENDPOINT", "http://127.0.0.1:8080/v1/chat/completions"
)
DEFAULT_SCHEMA = Path(__file__).parent / "prompts" / "generic-form.txt"

# Default loopback boundary. Explicit opt-in permits remote endpoints.
# Do not widen this list.
LOCAL_HOSTS = {"127.0.0.1", "localhost", "::1"}


def validate_endpoint(endpoint: str, allow_remote: bool = False) -> "str | None":
    """Return an error message if the endpoint must be rejected, else None."""
    try:
        parsed = urlparse(endpoint)
    except ValueError:
        return f"invalid endpoint URL: {endpoint!r}"
    if parsed.scheme not in {"http", "https"}:
        return f"unsupported endpoint scheme {parsed.scheme!r} (use http/https)"
    host = (parsed.hostname or "").lower()
    if not host:
        return f"endpoint has no host: {endpoint!r}"
    if host in LOCAL_HOSTS:
        return None
    if not allow_remote:
        return (
            f"REFUSED: endpoint host {host!r} is not local ({', '.join(sorted(LOCAL_HOSTS))}).\n"
            "The default configuration requires a loopback model endpoint.\n"
            "If you truly intend to send full document text to a remote server,\n"
            "re-run with --unsafe-allow-remote-endpoint."
        )
    return None


def parse_model_json(content: str) -> dict:
    """Parse a JSON object returned bare or inside a Markdown JSON fence."""
    candidates = [content.strip()]
    stripped = content.strip()
    if stripped.startswith("```") and stripped.endswith("```"):
        fenced = stripped[3:-3].strip()
        if fenced.lower().startswith("json"):
            fenced = fenced[4:].lstrip()
        candidates.append(fenced)

    for candidate in candidates:
        try:
            value = json.loads(candidate)
        except json.JSONDecodeError:
            continue
        if isinstance(value, dict):
            return value

    return {"_raw_model_output": content, "_parse_error": True}


def extract(document_text: str, schema_prompt: str, endpoint: str) -> dict:
    payload = {
        "messages": [
            {"role": "system", "content": schema_prompt},
            {"role": "user", "content": document_text},
        ],
        # Thinking models can consume the entire bounded output budget in
        # `reasoning` and return no final `content`. Extraction needs the
        # schema-conforming answer, not an internal reasoning trace.
        "chat_template_kwargs": {"enable_thinking": False},
        # Leave room for a complete JSON object after disabling thinking.
        "max_tokens": 1536,
        "temperature": 0.0,
    }
    resp = requests.post(endpoint, json=payload, timeout=60)
    resp.raise_for_status()
    data = resp.json()
    message = data["choices"][0]["message"]
    content = message.get("content")
    if not content:
        raise ValueError("local model returned no final content")
    return parse_model_json(content)


def main() -> int:
    parser = argparse.ArgumentParser(description="Text-to-JSON extraction with an operator-configured model endpoint.")
    parser.add_argument("--input", required=True, help="Path to a text file containing the document content.")
    parser.add_argument("--schema", default=str(DEFAULT_SCHEMA), help="Path to the extraction prompt/schema file.")
    parser.add_argument("--endpoint", default=DEFAULT_ENDPOINT, help="OpenAI-compatible chat-completions endpoint (loopback by default).")
    parser.add_argument(
        "--unsafe-allow-remote-endpoint",
        action="store_true",
        help=(
            "DANGEROUS: allow a non-local --endpoint. Full document text will be "
            "sent to that server, bypassing the default loopback restriction."
        ),
    )
    parser.add_argument("--output", default=None, help="Optional path to write JSON output (default: stdout only).")
    args = parser.parse_args()

    endpoint_error = validate_endpoint(args.endpoint, allow_remote=args.unsafe_allow_remote_endpoint)
    if endpoint_error:
        print(f"error: {endpoint_error}", file=sys.stderr)
        return 3
    if args.unsafe_allow_remote_endpoint:
        host = urlparse(args.endpoint).hostname or ""
        if host.lower() not in LOCAL_HOSTS:
            print(
                "WARNING: --unsafe-allow-remote-endpoint is set. The full document "
                f"text WILL be sent to remote host {host!r}. This is NOT local-only "
                "operation.",
                file=sys.stderr,
            )

    input_path = Path(args.input)
    if not input_path.exists():
        print(f"error: input file not found: {input_path}", file=sys.stderr)
        return 1

    document_text = input_path.read_text(encoding="utf-8")
    schema_path = Path(args.schema)
    schema_prompt = schema_path.read_text(encoding="utf-8")

    try:
        result = extract(document_text, schema_prompt, args.endpoint)
    except requests.exceptions.ConnectionError:
        print(
            f"error: could not reach the local model server at {args.endpoint} — "
            "start one first (see INSTALL.md, Step 2)",
            file=sys.stderr,
        )
        return 2
    except (KeyError, IndexError, TypeError, ValueError) as exc:
        print(f"error: invalid response from local model server: {exc}", file=sys.stderr)
        return 4

    output_json = json.dumps(result, indent=2, ensure_ascii=False)
    print(output_json)
    if args.output:
        Path(args.output).write_text(output_json, encoding="utf-8")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
