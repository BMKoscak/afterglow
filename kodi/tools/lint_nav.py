"""Static navigation checks for the generated skin XML.

  python3 kodi/tools/lint_nav.py

Reports, per window:
  - navigation/SetFocus targets that don't exist in that window (or its includes)
  - focusable controls inside a grouplist that sit right after a non-focusable item
    (the grouplist rewrites up/down of its direct children, so a heading there dead-ends the keys)
  - a defaultcontrol that doesn't exist
"""
import os, re, sys
from xml.etree import ElementTree as ET

XML = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'skin.afterglow', 'xml')
FOCUSABLE = {'button', 'radiobutton', 'togglebutton', 'list', 'panel', 'fixedlist', 'wraplist', 'spincontrolex', 'edit',
             'slider', 'sliderex', 'scrollbar', 'grouplist', 'group', 'selectbutton', 'colorbutton'}
NAV = ('onup', 'ondown', 'onleft', 'onright', 'onback', 'onclick', 'onfocus', 'onload', 'pagecontrol', 'defaultcontrol')
KODI_IDS = {str(i) for i in range(0, 100)}  # ids Kodi owns per window (containers, buttons it fills in)


def ids_in(root):
    return {c.get('id') for c in root.iter('control') if c.get('id')}


def is_focusable(c):
    t = c.get('type')
    if t in ('list', 'panel', 'fixedlist', 'wraplist', 'button', 'radiobutton', 'togglebutton', 'edit', 'spincontrolex', 'slider', 'sliderex'):
        en = c.find('enable')
        return not (en is not None and en.text and en.text.strip() == 'false')
    if t in ('group', 'grouplist'):
        return any(is_focusable(x) for x in c.findall('control'))
    return False


def main():
    problems = 0
    inc_ids = set()
    inc = os.path.join(XML, 'Includes.xml')
    if os.path.exists(inc):
        inc_ids = ids_in(ET.parse(inc).getroot())
    for f in sorted(os.listdir(XML)):
        if not f.endswith('.xml') or f in ('Includes.xml', 'Font.xml', 'Defaults.xml'):
            continue
        root = ET.parse(os.path.join(XML, f)).getroot()
        have = ids_in(root) | inc_ids | KODI_IDS
        out = []
        for el in root.iter():
            if el.tag not in NAV or not el.text:
                continue
            txt = el.text.strip()
            targets = re.findall(r'SetFocus\((\d+)', txt)
            if el.tag in ('onup', 'ondown', 'onleft', 'onright', 'pagecontrol', 'defaultcontrol') and txt.isdigit():
                targets.append(txt)
            for m in targets:
                if m not in have:
                    out.append(f'  missing target {m} in <{el.tag}>{txt[:60]}</{el.tag}>')
        for gl in root.iter('control'):
            if gl.get('type') != 'grouplist':
                continue
            kids = gl.findall('control')
            for a, b in zip(kids, kids[1:]):
                if not is_focusable(a) and b.get('type') in ('button', 'radiobutton', 'togglebutton', 'list', 'panel', 'fixedlist', 'edit'):
                    # find previous focusable sibling
                    prev = [k for k in kids[:kids.index(b)] if is_focusable(k)]
                    if prev:
                        out.append(f'  grouplist {gl.get("id")}: {b.get("type")} {b.get("id")} follows a non-focusable {a.get("type")} (keys may dead-end)')
        dc = root.find('defaultcontrol')
        if dc is not None and dc.text and dc.text.strip() not in have:
            out.append(f'  defaultcontrol {dc.text.strip()} does not exist')
        if out:
            problems += len(out)
            print(f)
            print('\n'.join(dict.fromkeys(out)))
    print(f'{problems} potential problems')
    return problems


if __name__ == '__main__':
    sys.exit(1 if main() else 0)
