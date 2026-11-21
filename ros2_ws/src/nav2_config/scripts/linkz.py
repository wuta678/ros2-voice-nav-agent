#!/usr/bin/env python3
"""读取 diffbot 各部件 world pose z，判断驱动轮是否悬空/离地打滑。"""
import subprocess, re

def raw():
    return subprocess.run(['gz','model','-w','indoor','-m','diffbot','-i'],
                          capture_output=True, text=True, timeout=4).stdout

def linkz(out, name):
    i = out.find('name: "' + name + '"')
    if i < 0: return None
    seg = out[i:i+2000]
    # 该 link 段内跟踪最后一个 z:（pose）
    zs = re.findall(r'z:\s*([-\d.eE+]+)', seg)
    return float(zs[-1]) if zs else None

def main():
    out = raw()
    for n in ['diffbot::base_footprint','diffbot::base_link','diffbot::left_wheel',
              'diffbot::right_wheel','diffbot::front_caster','diffbot::rear_caster']:
        print(n, linkz(out, n))

if __name__ == '__main__':
    main()