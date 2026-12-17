#!/usr/bin/env python3
"""Compose docs/packages/P3_ablation/gate13_report.md from the prose below and the tables of gate13_analyse.py (results/gate13/gate13_tables.md)."""
import re, sys
T = open("results/gate13/gate13_tables.md").read()
def section(title_start, until):
    i = T.index(title_start); j = T.index(until, i) if until else len(T); body = T[i:j]; return "\n".join(body.split("\n")[1:]).strip()
primary = section("## Primary epoch (3)", "## Epoch 5"); diff = section("## Difference to the full model", "## Per seed")
ep5 = section("## Epoch 5", "## Epoch 10"); ep10 = section("## Epoch 10", "## Difference to the full model")
def short(tbl, arms):
    rows = tbl.split("\n"); head = rows[:2]; keep = [r for r in rows[2:] if r.startswith("| ") and r.split("|")[1].strip() in arms]; return "\n".join(head + keep)
sens = short(ep5, ("full", "minus6_no_competitors", "minus10_no_verifier", "program_only", "clip_like")) + "\n\nEpoch 10:\n\n" + short(ep10, ("full", "minus6_no_competitors", "minus10_no_verifier", "program_only", "clip_like"))
R = open("scripts/gate13/gate13_report_template.md").read().replace("{{PRIMARY}}", primary).replace("{{DIFF}}", diff).replace("{{SENS}}", sens)
open("docs/packages/P3_ablation/gate13_report.md", "w").write(R); print(len(R), "characters")
