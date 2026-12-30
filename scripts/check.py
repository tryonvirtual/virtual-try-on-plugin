#!/usr/bin/env python3
"""The directory rules this plugin must keep: Anthropic's plugin directory and OpenAI's plugin
directory.

The plugin is the `tryon-virtual/` folder; the repository root holds only the marketplace and this tooling,
because the Claude directory refuses scripts inside a plugin from an organization that is not Verified.
Run from anywhere: `python3 scripts/check.py`. Prints one problem per line and exits 1 when there are
any. No dependencies beyond the standard library, so CI and a laptop run the same thing.
`claude plugin validate --strict --profile directory` covers what this does not: manifest schema and paths.
"""
import json
import os
import re
import struct
import sys
from pathlib import Path

PLUGIN_DIR = 'tryon-virtual'
PUBLISHER = 'TryOn Virtual'
# Every tool of https://mcp.tryonvirtual.com. The skills and the listing may name no other.
TOOLS = {
    'get_store', 'list_products', 'get_product', 'get_reference_photos', 'get_settings',
    'get_analytics_summary', 'get_product_analytics', 'get_tryon_funnel', 'get_issues',
    'get_storefront_engagement', 'get_catalog_opportunities', 'query_tryon_events', 'explain_metrics',
    'update_products', 'create_product', 'add_product_photo', 'remove_product_photo',
    'set_main_product_photo', 'add_reference_photo', 'set_reference_photo', 'create_upload_link',
    'update_settings', 'update_shopper_limit',
}
TOOL_LIKE = re.compile(r'`((?:get|list|query|explain|update|create|add|remove|set|delete|start|run)_[a-z0-9_]+)`')
# Both directories refuse a plugin that sells: no copy here talks about what the service costs.
SELLING = re.compile(r'\b(plans?|pric(?:e|es|ed|ing)|bill(?:s|ed|ing)?|trials?|discounts?|coupons?|upgrad\w*|'
                     r'subscri\w*|checkout|purchas\w*|paid|free|overage|invoices?|credits?)\b', re.I)
# Naming a field the server returns, and repeating the one thing a tool says about it, is not selling.
NOT_SELLING = re.compile(r"\bname\s+of\s+the\s+store's\s+plan\b|\bThis\s+store's\s+plan\s+does\s+not\s+include\s+that\.")
# The table of the tools as built, in the server's repository: compared with when it is on this computer.
TOOLS_MD = ('backend/merchant_mcp/TOOLS.md', 'backend-merchant-mcp/merchant_mcp/TOOLS.md')
# Names from the tools' answers that the skills use. An argument is checked against TOOLS.md instead.
RESULT_FIELDS = {'cannot_switch_on_because', 'chosen_by', 'not_added', 'not_confirmed', 'photos_failed',
                 'reading_notes', 'shopper_limit', 'store_paused', 'took_too_long', 'tryon_team', 'unique_visitors'}
CODE_NAME = re.compile(r'`([a-z]+(?:_[a-z0-9]+)+)`')
README_WORDS = 40
OPENAI_CATEGORIES = [
    'Productivity', 'Creativity', 'Developer Tools', 'Business & Operations', 'Data & Analytics',
    'Communication', 'Education & Research', 'Security', 'Finance', 'Healthcare', 'Travel',
    'Entertainment', 'Other',
]
OPENAI_LIMITS = {'displayName': 30, 'shortDescription': 30, 'longDescription': 4000,
                 'developerName': 80, 'defaultPrompt': 128}
MAX_STARTER_PROMPTS = 3
POSITIVE_CASES, NEGATIVE_CASES = 5, 3
POSITIVE_FIELDS = ('description', 'prompt', 'tools_triggered', 'expected_behavior')
NEGATIVE_FIELDS = ('description', 'prompt')
SKILL_DESCRIPTION_MAX = 1024
SKILL_FULL_NAME_MAX = 64
NON_IMAGE_MAX_BYTES = 256 * 1024
ICON_MIN_SIDE, ICON_MAX_SIDE = 512, 2048
# Pixels and nothing else: metadata chunks carry text a scan can misread.
ICON_CHUNKS = {b'IHDR', b'PLTE', b'tRNS', b'IDAT', b'IEND'}
# A directory scan reads these in any file, compressed bytes included, as a download command.
ICON_COMMAND_BYTES = re.compile(rb'irm|iwr|iex|curl|wget', re.I)
IMAGE_SUFFIXES = {'.png', '.jpg', '.jpeg', '.gif', '.webp', '.svg', '.woff', '.woff2', '.ttf', '.otf'}
STRAY_NAMES = {'.DS_Store', 'Thumbs.db', '__MACOSX'}
SKIP_DIRS = {'.git', '.superpowers', 'dist', '__pycache__', 'node_modules'}
EM_DASH = '—'
TEXT_SUFFIXES = {'.md', '.json', '.yaml', '.yml', '.txt'}


