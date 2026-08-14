#!/usr/bin/env python3
"""
plugins/notify/post_deploy.py

Sends a notification when a deploy finishes.
Supports Telegram and Discord webhooks.
"""

import os
import urllib.request
import urllib.parse
import json
import sys

SITE = sys.argv[1] if len(sys.argv) > 1 else "unknown"
TARGET = sys.argv[2] if len(sys.argv) > 2 else ""

TELEGRAM_BOT_TOKEN = os.environ.get("TELEGRAM_BOT_TOKEN", "")
TELEGRAM_CHAT_ID = os.environ.get("TELEGRAM_CHAT_ID", "")
DISCORD_WEBHOOK = os.environ.get("DISCORD_WEBHOOK", "")


def send_telegram(message):
    if not TELEGRAM_BOT_TOKEN or not TELEGRAM_CHAT_ID:
        return False
    
    url = f"https://api.telegram.org/bot{TELEGRAM_BOT_TOKEN}/sendMessage"
    data = urllib.parse.urlencode({
        "chat_id": TELEGRAM_CHAT_ID,
        "text": message,
        "parse_mode": "Markdown"
    }).encode()
    
    try:
        req = urllib.request.Request(url, data=data, method='POST')
        urllib.request.urlopen(req, timeout=5)
        return True
    except Exception as e:
        print(f"  [notify plugin] Telegram failed: {e}")
        return False


def send_discord(message):
    if not DISCORD_WEBHOOK:
        return False
    
    payload = json.dumps({"content": message}).encode()
    
    try:
        req = urllib.request.Request(DISCORD_WEBHOOK, data=payload, method='POST')
        req.add_header('Content-Type', 'application/json')
        urllib.request.urlopen(req, timeout=5)
        return True
    except Exception as e:
        print(f"  [notify plugin] Discord failed: {e}")
        return False


def run():
    message = f"✅ Deploy finished — {SITE}\nTarget: {TARGET}"
    
    sent = False
    if send_telegram(message):
        print("  [notify plugin] Telegram notified")
        sent = True
    
    if send_discord(message):
        print("  [notify plugin] Discord notified")
        sent = True
    
    if not sent:
        print("  [notify plugin] skipped (no webhook configured)")


if __name__ == "__main__":
    run()
