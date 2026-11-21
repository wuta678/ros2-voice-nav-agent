#!/usr/bin/env python3
"""读取 diffbot 各 link 世界位姿，用健壮解析（link 名后首个 pose）。"""
import subprocess, re, sys

def main():
    out = subprocess.run(['gz','model','-w','indoor','-m','diffbot','-i'],
                         capture_output=True, text=True, timeout=4).stdout
    for name in ['base_footprint','base_link','left_wheel','right_wheel',
                 'front_caster','rear_caster']:
        i = out.find('name: "diffbot::%s"' % name)
        if i < 0:
            print(name, 'N/A'); continue
        seg = out[i:i+1500]
        m = re.search(r'pose \{\s*position \{\s*x: ([-\d.e+]+)\s*y: ([-\d.e+]+)\s*z: ([-\d.e+]+)', seg)
        print(name, '%s,%s,%s' % (m.group(1),m.group(2),m.group(3)) if m else 'no-pose')

if __name__ == '__main__':
    main()