def _read_json(path: Path):
    return json.loads(path.read_text(encoding='utf-8'))


def _front_matter(text: str) -> dict | None:
    """The `key: value` pairs between the first two `---` lines, or None when there is no front matter."""
    lines = text.splitlines()
    if not lines or lines[0].strip() != '---':
        return None
    fields = {}
    for line in lines[1:]:
        if line.strip() == '---':
            return fields
        key, sep, value = line.partition(':')
        if sep and key.strip():
            fields[key.strip()] = value.strip()
    return None


def _prose_words(markdown: str) -> int:
    without_code = re.sub(r'```.*?```', '', markdown, flags=re.S)
    return len(without_code.split())


def _ask_lines(readme: str) -> list[str]:
    """The quoted sentences under the "What you can ask" heading."""
    match = re.search(r'^##\s+What you can ask\s*$(.*?)(?=^##\s|\Z)', readme, flags=re.M | re.S)
    if not match:
        return []
    return [m.group(1) for m in re.finditer(r'^-\s*"(.+?)"\s*$', match.group(1), flags=re.M)]


# ---- Rule families

def check_versions(root: Path) -> list[str]:
    """The Claude manifest's version is the release; the Codex manifest must carry the same one."""
    version = _read_json(root / '.claude-plugin/plugin.json').get('version')
    found = _read_json(root / '.codex-plugin/plugin.json').get('version')
    if found != version:
        return [f'.codex-plugin/plugin.json: version {found!r} does not match .claude-plugin/plugin.json {version!r}']
    return []


def check_openai_interface(root: Path, readme: str) -> list[str]:
    manifest = '.codex-plugin/plugin.json'
    interface = _read_json(root / manifest).get('interface', {})
    problems = []
    for field in ('displayName', 'shortDescription', 'longDescription', 'developerName'):
        value = interface.get(field) or ''
        if len(value) > OPENAI_LIMITS[field]:
            problems.append(f'{manifest}: interface.{field} is {len(value)} characters, the limit is {OPENAI_LIMITS[field]}')
    category = interface.get('category')
    if category not in OPENAI_CATEGORIES:
        problems.append(f'{manifest}: interface.category {category!r} is not one of OpenAI\'s categories')
    prompts = interface.get('defaultPrompt') or []
    if isinstance(prompts, str):
        prompts = [prompts]
    if len(prompts) > MAX_STARTER_PROMPTS:
        problems.append(f'{manifest}: interface.defaultPrompt has {len(prompts)} entries, at most {MAX_STARTER_PROMPTS} are allowed')
    asks = _ask_lines(readme)
    for prompt in prompts:
        if len(prompt) > OPENAI_LIMITS['defaultPrompt']:
            problems.append(f'{manifest}: interface.defaultPrompt {prompt!r} is over {OPENAI_LIMITS["defaultPrompt"]} characters')
        if '@' in prompt:
            problems.append(f'{manifest}: interface.defaultPrompt {prompt!r} contains an @ mention')
        if prompt not in asks:
            problems.append(f'{manifest}: interface.defaultPrompt {prompt!r} is not a line under "What you can ask" in README.md')
    return problems


def check_openai_test_cases(root: Path) -> list[str]:
    manifest = '.codex-plugin/plugin.json'
    cases = (_read_json(root / manifest).get('extensions', {}).get('com.openai', {})
             .get('review', {}).get('test_cases', {}))
    problems = []
    for kind, count, fields in (('positive', POSITIVE_CASES, POSITIVE_FIELDS),
                                ('negative', NEGATIVE_CASES, NEGATIVE_FIELDS)):
        entries = cases.get(kind) or []
        if len(entries) != count:
            problems.append(f'{manifest}: review.test_cases.{kind} has {len(entries)} cases, exactly {count} are required')
        for i, entry in enumerate(entries):
            for field in fields:
                if not entry.get(field):
                    problems.append(f'{manifest}: review.test_cases.{kind}[{i}] is missing {field}')
    return problems


