import os
from pathlib import Path

root = Path(__file__).resolve().parent / 'qrcode.min_files'
removed = []
print('Scanning', root)
for p in root.iterdir():
    if p.is_file():
        n = p.name
        print(repr(n))
        # normalized checks for different accent representations
        if 'téléchargement' in n or 'téléchargement' in n.lower() or n.lower().endswith('téléchargement') or n.lower().endswith('téléchargement'):
            try:
                p.unlink()
                removed.append(p.name)
            except Exception as e:
                print('Failed to remove', p, e)

print('Removed files:', removed)
