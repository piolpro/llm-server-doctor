# llm-server-doctor

Diagnose local OpenAI-compatible LLM servers, endpoints, models, streaming behavior and capability mismatches.

![CI](https://github.com/piolpro/llm-server-doctor/actions/workflows/ci.yml/badge.svg)
![Python](https://img.shields.io/badge/python-3.9%2B-blue)
![License](https://img.shields.io/badge/license-MIT-green)

`llm-server-doctor` answers the practical questions that waste local-AI debugging time: is the server reachable, does `/v1/models` work, does chat completion parse, does streaming emit SSE, and which compatibility assumption failed?

## Features

- OpenAI-compatible `/models` and chat-completion probes
- Streaming SSE validation
- Structured findings with severity and remediation hints
- Timeouts and concise JSON reports
- Useful with llama.cpp, Ollama, LM Studio, vLLM and proxies

## Install

```bash
pip install .
```

For development, clone the repository and run it directly:

```bash
python -m pip install -e .
```

## Quick start

```bash
llm-server-doctor check http://127.0.0.1:8080/v1 --model local
llm-server-doctor models http://127.0.0.1:8080/v1
```

## Test

```bash
python -m unittest discover -s tests -v
```

The core library uses only the Python standard library unless explicitly documented otherwise.

## License

MIT. See [LICENSE](LICENSE).