def check_skills(root: Path, plugin_name: str) -> list[str]:
    problems = []
    skills_dir = root / 'skills'
    for folder in sorted(p for p in skills_dir.iterdir() if p.is_dir()):
        rel = f'skills/{folder.name}'
        skill_md = folder / 'SKILL.md'
        if not skill_md.is_file():
            problems.append(f'{rel}: no SKILL.md')
            continue
        text = skill_md.read_text(encoding='utf-8')
        fields = _front_matter(text)
        if fields is None:
            problems.append(f'{rel}/SKILL.md: no front matter')
            continue
        if fields.get('name') != folder.name:
            problems.append(f'{rel}/SKILL.md: name {fields.get("name")!r} does not match the folder {folder.name!r}')
        description = fields.get('description', '')
        if not description:
            problems.append(f'{rel}/SKILL.md: no description')
        elif len(description) > SKILL_DESCRIPTION_MAX:
            problems.append(f'{rel}/SKILL.md: description is {len(description)} characters, the limit is {SKILL_DESCRIPTION_MAX}')
        for extra in sorted(set(fields) - {'name', 'description'}):
            problems.append(f'{rel}/SKILL.md: front matter field {extra!r} is not portable (only name and description)')
        full_name = f'{plugin_name}:{folder.name}'
        if len(full_name) > SKILL_FULL_NAME_MAX:
            problems.append(f'{rel}: {full_name!r} is {len(full_name)} characters, the limit is {SKILL_FULL_NAME_MAX}')
        problems.extend(_check_references(folder, rel, text))
        problems.extend(_check_agent(folder, rel))
    return problems


def _check_agent(folder: Path, rel: str) -> list[str]:
    """How ChatGPT and Codex show the skill. Read line by line: the standard library has no YAML parser."""
    path = folder / 'agents' / 'openai.yaml'
    if not path.is_file():
        return [f'{rel}: no agents/openai.yaml']
    text = path.read_text(encoding='utf-8')
    problems = [f'{rel}/agents/openai.yaml: no {field}'
                for field in ('display_name', 'short_description', 'default_prompt')
                if not re.search(rf'^  {field}: "[^"]+"$', text, flags=re.M)]
    if f'${folder.name} ' not in text:
        problems.append(f'{rel}/agents/openai.yaml: default_prompt does not name ${folder.name}')
    return problems


def _check_references(folder: Path, rel: str, skill_text: str) -> list[str]:
    problems = []
    on_disk = sorted(p.relative_to(folder).as_posix() for p in (folder / 'references').glob('*') if p.is_file())
    mentioned = sorted(set(re.findall(r'references/[A-Za-z0-9_.\-]+\.md', skill_text)))
    for path in on_disk:
        if path not in mentioned:
            problems.append(f'{rel}/{path}: no mention of it in {rel}/SKILL.md')
    for path in mentioned:
        if path not in on_disk:
            problems.append(f'{rel}/SKILL.md mentions {path}, which does not exist with that exact name')
    return problems


def check_readme(readme: str) -> list[str]:
    words = _prose_words(readme)
    if words < README_WORDS:
        return [f'README.md: {words} words outside code blocks, the directory needs at least {README_WORDS}']
    return []


def check_mcp(root: Path) -> list[str]:
    problems = []
    for name, server in _read_json(root / '.mcp.json').get('mcpServers', {}).items():
        if server.get('type') != 'http':
            problems.append(f'.mcp.json: server {name!r} must have type "http"')
        if not str(server.get('url', '')).startswith('https://'):
            problems.append(f'.mcp.json: server {name!r} must have an absolute https:// url')
        problems += _check_openai_auth(name, server)
    return problems


def _check_openai_auth(name: str, server: dict) -> list[str]:
    """OpenAI refuses the ZIP (mcp_auth_incomplete) unless the sign-in is written out on the server entry."""
    auth = server.get('extensions', {}).get('com.openai', {}).get('auth', {})
    where = f'.mcp.json: server {name!r} extensions["com.openai"].auth'
    if auth.get('type') != 'oauth':
        return [f'{where} must have type "oauth"']
    needed = ['authorizationUrl', 'tokenUrl']
    mode = auth.get('client', {}).get('mode')
    if mode == 'dcr':
        needed.append('registrationUrl')
    elif mode != 'cimd':
        return [f'{where}.client.mode must be "cimd" or "dcr", found {mode!r}']
    return [f'{where}.{field} must be an https:// url' for field in needed
            if not str(auth.get(field, '')).startswith('https://')]


