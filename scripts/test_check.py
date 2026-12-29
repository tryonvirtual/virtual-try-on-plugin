"""Tests for scripts/check.py: each one breaks one directory rule in a minimal passing plugin."""
import contextlib
import io
import json
import os
import re
import struct
import sys
import tempfile
import unittest
import zlib
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent))

import check  # noqa: E402

VERSION = '0.1.0'
PROMPTS = [
    'Which of my products have no try-on?',
    'Switch on try-on for my sunglasses.',
    'How did try-on do last month?',
]
README_LINES = PROMPTS[:2] + ['What stopped shoppers this week?'] + PROMPTS[2:]
PROSE = ' '.join(['word'] * 50)
CODE_BLOCK = '```\n' + ' '.join(['code'] * 200) + '\n```\n'
SKILL = ('---\nname: add-products\ndescription: Add products. Use when asked to add.\n---\n\n'
         'Call `create_product`.\n')
AGENT = ('interface:\n  display_name: "Add products"\n  short_description: "New products"\n'
         '  default_prompt: "Use $add-products to add a product."\n')
AUTH = {'type': 'oauth', 'authorizationUrl': 'https://mcp.tryonvirtual.com/oauth/authorize',
        'tokenUrl': 'https://mcp.tryonvirtual.com/oauth/token', 'client': {'mode': 'cimd'}}


FACTS = ''.join(f'- **{fact}:** some\n  text.\n' for fact in check.DATA_FACTS)


def png(width=512, height=512, extra=b''):
    def chunk(kind, body):
        return struct.pack('>I', len(body)) + kind + body + struct.pack('>I', zlib.crc32(kind + body))
    rows = (b'\0' + b'\0' * 3 * width) * height
    return (b'\x89PNG\r\n\x1a\n' + chunk(b'IHDR', struct.pack('>IIBBBBB', width, height, 8, 2, 0, 0, 0))
            + extra + chunk(b'IDAT', zlib.compress(rows)) + chunk(b'IEND', b''))


def mcp_config(auth=AUTH, **server):
    return {'mcpServers': {'tryon-virtual': {
        'type': 'http', 'url': 'https://mcp.tryonvirtual.com',
        'extensions': {'com.openai': {'auth': auth}}, **server}}}


def claude_manifest(**over):
    m = {'name': 'tryon-virtual', 'version': VERSION, 'description': 'Manage try-on.',
         'author': {'name': 'TryOn Virtual'}, 'license': 'MIT', 'icon': './assets/sample.png'}
    m.update(over)
    return m


def codex_manifest(**over):
    m = {
        'name': 'tryon-virtual', 'version': VERSION, 'description': 'Manage try-on.',
        'author': {'name': 'TryOn Virtual'}, 'skills': './skills/', 'mcpServers': './.mcp.json',
        'interface': {
            'displayName': 'TryOn Virtual', 'shortDescription': 'Manage try-on',
            'longDescription': 'Manage try-on for your store.',
            'developerName': 'TryOn Virtual', 'category': 'Productivity', 'capabilities': ['Read', 'Write'],
            'composerIcon': './assets/sample.png', 'logo': './assets/sample.png',
            'defaultPrompt': list(PROMPTS),
            'websiteURL': 'https://tryonvirtual.com', 'supportURL': 'https://tryonvirtual.com/contact',
            'privacyPolicyURL': 'https://tryonvirtual.com/privacy-policy',
            'termsOfServiceURL': 'https://tryonvirtual.com/terms-of-service',
        },
        'extensions': {'com.openai': {'review': {'test_cases': {
            'positive': [{'description': f'p{i}', 'prompt': f'prompt {i}', 'tools_triggered': 'get_store',
                          'expected_behavior': 'Calls get_store.'} for i in range(5)],
            'negative': [{'description': f'n{i}', 'prompt': f'prompt {i}'} for i in range(3)],
        }}}},
    }
    m.update(over)
    return m


