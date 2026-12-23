# Document Extraction Starter Kit — open source

This Python CLI sends a text file and a generic form prompt to an OpenAI-compatible model endpoint you configure, then prints structured JSON. The default endpoint is on your own computer. The model and model server are not included. Setup may require downloads.

Input must already be text. OCR and PDF parsing are not included. Model output may contain mistakes, omissions or parse errors, so review every result against the source. There is no guaranteed accuracy, review time, GDPR/RGPD certification or compliance guarantee. Verify your server, proxy and network configuration before processing real documents; the CLI has an explicit option that can send full text to a remote endpoint.

## Included

- `cli.py` — text-to-JSON CLI.
- `prompts/generic-form.txt` — generic form prompt.
- `examples/` — synthetic text forms for trying the CLI.
- `QUICKSTART.md` and `INSTALL.md` — setup and usage.

All files in this repository are MIT licensed; see [LICENSE](LICENSE).

## Quickstart

Use Python 3.9+ and a compatible local OpenAI-style chat completions server. For an Apple Silicon MLX example, see [INSTALL.md](INSTALL.md). In a new terminal:

```bash
python3 -m pip install -r requirements.txt
python3 cli.py --input examples/sample-registration-form.txt
```

The CLI uses `http://127.0.0.1:8080/v1/chat/completions` by default. Start your server before running it, or pass `--endpoint` for a different local address. Use `--output result.json` to save the JSON. See [QUICKSTART.md](QUICKSTART.md) for a complete first run.

## Pro profiles

The separately licensed [Document Extraction Starter Kit Pro](https://doc-extraction-kit.vercel.app/?utm_source=github&utm_medium=readme&utm_campaign=oss) is €79 one-time and adds profiles for invoices, contracts and clinic intake, plus 30 days of email support and a 14-day refund. Those profiles are licensed for internal use by one company and are not in this repository.