def check_publisher(root: Path) -> list[str]:
    """One publisher name everywhere: a submission keeps the one it was created with."""
    claude, codex = (_read_json(root / p) for p in ('.claude-plugin/plugin.json', '.codex-plugin/plugin.json'))
    names = {
        '.claude-plugin/plugin.json: author.name': claude.get('author', {}).get('name'),
        '.codex-plugin/plugin.json: author.name': codex.get('author', {}).get('name'),
        '.codex-plugin/plugin.json: interface.developerName': codex.get('interface', {}).get('developerName'),
    }
    return [f'{where} is {name!r}, it should be {PUBLISHER!r}' for where, name in names.items() if name != PUBLISHER]


def check_icons(root: Path) -> list[str]:
    interface = _read_json(root / '.codex-plugin/plugin.json').get('interface', {})
    declared = {_read_json(root / '.claude-plugin/plugin.json').get('icon'), interface.get('logo'),
                interface.get('composerIcon')}
    problems = []
    for rel in sorted(str(d or '') for d in declared):
        path = root / rel
        if not rel.startswith('./') or not path.is_file():
            problems.append(f'icon {rel!r}: a manifest names an icon that is not a ./ path to a file')
            continue
        data = path.read_bytes()
        if data[:8] != b'\x89PNG\r\n\x1a\n':
            problems.append(f'{rel}: not a PNG')
            continue
        width, height = struct.unpack('>II', data[16:24])
        if width != height or not ICON_MIN_SIDE <= width <= ICON_MAX_SIDE:
            problems.append(f'{rel}: {width}x{height}, it must be square, {ICON_MIN_SIDE} to {ICON_MAX_SIDE} px')
        extra = sorted(c.decode('latin-1') for c in _png_chunks(data) - ICON_CHUNKS)
        if extra:
            problems.append(f'{rel}: metadata chunks {extra}; recompress it to pixels only')
        found = ICON_COMMAND_BYTES.search(data)
        if found:
            problems.append(f'{rel}: the bytes {found.group().decode()!r} read as a command; recompress it')
    return problems


def _png_chunks(data: bytes) -> set[bytes]:
    kinds, at = set(), 8
    while at + 8 <= len(data):
        length, kind = struct.unpack('>I4s', data[at:at + 8])
        kinds.add(kind)
        at += 12 + length
    return kinds


def _copy_files(root: Path) -> list[Path]:
    return [p for p in sorted(root.rglob('*')) if p.is_file() and p.suffix.lower() in TEXT_SUFFIXES
            and not any(part in SKIP_DIRS for part in p.relative_to(root).parts)]


def _selling_words(text: str) -> list[str]:
    return sorted({m.group(0).lower() for m in SELLING.finditer(NOT_SELLING.sub(' ', text))})


def _unknown_tools(text: str) -> list[str]:
    return sorted(set(TOOL_LIKE.findall(text)) - TOOLS)


def check_wording(root: Path) -> list[str]:
    problems = []
    for path in _copy_files(root):
        for word in _selling_words(_text_content(path)):
            problems.append(f'{path.relative_to(root).as_posix()}: selling word {word!r}')
    return problems


def check_tool_names(root: Path) -> list[str]:
    problems = []
    for path in _copy_files(root):
        for name in _unknown_tools(_text_content(path)):
            problems.append(f'{path.relative_to(root).as_posix()}: {name} is not a tool of the server')
    return problems


def check_test_case_tools(root: Path) -> list[str]:
    cases = (_read_json(root / '.codex-plugin/plugin.json').get('extensions', {}).get('com.openai', {})
             .get('review', {}).get('test_cases', {}).get('positive') or [])
    named = {t.strip() for case in cases for t in str(case.get('tools_triggered', '')).split(',') if t.strip()}
    return [f'.codex-plugin/plugin.json: tools_triggered names {t}, which is not a tool of the server'
            for t in sorted(named - TOOLS)]