def readme(lines=README_LINES, prose=PROSE):
    asks = '\n'.join(f'- "{line}"' for line in lines)
    return f'# TryOn Virtual\n\n{prose}\n\n## What you can ask\n\n{asks}\n\n{CODE_BLOCK}\n{FACTS}'


def make_plugin(root: Path, *, claude=None, codex=None, readme_text=None, skill=SKILL, mcp=None):
    (root / '.claude-plugin').mkdir()
    (root / '.claude-plugin' / 'plugin.json').write_text(json.dumps(claude or claude_manifest()))
    (root / '.codex-plugin').mkdir()
    (root / '.codex-plugin' / 'plugin.json').write_text(json.dumps(codex or codex_manifest()))
    (root / '.mcp.json').write_text(json.dumps(mcp or mcp_config()))
    (root / 'README.md').write_text(readme() if readme_text is None else readme_text)
    (root / 'LICENSE').write_text('MIT\n')
    (root / 'assets').mkdir()
    (root / 'assets' / 'sample.png').write_bytes(png())
    (root / 'skills' / 'add-products').mkdir(parents=True)
    (root / 'skills' / 'add-products' / 'SKILL.md').write_text(skill)
    (root / 'skills' / 'add-products' / 'agents').mkdir()
    (root / 'skills' / 'add-products' / 'agents' / 'openai.yaml').write_text(AGENT)


def manifest_copy(codex):
    """What listing/openai.md must say of this manifest."""
    interface = codex['interface']
    cases = codex['extensions']['com.openai']['review']['test_cases']
    rows = {'Package name': codex['name'], 'Capabilities': ', '.join(interface['capabilities']),
            **{row: interface[field] for row, field in check.LISTING_ROWS.items()}}
    lines = ['| Field | Limit | Value |', '|---|---|---|', *(f'| {row} | 30 | {value} |' for row, value in rows.items())]
    lines += ['', interface['longDescription'], *interface['defaultPrompt']]
    lines += [c['description'] for kind in cases.values() for c in kind]
    lines += [f'- Prompt: {c["prompt"]}\n   - Tools: `{c["tools_triggered"]}`\n   - Expected: {c["expected_behavior"]}'
              for c in cases['positive']]
    lines += [f'- Prompt: {c["prompt"]}' for c in cases['negative']]
    return '\n'.join(lines) + '\n'


def tools_md(changes=None, drop=()):
    """The server's table, with the hints hints_table() gives; `changes` maps a tool to its three hints."""
    changes = changes or {}
    rows = ['| Tool | Permission | Read-only | Destructive | Open world | Arguments |', '|---|---|---|---|---|---|']
    rows += [f'| `{t}` | `read` | {" | ".join(changes.get(t, ("yes", "no", "no")))} | `product_id` (required) |'
             for t in sorted(check.TOOLS) if t not in drop]
    return '# The tools\n\n' + '\n'.join(rows) + '\n'


def hints_table(drop=(), extra=''):
    rows = [f'| `{t}` | true | false | false | Changes nothing. |' for t in sorted(check.TOOLS) if t not in drop]
    return '\n'.join(rows) + '\n' + extra


def make_repo(repo: Path, *, table=None, one_liner='Manage try-on.'):
    plugin = repo / 'tryon-virtual'
    plugin.mkdir()
    make_plugin(plugin)
    (repo / '.claude-plugin').mkdir()
    (repo / '.claude-plugin' / 'marketplace.json').write_text(
        json.dumps({'plugins': [{'source': './tryon-virtual'}]}))
    (repo / 'README.md').write_text('# TryOn Virtual\n')
    (repo / 'listing').mkdir()
    (repo / 'listing' / 'openai.md').write_text(
        manifest_copy(codex_manifest()) + (hints_table() if table is None else table) + '\n' + FACTS)
    (repo / 'listing' / 'anthropic.md').write_text(
        f'**Name (100):** TryOn Virtual\n\n**One-liner (200):** {one_liner}\n\n'
        '**Description (2,000):**\n\nManage try-on.\n\n**Icon:** the PNG.\n\n' + FACTS)
    return plugin


class CheckTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)

    def plugin(self, **kw):
        make_plugin(self.root, **kw)
        return self.root

    def problems(self, **kw):
        return check.run(self.plugin(**kw))

    def assert_reported(self, problems, *needles):
        text = '\n'.join(problems)
        for needle in needles:
            self.assertIn(needle, text, problems)

    def test_a_complete_plugin_has_no_problems(self):
        self.assertEqual(self.problems(), [])

    def test_a_complete_plugin_has_only_allowed_files(self):
        self.assertEqual(check.check_allowed_files(self.plugin()), [])

    def test_a_script_in_the_plugin_is_reported(self):
        root = self.plugin()
        (root / 'tool.py').write_text('print(1)\n')
        self.assert_reported(check.check_allowed_files(root), 'tool.py', 'file type')

    def test_a_shebang_in_an_allowed_file_is_reported(self):
        root = self.plugin()
        (root / 'run.md').write_text('#!/bin/sh\necho hi\n')
        self.assert_reported(check.check_allowed_files(root), 'run.md', '#!')

    def test_the_marketplace_points_at_the_plugin_folder(self):
        (self.root / '.claude-plugin').mkdir()
        (self.root / '.claude-plugin' / 'marketplace.json').write_text(json.dumps({'plugins': [{'source': './'}]}))
        self.assert_reported(check.check_marketplace(self.root), './tryon-virtual')

    def test_version_mismatch_is_reported(self):
        self.assert_reported(self.problems(claude=claude_manifest(version='0.1.9')), 'version', '0.1.9')

    def test_display_name_over_30_is_reported(self):
        codex = codex_manifest()
        codex['interface']['displayName'] = 'x' * 31
        self.assert_reported(self.problems(codex=codex), 'displayName', '30')

    def test_short_description_over_30_is_reported(self):
        codex = codex_manifest()
        codex['interface']['shortDescription'] = 'x' * 31
        self.assert_reported(self.problems(codex=codex), 'shortDescription', '30')

    def test_long_description_over_4000_is_reported(self):
        codex = codex_manifest()
        codex['interface']['longDescription'] = 'x' * 4001
        self.assert_reported(self.problems(codex=codex), 'longDescription', '4000')

    def test_unknown_category_is_reported(self):
        codex = codex_manifest()
        codex['interface']['category'] = 'Try-on'
        self.assert_reported(self.problems(codex=codex), 'category', 'Try-on')

    def test_four_starter_prompts_are_reported(self):
        codex = codex_manifest()
        codex['interface']['defaultPrompt'] = PROMPTS + ['What stopped shoppers this week?']
        self.assert_reported(self.problems(codex=codex), 'defaultPrompt', '3')

    def test_starter_prompt_with_mention_is_reported(self):
        codex = codex_manifest()
        codex['interface']['defaultPrompt'] = ['Ask @TryOn for results'] + PROMPTS[1:]
        self.assert_reported(self.problems(codex=codex), 'defaultPrompt', '@')

    def test_starter_prompt_missing_from_readme_is_reported(self):
        codex = codex_manifest()
        codex['interface']['defaultPrompt'] = ['Switch on the hats.'] + PROMPTS[1:]
        self.assert_reported(self.problems(codex=codex), 'What you can ask', 'Switch on the hats.')

    def test_test_case_counts_other_than_5_and_3_are_reported(self):
        codex = codex_manifest()
        cases = codex['extensions']['com.openai']['review']['test_cases']
        cases['positive'].pop()
        cases['negative'].append({'description': 'n3', 'prompt': 'p'})
        self.assert_reported(self.problems(codex=codex), 'positive', '5', 'negative', '3')

    def test_positive_case_missing_expected_behavior_is_reported(self):
        codex = codex_manifest()
        del codex['extensions']['com.openai']['review']['test_cases']['positive'][2]['expected_behavior']
        self.assert_reported(self.problems(codex=codex), 'expected_behavior')

    def test_skill_without_skill_md_is_reported(self):
        root = self.plugin()
        (root / 'skills' / 'empty').mkdir()
        self.assert_reported(check.run(root), 'skills/empty', 'SKILL.md')

    def test_skill_name_not_matching_folder_is_reported(self):
        self.assert_reported(self.problems(skill=SKILL.replace('name: add-products', 'name: add')),
                             'add-products', 'name')

    def test_skill_description_over_1024_is_reported(self):
        long = SKILL.replace('Use when asked to add.', 'x' * 1030)
        self.assert_reported(self.problems(skill=long), 'description', '1024')

    def test_skill_with_metadata_field_is_reported(self):
        self.assert_reported(self.problems(skill=SKILL.replace('---\n\n', 'metadata: x\n---\n\n', 1)),
                             'metadata')

    def test_combined_skill_name_over_64_is_reported(self):
        root = self.plugin()
        name = 'a' * 60
        (root / 'skills' / name).mkdir()
        (root / 'skills' / name / 'SKILL.md').write_text(SKILL.replace('add-products', name))
        self.assert_reported(check.run(root), name, '64')

    def test_orphan_reference_file_is_reported(self):
        root = self.plugin()
        (root / 'skills' / 'add-products' / 'references').mkdir()
        (root / 'skills' / 'add-products' / 'references' / 'x.md').write_text('x')
        self.assert_reported(check.run(root), 'references/x.md', 'mention')

    def test_missing_reference_file_is_reported(self):
        self.assert_reported(self.problems(skill=SKILL + 'See references/gone.md.\n'), 'references/gone.md')

    def test_reference_path_case_mismatch_is_reported(self):
        root = self.plugin(skill=SKILL + 'See references/Store-Types.md.\n')
        (root / 'skills' / 'add-products' / 'references').mkdir()
        (root / 'skills' / 'add-products' / 'references' / 'store-types.md').write_text('x')
        problems = check.run(root)
        self.assert_reported(problems, 'references/Store-Types.md')
        self.assert_reported(problems, 'references/store-types.md')

    def test_readme_under_40_prose_words_is_reported(self):
        short = '# TryOn Virtual\n\nfive prose words only here\n\n' + CODE_BLOCK  # 200 words, all in a code block
        self.assert_reported(self.problems(readme_text=short), 'README', '40')

    def test_em_dash_in_readme_skill_or_manifest_is_reported(self):
        with self.subTest('readme'):
            self.assert_reported(self.problems(readme_text=readme(prose=PROSE + ' a — b')), 'README.md', 'em-dash')
        self.setUp()
        with self.subTest('skill'):
            self.assert_reported(self.problems(skill=SKILL + 'a — b\n'), 'SKILL.md', 'em-dash')
        self.setUp()
        with self.subTest('manifest'):
            self.assert_reported(self.problems(claude=claude_manifest(description='a — b')),
                                 'plugin.json', 'em-dash')

    def test_a_bundled_image_path_in_backticks_is_reported(self):
        # The directory holds a plugin for review when a bundled image's path is written in backticks
        # or a code block; Markdown image syntax is the allowed form.
        root = self.plugin(readme_text=readme(prose=PROSE + ' the icon is `assets/sample.png` here'))
        self.assert_reported(check.run(root), 'README.md', 'assets/sample.png', 'backticks')

    def test_stray_system_file_is_reported(self):
        root = self.plugin()
        (root / 'skills' / '.DS_Store').write_bytes(b'\0')
        self.assert_reported(check.run(root), '.DS_Store')

    def test_non_image_file_over_256_kib_is_reported(self):
        root = self.plugin()
        (root / 'skills' / 'add-products' / 'big.md').write_text('x' * (256 * 1024 + 1))
        self.assert_reported(check.run(root), 'big.md', '256')

    def test_mcp_server_without_https_or_type_http_is_reported(self):
        self.assert_reported(self.problems(mcp={'mcpServers': {'s': {'type': 'sse', 'url': 'http://x'}}}),
                             '.mcp.json')

    def test_mcp_server_without_openai_sign_in_is_reported(self):
        self.assert_reported(self.problems(mcp=mcp_config(auth={})), 'auth must have type "oauth"')

    def test_mcp_dynamic_registration_needs_its_url(self):
        auth = {**AUTH, 'client': {'mode': 'dcr'}}
        self.assert_reported(self.problems(mcp=mcp_config(auth=auth)), 'registrationUrl')

    def test_mcp_unknown_client_mode_is_reported(self):
        self.assert_reported(self.problems(mcp=mcp_config(auth={**AUTH, 'client': {}})), 'client.mode')

    def test_another_publisher_name_is_reported(self):
        codex = codex_manifest()
        codex['interface']['developerName'] = 'Someone Else'
        self.assert_reported(self.problems(codex=codex), 'developerName', 'Someone Else')

    def test_a_skill_without_openai_yaml_is_reported(self):
        root = self.plugin()
        (root / 'skills' / 'add-products' / 'agents' / 'openai.yaml').unlink()
        self.assert_reported(check.run(root), 'agents/openai.yaml')

    def test_an_openai_yaml_prompt_for_another_skill_is_reported(self):
        root = self.plugin()
        (root / 'skills' / 'add-products' / 'agents' / 'openai.yaml').write_text(
            AGENT.replace('$add-products', '$connect'))
        self.assert_reported(check.run(root), '$add-products')

    def test_selling_words_are_reported(self):
        for sentence in ('Upgrade for more.', 'See our pricing.', 'It is billed monthly.', 'Start a free trial.',
                         'Your plan has it.', 'A discount code.'):
            with self.subTest(sentence):
                self.setUp()
                self.assert_reported(self.problems(skill=SKILL + sentence + '\n'), 'SKILL.md', 'selling word')

    def test_words_that_only_look_like_selling_are_allowed(self):
        self.assertEqual(self.problems(skill=SKILL + 'Explain, plant, priceless, freely, billboard.\n'), [])

    def test_naming_the_plan_field_is_the_only_exception(self):
        self.assertEqual(self.problems(skill=SKILL + "It returns the name of the\nstore's plan.\n"), [])
        for sentence in ("Change the store's plan.", 'The name of a plan.', "The name of the store's plans."):
            with self.subTest(sentence):
                self.setUp()
                self.assert_reported(self.problems(skill=SKILL + sentence + '\n'), 'selling word')

    def test_repeating_the_answer_about_the_plan_is_allowed(self):
        self.assertEqual(self.problems(skill=SKILL + "Say: This store's plan\ndoes not include that.\n"), [])
        self.setUp()
        self.assert_reported(self.problems(skill=SKILL + "This store's plan does not include that report.\n"),
                             'selling word')

    def test_a_tool_the_server_does_not_have_is_reported(self):
        self.assert_reported(self.problems(skill=SKILL + 'Call `get_sales_after_tryon`.\n'),
                             'get_sales_after_tryon')

    def test_an_unknown_tool_in_a_test_case_is_reported(self):
        codex = codex_manifest()
        codex['extensions']['com.openai']['review']['test_cases']['positive'][0]['tools_triggered'] = \
            'get_store, start_tryon'
        self.assert_reported(self.problems(codex=codex), 'start_tryon')

    def test_an_icon_that_is_not_square_or_too_small_is_reported(self):
        root = self.plugin()
        for size in ((512, 600), (128, 128)):
            with self.subTest(size):
                (root / 'assets' / 'sample.png').write_bytes(png(*size))
                self.assert_reported(check.run(root), 'square', f'{size[0]}x{size[1]}')

    def test_icon_metadata_is_reported(self):
        text = b'Comment\0made by hand'
        chunk = struct.pack('>I', len(text)) + b'tEXt' + text + struct.pack('>I', zlib.crc32(b'tEXt' + text))
        root = self.plugin()
        (root / 'assets' / 'sample.png').write_bytes(png(extra=chunk))
        self.assert_reported(check.run(root), 'tEXt')

    def test_icon_bytes_that_read_as_a_command_are_reported(self):
        root = self.plugin()
        (root / 'assets' / 'sample.png').write_bytes(png() + b'IRm')
        self.assert_reported(check.run(root), 'IRm', 'recompress')

    def test_a_missing_icon_is_reported(self):
        root = self.plugin()
        (root / 'assets' / 'sample.png').unlink()
        self.assert_reported(check.run(root), './assets/sample.png')


class RepositoryTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.repo = Path(tmp.name) / 'plugin'
        self.repo.mkdir()
        self.tools_md = Path(tmp.name) / 'TOOLS.md'  # not there unless a test writes it
        env = mock.patch.dict(os.environ, {'TRYON_TOOLS_MD': str(self.tools_md)})
        env.start()
        self.addCleanup(env.stop)

    def main(self):
        """(exit code, printed problems); what is said beside them is in self.said."""
        out, err = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            code = check.main(self.repo)
        self.said = err.getvalue()
        return code, out.getvalue()

    def test_a_complete_repository_passes(self):
        make_repo(self.repo)
        self.assertEqual(self.main(), (0, ''))

    def test_a_problem_in_the_plugin_fails(self):
        plugin = make_repo(self.repo)
        (plugin / 'skills' / '.DS_Store').write_bytes(b'\0')
        code, out = self.main()
        self.assertEqual(code, 1)
        self.assertIn('tryon-virtual/skills/.DS_Store', out)

    def test_a_tool_without_a_hints_row_is_reported(self):
        make_repo(self.repo, table=hints_table(drop={'get_store'}))
        self.assertIn('no complete hints row for get_store', self.main()[1])

    def test_a_hints_row_for_an_unknown_tool_is_reported(self):
        make_repo(self.repo, table=hints_table(extra='| `delete_store` | false | true | true | Gone. |\n'))
        self.assertIn('hints row for delete_store', self.main()[1])

    def test_a_read_only_destructive_row_is_reported(self):
        make_repo(self.repo, table=hints_table(
            drop={'get_store'}, extra='| `get_store` | true | true | false | Both. |\n'))
        self.assertIn('get_store is read-only and destructive', self.main()[1])

    def test_listing_text_that_differs_from_the_manifest_is_reported(self):
        make_repo(self.repo)
        path = self.repo / 'listing' / 'openai.md'
        complete = path.read_text()
        for text in (PROMPTS[0], 'n1', 'p1', 'Manage try-on for your store.'):
            with self.subTest(text):
                path.write_text(complete.replace(text, 'something else'))
                self.assertIn(f'lacks this text of the manifest: {text!r}', self.main()[1])
        for text in ('Tools: `get_store`', 'Expected: Calls get_store.'):
            with self.subTest(text):
                path.write_text(complete.replace(text, 'something else', 1))
                self.assertIn("lacks this text of the manifest: 'Prompt: prompt 0 - Tools", self.main()[1])

    def test_each_row_of_the_listing_is_compared_as_a_whole(self):
        make_repo(self.repo)
        path = self.repo / 'listing' / 'openai.md'
        complete = path.read_text()
        for row in ('Package name', 'Capabilities', *check.LISTING_ROWS):
            with self.subTest(row):
                changed, times = re.subn(rf'^(\| {row} \| 30 \| .*) \|$', r'\1x |', complete, flags=re.M)
                self.assertEqual(times, 1)
                path.write_text(changed)
                self.assertIn(f'the row {row!r} says', self.main()[1])
                path.write_text(re.sub(rf'^\| {row} \|.*\n', '', complete, flags=re.M))
                self.assertIn(f'the row {row!r} says None', self.main()[1])

    def test_the_server_table_is_skipped_with_a_note_when_it_is_not_there(self):
        make_repo(self.repo)
        self.assertEqual(self.main(), (0, ''))
        self.assertIn('Not compared with the server', self.said)

    def test_a_listing_equal_to_the_server_table_passes(self):
        make_repo(self.repo)
        self.tools_md.write_text(tools_md())
        self.assertEqual(self.main(), (0, ''))
        self.assertEqual(self.said, '')

    def test_hints_other_than_the_servers_are_reported(self):
        make_repo(self.repo)
        for hints in (('no', 'no', 'no'), ('yes', 'yes', 'no'), ('yes', 'no', 'yes')):
            with self.subTest(hints):
                self.tools_md.write_text(tools_md({'get_store': hints}))
                self.assertIn('hints of get_store', self.main()[1])

    def test_a_tool_the_server_lost_is_reported(self):
        make_repo(self.repo)
        self.tools_md.write_text(tools_md(drop={'get_store'}))
        self.assertIn('TOOLS has get_store, which the server does not', self.main()[1])

    def test_a_tool_the_server_gained_is_reported(self):
        make_repo(self.repo)
        self.tools_md.write_text(tools_md() + '| `get_hats` | `read` | yes | no | no | none |\n')
        self.assertIn('TOOLS lacks get_hats', self.main()[1])

    def test_an_argument_no_tool_has_is_reported(self):
        plugin = make_repo(self.repo)
        self.tools_md.write_text(tools_md())
        skill = plugin / 'skills' / 'add-products' / 'SKILL.md'
        skill.write_text(SKILL + 'Send `product_id`.\n')
        self.assertEqual(self.main(), (0, ''))
        skill.write_text(SKILL + 'Send `product_ref`.\n')
        self.assertIn('product_ref is not a tool, an argument', self.main()[1])

    def test_release_notes_missing_from_the_listing_are_reported(self):
        plugin = make_repo(self.repo)
        codex = codex_manifest()
        codex['extensions']['com.openai']['publication'] = {'release_notes': 'Adds hats.'}
        (plugin / '.codex-plugin' / 'plugin.json').write_text(json.dumps(codex))
        self.assertIn('Adds hats.', self.main()[1])

    def test_data_facts_that_differ_between_files_are_reported(self):
        make_repo(self.repo)
        path = self.repo / 'listing' / 'anthropic.md'
        path.write_text(path.read_text().replace('- **What it logs:** some', '- **What it logs:** other'))
        self.assertIn('"What it logs" is not the same text', self.main()[1])

    def test_a_missing_data_fact_is_reported(self):
        make_repo(self.repo)
        path = self.repo / 'listing' / 'openai.md'
        path.write_text(path.read_text().replace('- **What it returns:**', '- **Something:**'))
        self.assertIn('listing/openai.md: does not say "What it returns"', self.main()[1])

    def test_an_unknown_tool_in_the_root_readme_is_reported(self):
        make_repo(self.repo)
        (self.repo / 'README.md').write_text('# TryOn Virtual\n\nCall `delete_product`.\n')
        self.assertIn('README.md: delete_product is not a tool', self.main()[1])

    def test_an_anthropic_field_over_its_limit_is_reported(self):
        make_repo(self.repo, one_liner='x' * 201)
        self.assertIn('One-liner is 201 characters', self.main()[1])

    def test_a_selling_word_outside_the_plugin_is_reported(self):
        make_repo(self.repo)
        (self.repo / 'README.md').write_text('# TryOn Virtual\n\nStart a trial.\n')
        (self.repo / 'listing' / 'notes.md').write_text('See pricing.\n')
        out = self.main()[1]
        self.assertIn("README.md: selling word 'trial'", out)
        self.assertIn("listing/notes.md: selling word 'pricing'", out)


if __name__ == '__main__':
    unittest.main()
