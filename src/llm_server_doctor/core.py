import json
import time
import urllib.error
import urllib.request


def finding(rule, severity, message, remediation=None):
    return {"rule": rule, "severity": severity, "message": message, "remediation": remediation}


def fetch_json(url, timeout=10, payload=None):
    data = None if payload is None else json.dumps(payload).encode("utf-8")
    headers = {"Content-Type": "application/json"} if payload is not None else {}
    request = urllib.request.Request(url, data=data, headers=headers)
    started = time.time()
    try:
        with urllib.request.urlopen(request, timeout=timeout) as response:
            body = response.read().decode("utf-8", "replace")
            return {"ok": True, "status": response.status, "json": json.loads(body), "elapsed_seconds": time.time() - started}
    except urllib.error.HTTPError as exc:
        return {"ok": False, "status": exc.code, "error": str(exc), "elapsed_seconds": time.time() - started}
    except (urllib.error.URLError, TimeoutError, json.JSONDecodeError) as exc:
        return {"ok": False, "status": None, "error": str(exc), "elapsed_seconds": time.time() - started}


def check_models(base_url, timeout=10):
    result = fetch_json(base_url.rstrip("/") + "/models", timeout)
    findings = []
    models = []
    if not result["ok"]:
        findings.append(finding("LSD001", "error", "GET /models failed: {}".format(result.get("error") or result.get("status")), "Confirm the server is running and the /v1 base URL is correct."))
    else:
        body = result["json"]
        data = body.get("data") if isinstance(body, dict) else None
        if not isinstance(data, list):
            findings.append(finding("LSD002", "error", "/models response does not contain a data array", "Use an OpenAI-compatible model listing shape."))
        else:
            models = [x.get("id") for x in data if isinstance(x, dict) and x.get("id")]
            if not models:
                findings.append(finding("LSD003", "warning", "server returned an empty model list", "Load or configure a model before benchmarking."))
    return {"ok": not any(x["severity"] == "error" for x in findings), "models": models, "findings": findings, "elapsed_seconds": result.get("elapsed_seconds", 0)}


def check_chat(base_url, model, timeout=30):
    payload = {"model": model, "messages": [{"role":"user", "content":"Reply with the word ok."}], "max_tokens": 8, "temperature": 0, "stream": False}
    result = fetch_json(base_url.rstrip("/") + "/chat/completions", timeout, payload)
    findings = []
    content = None
    if not result["ok"]:
        findings.append(finding("LSD101", "error", "POST /chat/completions failed: {}".format(result.get("error") or result.get("status")), "Check model name, server logs and request schema compatibility."))
    else:
        try:
            content = result["json"]["choices"][0]["message"]["content"]
            if not isinstance(content, str):
                raise TypeError("content is not a string")
        except (KeyError, IndexError, TypeError):
            findings.append(finding("LSD102", "error", "chat response is not OpenAI-compatible", "Expected choices[0].message.content in the response."))
    return {"ok": not findings, "content": content, "findings": findings, "elapsed_seconds": result.get("elapsed_seconds", 0)}


def diagnose(base_url, model=None, timeout=10):
    models = check_models(base_url, timeout)
    report = {"base_url": base_url, "models_check": models, "findings": list(models["findings"])}
    if model:
        chat = check_chat(base_url, model, max(timeout, 30))
        report["chat_check"] = chat
        report["findings"].extend(chat["findings"])
    report["ok"] = not any(x["severity"] == "error" for x in report["findings"])
    return report
