#!/usr/bin/env python3
"""
plugins/minify/pre_build.py

Minify HTML/CSS/JS files in ./src before deploy.
No external dependencies — pure Python.
"""

import os
import re

SRC_DIR = "./src"


def minify_html(text):
    text = re.sub(r"<!--(?!\[if).*?-->", "", text, flags=re.DOTALL)
    text = re.sub(r">\s+<", "><", text)
    text = re.sub(r"\s+", " ", text)
    return text.strip()


def minify_css(text):
    text = re.sub(r"/\*.*?\*/", "", text, flags=re.DOTALL)
    text = re.sub(r"\s+", " ", text)
    text = re.sub(r"\s*([{}:;,])\s*", r"\1", text)
    return text.strip()


def minify_js(text):
    lines = text.split('\n')
    result = []
    for line in lines:
        line = line.strip()
        if line and not line.startswith('//'):
            result.append(line)
    return ' '.join(result)


def run():
    count = 0
    for root, _, files in os.walk(SRC_DIR):
        for fname in files:
            path = os.path.join(root, fname)
            if fname.endswith(".html"):
                with open(path) as f:
                    content = f.read()
                with open(path, "w") as f:
                    f.write(minify_html(content))
                count += 1
            elif fname.endswith(".css"):
                with open(path) as f:
                    content = f.read()
                with open(path, "w") as f:
                    f.write(minify_css(content))
                count += 1
            elif fname.endswith(".js") and not fname.endswith(".min.js"):
                with open(path) as f:
                    content = f.read()
                with open(path, "w") as f:
                    f.write(minify_js(content))
                count += 1
    print(f"  [minify plugin] processed {count} file(s)")


if __name__ == "__main__":
    run()
