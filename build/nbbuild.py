"""
Tiny helper to build .ipynb notebook files from plain Python strings.

Why this exists:
    Writing notebook JSON by hand is error prone. Here we describe a notebook
    as a simple list of cells using md("...") for markdown and code("...") for
    code, then call save(path, cells). The helper handles all the JSON details.
"""

import json
import os


def md(text):
    """Make a markdown cell from a block of text."""
    return {"cell_type": "markdown", "metadata": {}, "source": _lines(text)}


def code(text):
    """Make a code cell from a block of text."""
    return {
        "cell_type": "code",
        "execution_count": None,
        "metadata": {},
        "outputs": [],
        "source": _lines(text),
    }


def _lines(text):
    """Split text into a list of lines, each keeping its trailing newline.

    Jupyter stores a cell's source as a list of strings, one per line, where
    every line except the last ends in a newline character.
    """
    text = text.strip("\n")
    parts = text.split("\n")
    return [p + "\n" for p in parts[:-1]] + [parts[-1]]


def save(path, cells):
    """Write the list of cells to a real .ipynb file at path."""
    notebook = {
        "cells": cells,
        "metadata": {
            "kernelspec": {
                "display_name": "Python 3",
                "language": "python",
                "name": "python3",
            },
            "language_info": {"name": "python"},
        },
        "nbformat": 4,
        "nbformat_minor": 5,
    }
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(notebook, f, indent=1, ensure_ascii=False)
    print("wrote", path, "with", len(cells), "cells")