def _text_content(path: Path) -> str:
    """A file's text as a reader sees it: JSON is decoded first, so an escaped `\\u2014` counts too."""
    text = path.read_text(encoding='utf-8', errors='replace')
    if path.suffix.lower() == '.json':
        try:
            return json.dumps(json.loads(text), ensure_ascii=False)
        except ValueError:
            return text
    return text


def check_files(root: Path) -> list[str]:
    problems = []
    for path in sorted(root.rglob('*')):
        parts = path.relative_to(root).parts
        if any(part in SKIP_DIRS for part in parts):
            continue
        rel = path.relative_to(root).as_posix()
        if path.name in STRAY_NAMES:
            problems.append(f'{rel}: a system file the directory refuses')
            continue
        if path.is_symlink():
            problems.append(f'{rel}: a symbolic link')
            continue
        if not path.is_file():
            continue
        if path.suffix.lower() not in IMAGE_SUFFIXES and path.stat().st_size > NON_IMAGE_MAX_BYTES:
            problems.append(f'{rel}: {path.stat().st_size} bytes, non-image files must stay under 256 KiB')
        if path.suffix.lower() in TEXT_SUFFIXES and EM_DASH in _text_content(path):
            problems.append(f'{rel}: contains an em-dash')
        if path.suffix.lower() == '.md':
            for image in _backticked_images(path.read_text(encoding='utf-8', errors='replace')):
                problems.append(f'{rel}: bundled image {image} written in backticks or a code block; '
                                f'the directory holds that for a reviewer, use Markdown image syntax or prose')
    return problems


_IMAGE_PATH = r'(?:\./)?assets/[A-Za-z0-9_.\-/]+\.(?:png|jpe?g|gif|webp|svg)'


def _backticked_images(markdown: str) -> list[str]:
    """Bundled image paths inside inline code or fenced code blocks."""
    found = []
    for block in re.findall(r'```.*?```|`[^`\n]*`', markdown, flags=re.S):
        found += re.findall(_IMAGE_PATH, block)
    return sorted(set(found))


def run(root: Path) -> list[str]:
    root = Path(root)
    readme = (root / 'README.md').read_text(encoding='utf-8') if (root / 'README.md').is_file() else ''
    plugin_name = _read_json(root / '.claude-plugin' / 'plugin.json').get('name', '')
    problems = []
    problems += check_versions(root)
    problems += check_openai_interface(root, readme)
    problems += check_openai_test_cases(root)
    problems += check_skills(root, plugin_name)
    problems += check_readme(readme)
    problems += check_mcp(root)
    problems += check_files(root)
    problems += check_publisher(root)
    problems += check_icons(root)
    problems += check_wording(root)
    problems += check_tool_names(root)
    problems += check_test_case_tools(root)
    return problems


# What the Claude directory accepts from an organization that is not Verified: anything else in the
# plugin folder refuses the whole version (LOCAL_CODE_FILE_TYPE).
ALLOWED_SUFFIXES = {'.md', '.txt', '.json', '.yaml', '.yml', '.png', '.jpg', '.jpeg', '.gif', '.webp'}
ALLOWED_NAMES = {'LICENSE', '.gitignore'}


def check_allowed_files(root: Path) -> list[str]:
    problems = []
    for path in sorted(p for p in root.rglob('*') if p.is_file()):
        rel = path.relative_to(root).as_posix()
        if any(part in SKIP_DIRS for part in path.relative_to(root).parts) or path.name in STRAY_NAMES:
            continue
        if path.suffix.lower() not in ALLOWED_SUFFIXES and path.name not in ALLOWED_NAMES:
            problems.append(f'{rel}: not a file type the directory accepts in a plugin (Markdown, text, JSON, '
                            f'YAML or an image); keep it outside {PLUGIN_DIR}/')
        elif path.read_bytes()[:2] == b'#!':
            problems.append(f'{rel}: starts with #!, which the directory refuses in a plugin')
    return problems


def check_marketplace(repo: Path) -> list[str]:
    sources = [p.get('source') for p in _read_json(repo / '.claude-plugin/marketplace.json').get('plugins', [])]
    if sources != [f'./{PLUGIN_DIR}']:
        return [f'.claude-plugin/marketplace.json: plugins should be the one source ./{PLUGIN_DIR}, found {sources}']
    return []


