"""Employer patterns of this round (one place; the patch file spelling_patch.txt is written from here)."""
import re
V1 = r"\b(NVIDIA|NVDIA|NIVIDIA|NVIDA|NIVIDA|NVIDEA|NVIDIACORP|NVIDIACORPORATION)\b"          # = ../tools/count.py PATTERNS['nvidia']
# added: spellings proven on the eight's lines (read by eye, positive tie: the same person files NVIDIA elsewhere): NUIDIA, NUIDIACARP;
# the rest are the same giver's spellings at other committees (lake 2024: NVIOIA, NVIPIA, NYIDIA, NIVIA, NVIDIO, NVIOIO, NVIOLA, NYIBLA,
# VNIOIA, NVIDIA COPORATION), added so a later line cannot be missed; none of these occurs on any other line of the eight's committees.
V2_EXTRA = ["NUIDIA", "NUIDIACORP", "NUIDIACARP", "NVIOIA", "NVIPIA", "NYIDIA", "NVIDIO", "NVIOIO", "NVIOLA", "NYIBLA", "VNIOIA", "NVIDIACOPORATION"]
V2 = V1[:-3] + "|" + "|".join(V2_EXTRA) + r")\b"
ANTHROPIC = r"\b(ANTHROPIC|ANTROPIC|ANTRHOPIC|ANTHROPICAI)\b"
MELLANOX = r"\bMELLANOX\b"
RX = {k: re.compile(v) for k, v in dict(nvidia_v1=V1, nvidia_v2=V2, anthropic=ANTHROPIC, mellanox=MELLANOX).items()}
