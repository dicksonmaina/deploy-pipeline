#!/usr/bin/env python3
"""
github_deploy_hook.py - Listens for GitHub push webhooks, triggers
deploy.sh accordingly. Runs on your WSL box, reachable via Tailscale
(same pattern as jarvis-whatsapp's Flask handler). Free, no billing.

Flow:
    kilocode pushes to GitHub -> GitHub fires webhook -> this listens
    on :5050/webhook -> verifies signature -> git pull -> deploy.sh

Setup:
    export GITHUB_WEBHOOK_SECRET="<random string, same one you set in GitHub>"
    python3 github_deploy_hook.py

GitHub side (per repo):
    Settings -> Webhooks -> Add webhook
    Payload URL: http://<tailscale-ip>:5050/webhook
    Content type: application/json
    Secret: <same value as GITHUB_WEBHOOK_SECRET>
    Events: just "push"

Map each repo to a site name + local clone path below.
"""

import os
import hmac
import hashlib
import subprocess
import logging
from flask import Flask, request, abort

app = Flask(__name__)
logging.basicConfig(level=logging.INFO)

WEBHOOK_SECRET = os.environ.get("GITHUB_WEBHOOK_SECRET", "")
DEPLOY_SCRIPT = os.path.expanduser("~/workspace/deploy/deploy.sh")

# repo full_name (owner/repo) -> {site name for deploy.sh, local clone path}
REPO_MAP = {
    "dicksonmaina/devbox": {
        "site": "devbox",
        "clone_path": os.path.expanduser("~/workspace/devbox"),
    },
    "dicksonmaina/whatsapp-bridge": {
        "site": "whatsapp-bridge",
        "clone_path": os.path.expanduser("~/workspace/projects/whatsapp-bridge"),
    },
    "dicksonmaina/payments-crm": {
        "site": "payments-crm",
        "clone_path": os.path.expanduser("~/workspace/projects/payments-crm"),
    },
    "dicksonmaina/commerce-starter": {
        "site": "commerce-starter",
        "clone_path": os.path.expanduser("~/workspace/commerce-starter"),
    },
    "dicksonmaina/rag": {
        "site": "rag",
        "clone_path": os.path.expanduser("~/workspace/rag"),
    },
    "dicksonmaina/termagent": {
        "site": "termagent",
        "clone_path": os.path.expanduser("~/workspace/termagent"),
    },
    "dicksonmaina/deploy-pipeline": {
        "site": "deploy-pipeline",
        "clone_path": os.path.expanduser("~/workspace/deploy"),
    },
}


def verify_signature(payload_body: bytes, signature_header: str) -> bool:
    if not WEBHOOK_SECRET:
        logging.warning("GITHUB_WEBHOOK_SECRET not set — refusing all webhooks")
        return False
    if not signature_header:
        return False
    expected = "sha256=" + hmac.new(
        WEBHOOK_SECRET.encode(), payload_body, hashlib.sha256
    ).hexdigest()
    return hmac.compare_digest(expected, signature_header)


@app.route("/webhook", methods=["POST"])
def webhook():
    signature = request.headers.get("X-Hub-Signature-256", "")
    if not verify_signature(request.data, signature):
        abort(401)

    event = request.headers.get("X-GitHub-Event", "")
    if event != "push":
        return {"status": "ignored", "event": event}, 200

    payload = request.get_json()
    repo_full_name = payload.get("repository", {}).get("full_name", "")
    ref = payload.get("ref", "")  # e.g. refs/heads/main
    branch = ref.replace("refs/heads/", "")

    repo_info = REPO_MAP.get(repo_full_name)
    if not repo_info:
        logging.info(f"push to unmapped repo {repo_full_name}, ignoring")
        return {"status": "ignored", "reason": "unmapped repo"}, 200

    clone_path = repo_info["clone_path"]
    site = repo_info["site"]

    try:
        subprocess.run(["git", "-C", clone_path, "fetch", "origin"], check=True)
        subprocess.run(["git", "-C", clone_path, "checkout", branch], check=True)
        subprocess.run(["git", "-C", clone_path, "reset", "--hard", f"origin/{branch}"], check=True)

        deploy_env = os.environ.copy()
        mode = "production" if branch == "main" else "preview"
        subprocess.run(
            [DEPLOY_SCRIPT, mode, site],
            cwd=clone_path,
            env=deploy_env,
            check=True,
        )
        logging.info(f"deployed {repo_full_name}@{branch} as {mode}")
        return {"status": "deployed", "mode": mode, "branch": branch}, 200

    except subprocess.CalledProcessError as e:
        logging.error(f"deploy failed: {e}")
        return {"status": "error", "detail": str(e)}, 500


@app.route("/health", methods=["GET"])
def health():
    return {"status": "ok", "repos_tracked": list(REPO_MAP.keys())}, 200


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5050)