def _hints_rows(repo: Path) -> list[tuple]:
    return re.findall(r'^\| `([a-z_]+)` \| (true|false) \| (true|false) \| (true|false) \| (.+?) \|$',
                      (repo / 'listing/openai.md').read_text(encoding='utf-8'), flags=re.M)


def check_hints_table(repo: Path) -> list[str]:
    """listing/openai.md: one row per tool, three true/false hints and a reason for each."""
    rows = _hints_rows(repo)
    names = [row[0] for row in rows]
    problems = [f'listing/openai.md: no complete hints row for {t}' for t in sorted(TOOLS - set(names))]
    problems += [f'listing/openai.md: hints row for {t}, which is not a tool' for t in sorted(set(names) - TOOLS)]
    problems += [f'listing/openai.md: {n} hints rows for {t}' for t in sorted(set(names))
                 if (n := names.count(t)) > 1]
    problems += [f'listing/openai.md: {name} is read-only and destructive' for name, ro, de, _, _ in rows
                 if ro == de == 'true']
    return problems


def tools_md_path(repo: Path) -> Path | None:
    """TOOLS.md of the server: $TRYON_TOOLS_MD, or a checkout of the server beside this repository."""
    named = os.environ.get('TRYON_TOOLS_MD')
    found = [Path(named)] if named else [repo.parent / path for path in TOOLS_MD]
    return next((path for path in reversed(found) if path.is_file()), None)


def read_tools_md(path: Path) -> dict[str, dict]:
    """tool -> {hints: ('true', 'false', ...), arguments: {...}} from the table of the server's tools."""
    lines = [line for line in path.read_text(encoding='utf-8').splitlines() if line.startswith('|')]
    cells = [[cell.strip() for cell in line.strip('|').split('|')] for line in lines]
    columns = cells[0]
    built = {}
    for row in cells[2:]:
        row = dict(zip(columns, row))
        built[row['Tool'].strip('`')] = {
            'hints': tuple({'yes': 'true', 'no': 'false'}[row[c]] for c in ('Read-only', 'Destructive', 'Open world')),
            'arguments': set(re.findall(r'`([a-z0-9_]+)`', row['Arguments'])),
        }
    return built


def check_against_server(repo: Path, tools_md: Path) -> list[str]:
    """The tools, hints and arguments named here are those of the server as built."""
    built = read_tools_md(tools_md)
    problems = [f'scripts/check.py: TOOLS lacks {t}, a tool of the server' for t in sorted(set(built) - TOOLS)]
    problems += [f'scripts/check.py: TOOLS has {t}, which the server does not' for t in sorted(TOOLS - set(built))]
    for name, *hints, _reason in _hints_rows(repo):
        if name in built and tuple(hints) != built[name]['hints']:
            problems.append(f'listing/openai.md: hints of {name} are {hints}, the server has {list(built[name]["hints"])}')
    known = TOOLS | RESULT_FIELDS | {a for tool in built.values() for a in tool['arguments']}
    skills = repo / PLUGIN_DIR / 'skills'
    for path in _copy_files(skills):
        for name in sorted(set(CODE_NAME.findall(_text_content(path))) - known):
            problems.append(f'{PLUGIN_DIR}/skills/{path.relative_to(skills).as_posix()}: {name} is not a tool, '
                            'an argument or a known result of the server')
    return problems


# listing/openai.md, "Listing": the row of each short field, compared as a whole.
LISTING_ROWS = {
    'Display name': 'displayName', 'Short description': 'shortDescription', 'Developer name': 'developerName',
    'Category': 'category', 'Website': 'websiteURL', 'Support': 'supportURL',
    'Privacy policy': 'privacyPolicyURL', 'Terms of service': 'termsOfServiceURL',
}


def _plain(text: str) -> str:
    """Text without backticks and line wrapping, so a listing may format what the manifest says."""
    return ' '.join(text.replace('`', '').split())


