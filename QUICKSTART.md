# Quickstart

You need Python 3.9+, `requests`, and a compatible local model server configured by you. The server and model are not included. The reference Apple Silicon setup is in [INSTALL.md](INSTALL.md).

1. Install the CLI dependency:

   ```bash
   python3 -m pip install -r requirements.txt
   ```

2. Start your local OpenAI-compatible chat completions server on port 8080. Keep it running in its own terminal. The first run may download model weights.

3. In a second terminal, run:

   ```bash
   python3 cli.py --input examples/sample-registration-form.txt
   ```

4. To process your own form, save its text as a UTF-8 file and pass it with `--input`. To save the result, add `--output result.json`. For another local server port, set `DOC_EXTRACT_ENDPOINT` to its chat completions URL or pass `--endpoint`.

Review every output field against the original text. Output can be wrong, missing or unparseable. Only use real documents after checking your model server and privacy setup. The CLI has no OCR or PDF parser.
