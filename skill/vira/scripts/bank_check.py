#!/usr/bin/env python3
"""سنجش بانک جمله‌های خطادار با lint.py: python3 scripts/bank_check.py [مسیر بانک]
برای هر ردیف با کد lint: جمله‌ی نادرست آن کد را بگیرد و جمله‌ی درست نگیرد."""
import os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import lint
bank = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, '..', 'references', 'error-bank.md')
bad = 0
for ln in open(bank, encoding='utf-8'):
    c = [x.strip() for x in ln.strip().strip('|').split('|')]
    if len(c) < 5 or not re.match(r'B-\d+', c[0]):
        continue
    code = c[3]
    if code in ('', '—'):
        continue
    if not any(code in m for m in lint.check_line(c[1])):
        print(f'ناموفق {c[0]}: lint جمله‌ی نادرست را با کد {code} نگرفت'); bad += 1
    if any(code in m for m in lint.check_line(c[2])):
        print(f'ناموفق {c[0]}: lint جمله‌ی درست را هم گرفت'); bad += 1
print('بانک با lint هم‌خوان است.' if not bad else f'{bad} ناهم‌خوانی')
sys.exit(1 if bad else 0)
