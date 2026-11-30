import argparse
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MODES = {
    'balance': ('KQ Balance', 'Default adaptive developer workflow for everyday coding, features, bug fixes, debugging, reviews, UI, refactors and snippets in any language. Balance speed, usage and confidence; use unless the user selects another KQ edition.', 'Adaptive coding with focused verification'),
    'deep': ('KQ Deep', 'Confidence-first developer workflow for explicitly selected deep engineering, hard debugging, architecture, complex reviews, performance and high-risk changes in any language. Use when the user requests KQ Deep; not as an additional edition.', 'Deep investigation and risk-based verification'),
    'economy': ('KQ Economy', 'Cost-first developer workflow for explicitly selected token-efficient, API-budget or long coding sessions in any language. Use when the user requests KQ Economy; not as an additional edition.', 'Reduce avoidable context and API usage'),
    'fast': ('KQ Fast', 'Latency-first developer workflow for explicitly selected rapid fixes, small features and quick coding iterations in any language. Use when the user requests KQ Fast; not as an additional edition.', 'Quick edits with necessary verification'),
}

def files(mode):
    title, description, short = MODES[mode]
    name = f'kq-{mode}'
    core = (ROOT / 'authoring/core.md').read_text(encoding='utf-8').strip()
    policy = (ROOT / f'authoring/{mode}.md').read_text(encoding='utf-8').strip()
    skill = f'---\nname: {name}\ndescription: {description}\n---\n\n# {title}\n\n{policy}\n\n{core}\n'
    metadata = f'interface:\n  display_name: "{title}"\n  short_description: "{short}"\n  default_prompt: "Use ${name} to complete this coding task."\n  icon_small: assets/icon.svg\n  icon_large: assets/icon.svg\npolicy:\n  allow_implicit_invocation: {str(mode == "balance").lower()}\n'
    return {'SKILL.md': skill.encode(), 'agents/openai.yaml': metadata.encode(), 'assets/icon.svg': (ROOT / 'docs/original-icon.svg').read_bytes()}

def main():
    parser = argparse.ArgumentParser(description='Build or check standalone KQ editions from shared source.')
    parser.add_argument('--check', action='store_true')
    args = parser.parse_args()
    errors = []
    for mode in MODES:
        folder = ROOT / 'skills' / f'kq-{mode}'
        for name, content in files(mode).items():
            path = folder / name
            if args.check:
                if not path.is_file() or path.read_bytes() != content:
                    errors.append(str(path.relative_to(ROOT)))
            else:
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_bytes(content)
    if errors:
        parser.exit(1, 'Generated files out of date:\n' + '\n'.join(errors) + '\n')
    print('Four standalone editions are ' + ('in sync.' if args.check else 'generated.'))

if __name__ == '__main__':
    main()
