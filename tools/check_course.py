from pathlib import Path
from html.parser import HTMLParser
import re
root = Path(__file__).resolve().parents[1]
class Guide(HTMLParser):
    def __init__(self):
        super().__init__(); self.ids=[]; self.links=[]
    def handle_starttag(self, tag, attrs):
        a=dict(attrs)
        if 'id' in a: self.ids.append(a['id'])
        if tag=='a': self.links.append(a.get('href',''))
p=Guide(); p.feed((root/'index.html').read_text(encoding='utf-8'))
assert len(p.ids)==len(set(p.ids)), 'Duplicate HTML IDs'
for link in p.links:
    if link.startswith('#'): assert link[1:] in p.ids, link
    elif '://' not in link: assert (root/link).exists(), link
labs=list((root/'demos').iterdir())
assert len(labs)==13
for d in labs:
    for name in ['main.tf','README.md','terraform.tfvars.example']: assert (d/name).exists(), str(d/name)
for f in root.rglob('*'):
    if '.git' in f.parts or '.terraform' in f.parts or not f.is_file(): continue
    text=f.read_text(encoding='utf-8')
    assert not re.search(r'\b(?:AKIA|ASIA)[A-Z0-9]{16}\b',text), f'Credential-shaped ID: {f}'
    assert not re.search(r'-----BEGIN (?:RSA |OPENSSH )?PRIVATE KEY-----',text), f'Private key: {f}'
print(f'PASS: {len(labs)} demo structures, {len(p.ids)} unique HTML IDs, {len(p.links)} working local/anchor references, credential/private-key scan.')