def check_listing_copy(repo: Path) -> list[str]:
    """listing/openai.md repeats the manifest for reading and pasting: the two must say the same."""
    manifest = _read_json(repo / PLUGIN_DIR / '.codex-plugin/plugin.json')
    interface = manifest.get('interface', {})
    openai = manifest.get('extensions', {}).get('com.openai', {})
    cases = openai.get('review', {}).get('test_cases', {})
    raw = (repo / 'listing/openai.md').read_text(encoding='utf-8')
    rows = dict(re.findall(r'^\| ([^|]+?) \| [^|]+? \| (.*?) \|$', raw, flags=re.M))
    expected = {'Package name': manifest.get('name'), 'Capabilities': ', '.join(interface.get('capabilities', []))}
    expected |= {row: interface.get(field) for row, field in LISTING_ROWS.items()}
    problems = [f'listing/openai.md: the row {row!r} says {rows.get(row)!r}, the manifest {value!r}'
                for row, value in expected.items() if rows.get(row) != value]
    texts = [interface.get('longDescription', ''), openai.get('publication', {}).get('release_notes', '')]
    texts += interface.get('defaultPrompt', [])
    # A case's prompt, tools and answer as one text: a tool name alone is also in the hints table.
    for case in cases.get('positive', []):
        texts += [case.get('description', ''),
                  f'Prompt: {case.get("prompt")} - Tools: {case.get("tools_triggered")} '
                  f'- Expected: {case.get("expected_behavior")}']
    for case in cases.get('negative', []):
        texts += [case.get('description', ''), f'Prompt: {case.get("prompt")}']
    listing = _plain(raw)
    return problems + [f'listing/openai.md: lacks this text of the manifest: {text[:80]!r}'
                       for text in texts if _plain(text) not in listing]


DATA_FACTS = ('What the server receives', 'What it returns', 'Personal data of shoppers', 'Personal data of staff',
              'What it logs', 'What it keeps about a connection', 'Uploaded files')


def check_data_facts(repo: Path) -> list[str]:
    """What is received, returned and kept is said in three places, and must be the same in each."""
    paths = (f'{PLUGIN_DIR}/README.md', 'listing/openai.md', 'listing/anthropic.md')
    texts = {p: (repo / p).read_text(encoding='utf-8') for p in paths}
    problems = []
    for fact in DATA_FACTS:
        said = {}
        for path, text in texts.items():
            found = re.search(rf'^- \*\*{fact}:\*\*(.*?)(?=^- |^\s*$|\Z)', text, flags=re.M | re.S)
            said[path] = _plain(found.group(1)) if found else None
            if not said[path]:
                problems.append(f'{path}: does not say "{fact}"')
        if len({s for s in said.values() if s}) > 1:
            problems.append(f'"{fact}" is not the same text in {", ".join(paths)}')
    return problems


ANTHROPIC_LIMITS = {'Name': 100, 'One-liner': 200, 'Description': 2000}


def check_anthropic_fields(repo: Path) -> list[str]:
    """The text of each limited field of listing/anthropic.md, from its bold label to the next one."""
    text = (repo / 'listing/anthropic.md').read_text(encoding='utf-8')
    problems = []
    for field, limit in ANTHROPIC_LIMITS.items():
        found = re.search(rf'^\*\*{field} \({limit:,}\):\*\*(.*?)(?=^\*\*|^#)', text, flags=re.M | re.S)
        size = len(found.group(1).strip()) if found else 0
        if not 0 < size <= limit:
            problems.append(f'listing/anthropic.md: {field} is {size} characters, it needs 1 to {limit}')
    return problems


def main(repo: Path | None = None) -> int:
    repo = Path(repo) if repo else Path(__file__).resolve().parent.parent
    plugin = repo / PLUGIN_DIR
    problems = [f'{PLUGIN_DIR}/{p}' for p in run(plugin) + check_allowed_files(plugin)]
    problems += check_marketplace(repo) + check_hints_table(repo) + check_listing_copy(repo)
    problems += check_anthropic_fields(repo) + check_data_facts(repo)
    tools_md = tools_md_path(repo)
    if tools_md:
        problems += check_against_server(repo, tools_md)
    else:
        print('Not compared with the server: its TOOLS.md is not on this computer.', file=sys.stderr)
    outside = [repo / 'listing', repo / '.claude-plugin']
    problems += [f'{folder.name}/{p}' for folder in outside for p in check_wording(folder) + check_tool_names(folder)]
    readme = (repo / 'README.md').read_text(encoding='utf-8')
    problems += [f'README.md: selling word {word!r}' for word in _selling_words(readme)]
    problems += [f'README.md: {name} is not a tool of the server' for name in _unknown_tools(readme)]
    for problem in problems:
        print(problem)
    return 1 if problems else 0


if __name__ == '__main__':
    sys.exit(main())
