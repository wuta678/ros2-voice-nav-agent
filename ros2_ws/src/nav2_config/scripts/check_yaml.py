#!/usr/bin/env python3
"""校验 nav2.yaml 语法/结构。用法: python3 check_yaml.py <path>"""
import sys
import yaml

with open(sys.argv[1]) as f:
    d = yaml.safe_load(f)
print("OK top keys:", list(d.keys()))
for k in ['local_costmap', 'global_costmap']:
    if k in d:
        print(f"{k} -> {list(d[k].keys())}")
        for sub in d[k]:
            print(f"   {sub} -> {list(d[k][sub].keys())[:6]}")