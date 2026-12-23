# Installation

This kit requires Python 3.9+, `requests`, and a compatible OpenAI-style chat completions server with a model you configure. The model and server are not included. The default endpoint is `http://127.0.0.1:8080/v1/chat/completions`.

## Reference setup: macOS with Apple Silicon

The source kit documented MLX on Apple Silicon as its reference setup. Hardware and model requirements depend on the model you choose; check its publisher's guidance and available disk space. Installing dependencies and the first model run may download files.

```bash
python3 -m pip install -r requirements.txt
python3 -m pip install mlx-lm
mlx_lm.server --model mlx-community/Qwen3.5-4B-MLX-8bit --port 8080
```

Keep the server running, then open a second terminal:

```bash
python3 cli.py --input examples/sample-registration-form.txt
```

Other local model servers may work if they expose a compatible chat completions endpoint. Set `DOC_EXTRACT_ENDPOINT` or pass `--endpoint` to select a different local address. The CLI refuses non-loopback hosts by default; `--unsafe-allow-remote-endpoint` explicitly permits sending the full input text elsewhere. Verify the server and proxy independently. A loopback default is not a GDPR/RGPD compliance guarantee.

The CLI accepts UTF-8 text files only; OCR and PDF parsing are not included. Review output against the source because values may be incorrect or missing, and JSON parsing can fail.
