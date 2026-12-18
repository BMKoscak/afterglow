"""Builds the Afterglow Kodi repository into docs/kodi-repo/.

Run from anywhere:  python3 kodi/tools/build_repo.py

docs/kodi-repo/
  repository.afterglow-<v>.zip      <- the one file people install from zip
  index.html                         <- lets Kodi's "Add source" browse the folder
  omega/  (Kodi 21+)   addons.xml, addons.xml.md5, <id>/<id>-<v>.zip + art
  nexus/  (Kodi 20)    same, with the skin built against xbmc.gui 5.16.0
"""
import hashlib, os, re, shutil, subprocess, sys, zipfile

TOOLS = os.path.dirname(os.path.abspath(__file__))
KODI = os.path.dirname(TOOLS)
REPO_ROOT = os.path.dirname(KODI)
OUT = os.path.join(REPO_ROOT, 'docs', 'kodi-repo')
RAW = 'https://raw.githubusercontent.com/BMKoscak/afterglow/main/docs/kodi-repo'
REPO_VERSION = '1.0.0'
ADDONS = ('skin.afterglow', 'screensaver.afterglow', 'resource.uisounds.afterglow', 'resource.images.moviegenreicons.afterglow',
          'resource.images.weathericons.afterglow', 'repository.afterglow')
TARGETS = [('nexus', '5.16.0', '20.0.0', '20.9.9'), ('omega', '5.17.0', '21.0.0', None)]

REPO_XML = f'''<?xml version="1.0" encoding="UTF-8"?>
<addon id="repository.afterglow" name="Afterglow Repository" version="{REPO_VERSION}" provider-name="Benjamin Koščak">
  <extension point="xbmc.addon.repository" name="Afterglow Repository">
''' + ''.join(f'''    <dir minversion="{mn}"{f' maxversion="{mx}"' if mx else ''}>
      <info compressed="false">{RAW}/{name}/addons.xml</info>
      <checksum>{RAW}/{name}/addons.xml.md5</checksum>
      <datadir zip="true">{RAW}/{name}/</datadir>
      <hashes>false</hashes>
    </dir>
''' for name, _gui, mn, mx in TARGETS) + '''  </extension>
  <extension point="xbmc.addon.metadata">
    <summary lang="en_GB">Afterglow for Kodi — the Late Show skin and screensaver, with automatic updates</summary>
    <description lang="en_GB">Install this once, then install the Afterglow skin from it (Add-ons → Install from repository → Afterglow Repository → Look and feel → Skin). The Late Show screensaver, interface sounds, genre icons and weather icons come along automatically, and everything updates itself.</description>
    <platform>all</platform>
    <license>GPL-3.0-or-later</license>
    <website>https://thebenn.me/afterglow/</website>
    <source>https://github.com/BMKoscak/afterglow</source>
    <assets>
      <icon>icon.png</icon>
    </assets>
  </extension>
</addon>
'''

SKIP = re.compile(r'(__pycache__|\.pyc$|\.DS_Store$|Thumbs\.db$)')


def version_of(addon_dir):
    x = open(os.path.join(addon_dir, 'addon.xml'), encoding='utf-8').read()
    return re.search(r'<addon[^>]*\sversion="([^"]+)"', x).group(1)


def zip_addon(addon_dir, dest_dir):
    aid = os.path.basename(addon_dir.rstrip('/'))
    ver = version_of(addon_dir)
    os.makedirs(dest_dir, exist_ok=True)
    path = os.path.join(dest_dir, f'{aid}-{ver}.zip')
    with zipfile.ZipFile(path, 'w', zipfile.ZIP_DEFLATED) as z:
        for base, dirs, files in os.walk(addon_dir):
            dirs[:] = sorted(d for d in dirs if not SKIP.search(d))
            for f in sorted(files):
                full = os.path.join(base, f)
                if SKIP.search(full):
                    continue
                z.write(full, os.path.join(aid, os.path.relpath(full, addon_dir)))
    # artwork Kodi shows before install (paths as declared in <assets>)
    x = open(os.path.join(addon_dir, 'addon.xml'), encoding='utf-8').read()
    for rel in re.findall(r'<(?:icon|fanart)>([^<]+)</', x):
        src = os.path.join(addon_dir, rel)
        if os.path.exists(src):
            os.makedirs(os.path.dirname(os.path.join(dest_dir, rel)), exist_ok=True)
            shutil.copy(src, os.path.join(dest_dir, rel))
    return path, ver


def addon_xml_body(addon_dir):
    x = open(os.path.join(addon_dir, 'addon.xml'), encoding='utf-8').read()
    return re.sub(r'^<\?xml[^>]*>\s*', '', x).strip()


def main():
    if os.path.isdir(OUT):
        shutil.rmtree(OUT)
    os.makedirs(OUT)
    with open(os.path.join(KODI, 'repository.afterglow', 'addon.xml'), 'w', encoding='utf-8') as f:
        f.write(REPO_XML)
    for step in ('build_sounds.py', 'build_packs.py', 'build_screensaver.py', 'build_visualiser.py'):
        subprocess.check_call([sys.executable, os.path.join(TOOLS, step)])
    built = {}
    for name, gui, *_ in TARGETS:
        subprocess.check_call([sys.executable, os.path.join(TOOLS, 'build_skin.py'), '--gui', gui])
        tdir = os.path.join(OUT, name)
        bodies = []
        for aid in ADDONS:
            adir = os.path.join(KODI, aid)
            path, ver = zip_addon(adir, os.path.join(tdir, aid))
            bodies.append(addon_xml_body(adir))
            built[(name, aid)] = (path, ver)
        xml = '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n<addons>\n' + '\n'.join(bodies) + '\n</addons>\n'
        open(os.path.join(tdir, 'addons.xml'), 'w', encoding='utf-8').write(xml)
        open(os.path.join(tdir, 'addons.xml.md5'), 'w').write(hashlib.md5(xml.encode('utf-8')).hexdigest())
    # top-level installable repository zip + a browsable index for Kodi's file manager
    rpath, rver = built[('omega', 'repository.afterglow')]
    top = os.path.join(OUT, os.path.basename(rpath))
    shutil.copy(rpath, top)
    open(os.path.join(OUT, 'index.html'), 'w').write(
        '<!DOCTYPE html>\n<html><head><meta charset="utf-8"><title>Afterglow Kodi repository</title>'
        '<meta name="robots" content="noindex"></head><body>\n'
        f'<a href="{os.path.basename(top)}">{os.path.basename(top)}</a>\n</body></html>\n')
    for (name, aid), (path, ver) in sorted(built.items()):
        print(f'{name:6} {aid:24} {ver:7} {os.path.getsize(path) // 1024:6} KB')
    print('repository zip:', os.path.relpath(top, REPO_ROOT))


if __name__ == '__main__':
    main()
