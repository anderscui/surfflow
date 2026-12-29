# coding=utf-8
import asyncio
from collections import Counter
from datetime import datetime
from pathlib import Path

from watchfiles import awatch, Change

from surfflow_server.config import logger, SOURCE_DIRS


STOPWORDS = ('/Firefox/Profiles/', '/JetBrains/PyCharm', '/JetBrains/DataGrip', '/Google/Chrome/',
             '/com.tencent.xinWeChat/', '/com.tencent.WeWorkMac/', '/Users/andersc/Library/',
             '/works/volumes/', '/Photos Library.photoslibrary', '/.wecom-dayuan/',
             '/.cache/uv/', '/andersc/.codex/', '/.cc-switch/', '/.vscode/', '/.copilot/',
             '/.workbuddy/', '/.docker/', '/.docker/buildx/', '/.oh-my-zsh/',
             '/.Trash/',)

WATCH_DIR = Path.home()
logger.debug(f'watching dir: {WATCH_DIR}')
INDEX_DIRS = [sd for sd in SOURCE_DIRS if sd.is_relative_to(WATCH_DIR)]
logger.debug(f'indexing dir: {INDEX_DIRS}')

REPORT_INTERVAL = 30 * 60

# 本周期内发生变化的文件及其变化类型
pending_changes: dict[Path, set[Change]] = {}

# 本周期内的事件统计
event_counts = Counter()


def should_ignore(filepath: str) -> bool:
    return any(kw in filepath for kw in STOPWORDS)


def is_indexable(path: Path) -> bool:
    return any(
        path.is_relative_to(directory)
        for directory in INDEX_DIRS
    )


async def watch_files():
    logger.info(f'Watching directory: {WATCH_DIR}', )

    async for changes in awatch(WATCH_DIR):
        event_counts['batches'] += 1
        event_counts['received'] += len(changes)

        for action, filepath in changes:
            if should_ignore(filepath):
                event_counts['ignored'] += 1
                continue

            path = Path(filepath)

            pending_changes.setdefault(path, set()).add(action)
            event_counts['accepted'] += 1


def print_report(
    changes: dict[Path, set[Change]],
    counts: Counter,
    started_at: datetime,
    ended_at: datetime,
):
    indexable = {
        path: actions
        for path, actions in changes.items()
        if is_indexable(path)
    }

    others = {
        path: actions
        for path, actions in changes.items()
        if not is_indexable(path)
    }

    lines = [
        '',
        '=' * 72,
        'FILE WATCH REPORT',
        '=' * 72,
        f'Period: {started_at:%Y-%m-%d %H:%M:%S}'
        f' ~ {ended_at:%H:%M:%S}',
        '',
        f'Event batches:       {counts["batches"]:>8,}',
        f'Received events:     {counts["received"]:>8,}',
        f'Ignored events:      {counts["ignored"]:>8,}',
        f'Accepted events:     {counts["accepted"]:>8,}',
        f'Unique paths:        {len(changes):>8,}',
        f'Index candidates:    {len(indexable):>8,}',
        f'Other paths:         {len(others):>8,}',
    ]

    for title, group in (
        ('INDEX CANDIDATES', indexable),
        ('OTHER CHANGES', others),
    ):
        lines.extend([
            '',
            f'--- {title} ({len(group)}) ---',
        ])

        for path, actions in sorted(group.items()):
            action_names = ', '.join(
                action.name.upper()
                for action in sorted(actions)
            )

            lines.append(f'[{action_names}] {path}')

    lines.append('=' * 72)

    print('\n'.join(lines), flush=True)


async def report_changes(interval: int = REPORT_INTERVAL):
    started_at = datetime.now()

    while True:
        await asyncio.sleep(interval)

        ended_at = datetime.now()

        changes = pending_changes.copy()
        counts = event_counts.copy()

        pending_changes.clear()
        event_counts.clear()

        print_report(
            changes,
            counts,
            started_at,
            ended_at,
        )

        started_at = ended_at


async def main():
    async for changes in awatch(WATCH_DIR):
        # changes is a `set`
        changes = [(action, fp) for action, fp in changes if not any(kw in fp for kw in STOPWORDS)]
        if not changes:
            continue
        # if all(any(kw in change[1] for kw in stopwords) for change in changes):
        #     continue
        print(changes)


async def main2():
    await asyncio.gather(
        watch_files(),
        report_changes(interval=REPORT_INTERVAL)
    )


if __name__ == '__main__':
    # asyncio.run(main())
    asyncio.run(main2())
