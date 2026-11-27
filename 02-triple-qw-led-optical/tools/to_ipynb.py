"""python3 tools/to_ipynb.py hw05.py HW05_plots.ipynb  (splits on '# %%' cell markers)"""
import json, re, sys

src, out = sys.argv[1:3]
cells = []
for chunk in re.split(r"^# %%", open(src).read(), flags=re.M)[1:]:
    head, _, body = chunk.partition("\n")
    if head.strip() == "[markdown]":
        cells.append({"cell_type": "markdown", "metadata": {}, "source": re.sub(r"^# ?", "", body, flags=re.M).strip()})
    else:
        body = (f"#{head}\n" if head.strip() else "") + body
        cells.append({"cell_type": "code", "metadata": {}, "execution_count": None, "outputs": [], "source": body.strip()})
json.dump({"nbformat": 4, "nbformat_minor": 5, "cells": cells,
           "metadata": {"kernelspec": {"name": "python3", "display_name": "Python 3"}}}, open(out, "w"), indent=1, ensure_ascii=False)
