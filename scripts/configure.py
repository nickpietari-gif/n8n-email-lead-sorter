#!/usr/bin/env python3
"""Interactive configurator for Email Lead Sorter.

Creates or updates config/config.json:
  - asks for company and language settings,
  - asks Gemini which models are available for your API key,
  - lets you choose a model and checks that it answers.

The API key is used only while the script runs. It is never saved.
Usage (from the repository folder):  python3 scripts/configure.py
"""

import getpass
import json
import os
import sys
import urllib.error
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
EXAMPLE_PATH = ROOT / "config" / "config.example.json"
CONFIG_PATH = ROOT / "config" / "config.json"


def load_json(path):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def ask(question, default):
    """Ask a question; Enter keeps the default value."""
    answer = input(f"{question} [{default}]: ").strip()
    return answer if answer else default


def ask_number(question, default, cast):
    while True:
        answer = ask(question, default)
        try:
            return cast(answer)
        except ValueError:
            print("  Please enter a number.")


def api_request(url, api_key, body=None, timeout=30):
    """GET (body is None) or POST JSON to the Gemini API. Returns parsed JSON."""
    data = json.dumps(body).encode("utf-8") if body is not None else None
    request = urllib.request.Request(url, data=data, method="POST" if data else "GET")
    # The key goes in a header, not in the URL, so it does not end up in logs
    request.add_header("x-goog-api-key", api_key)
    request.add_header("Content-Type", "application/json")
    with urllib.request.urlopen(request, timeout=timeout) as response:
        return json.loads(response.read().decode("utf-8"))


def list_text_models(base_url, api_key):
    """Return names of models that support generateContent, e.g. 'gemini-3.5-flash-lite'."""
    result = api_request(f"{base_url}/models?pageSize=1000", api_key)
    names = []
    for model in result.get("models", []):
        if "generateContent" in model.get("supportedGenerationMethods", []):
            name = model.get("name", "").removeprefix("models/")
            if name.startswith("gemini"):
                names.append(name)
    return sorted(names)


def check_model(base_url, model, api_key):
    """Send a tiny request to make sure the model really answers."""
    body = {"contents": [{"role": "user", "parts": [{"text": "Reply with one word: OK"}]}]}
    result = api_request(f"{base_url}/models/{model}:generateContent", api_key, body)
    return result["candidates"][0]["content"]["parts"][0]["text"].strip()


def choose_model(base_url, current):
    api_key = os.environ.get("GEMINI_API_KEY") or getpass.getpass(
        "Gemini API key (input is hidden, it is NOT saved; Enter = skip): "
    ).strip()
    if not api_key:
        print("  Skipped. Model stays:", current)
        return current

    try:
        models = list_text_models(base_url, api_key)
    except urllib.error.HTTPError as error:
        print(f"  Could not get the model list: HTTP {error.code}. Check the key. Model stays: {current}")
        return current
    except urllib.error.URLError as error:
        print(f"  No connection to Gemini API ({error.reason}). Model stays: {current}")
        return current

    if not models:
        print("  The API returned no Gemini models. Model stays:", current)
        return current

    print("\nAvailable models:")
    for number, name in enumerate(models, start=1):
        mark = "  <- current" if name == current else ""
        print(f"  {number:2}. {name}{mark}")

    while True:
        answer = input(f"Model number (Enter = keep {current}): ").strip()
        if not answer:
            model = current
            break
        if answer.isdigit() and 1 <= int(answer) <= len(models):
            model = models[int(answer) - 1]
            break
        print(f"  Enter a number from 1 to {len(models)}.")

    print(f"Checking that {model} answers...")
    try:
        print("  Model says:", check_model(base_url, model, api_key))
    except (urllib.error.HTTPError, urllib.error.URLError, KeyError, IndexError) as error:
        print(f"  Warning: test request failed ({error}). The model is saved anyway, check it in n8n.")
    return model


def main():
    if not EXAMPLE_PATH.exists():
        sys.exit(f"Not found: {EXAMPLE_PATH}. Run this script inside the project folder.")

    # Start from the current config if it exists, otherwise from the example
    source = CONFIG_PATH if CONFIG_PATH.exists() else EXAMPLE_PATH
    config = load_json(source)
    print(f"Email Lead Sorter configurator. Current values from: {source.name}")
    print("Press Enter to keep the value in [brackets].\n")

    company = config["company"]
    company["name"] = ask("Company name", company["name"])
    company["business_type"] = ask("What the company does", company["business_type"])
    company["reply_signature"] = ask("Signature in reply drafts", company["reply_signature"])

    language = config["language"]
    language["summary"] = ask("Language of the summary column", language["summary"])
    language["reply"] = ask("Reply language ('auto' = same as the email)", language["reply"])

    config["email"]["max_body_chars"] = ask_number(
        "Max email characters sent to AI", config["email"]["max_body_chars"], int
    )

    llm = config["llm"]
    llm["temperature"] = ask_number("Temperature (0 = strict, 1 = creative)", llm["temperature"], float)
    llm["timeout_seconds"] = ask_number("AI request timeout, seconds", llm["timeout_seconds"], int)
    print()
    llm["model"] = choose_model(llm["base_url"], llm["model"])

    with open(CONFIG_PATH, "w", encoding="utf-8") as f:
        json.dump(config, f, indent=2, ensure_ascii=False)
        f.write("\n")
    print(f"\nSaved: {CONFIG_PATH}")
    print("n8n reads it on every run, no restart needed.")


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\nCancelled. Nothing was saved.")
