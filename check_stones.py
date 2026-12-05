"""从融石图鉴枚举双辅配方，并核对图鉴列出的实战搭配。"""

from itertools import combinations
from pathlib import Path


def check_pool(section):
    heading, *lines = section.splitlines()
    weapon = heading.split(' · ')[0]
    rows = {'主石': [], '辅石': [], '搭配': []}
    table = None
    for line in lines:
        if not line.startswith('|'):
            table = None
            continue
        cells = [cell.strip() for cell in line.strip('|').split('|')]
        if cells[0] in rows:
            table = cells[0]
        elif table and not cells[0].startswith('---'):
            rows[table].append(cells)

    mains = {row[0]: [] for row in rows['主石']}
    for support, compatible, _ in rows['辅石']:
        for main in compatible.split('、'):
            mains[main].append(support)

    builds = set()
    for main, supports in mains.items():
        pairs = list(combinations(supports, 2))
        if len(pairs) < 2 or len(set(supports)) != len(supports):
            raise ValueError(f'{weapon}系{main}缺少不同的双辅选择或记载重复')
        print(weapon, main, ' / '.join('＋'.join(pair) for pair in pairs))
        builds.update((main, frozenset(pair)) for pair in pairs)
    for example, wave, elite in rows['搭配']:
        main, first, second = example.split('＋')
        if (main, frozenset([first, second])) not in builds or not wave or not elite:
            raise ValueError(f'{example}搭配无效或缺少适用场景')
    if not rows['搭配']:
        raise ValueError(f'{weapon}系缺少示例')
    return len(builds)


if __name__ == '__main__':
    catalog = (Path(__file__).resolve().parent / 'docs' / 'gameplay' / '融石图鉴.md').read_text(encoding='utf-8')
    pools = catalog.split('\n## ')[1:]
    if {section.split(' · ')[0] for section in pools} != {'刀', '剑', '弓', '杖'}:
        raise ValueError('四系石池不完整')
    print('合计双辅配方', sum(check_pool(section) for section in pools))
