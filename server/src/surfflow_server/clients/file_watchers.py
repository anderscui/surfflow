# coding=utf-8
import asyncio
from watchfiles import awatch

stopwords = ('/Firefox/Profiles/', '/JetBrains/PyCharm', '/JetBrains/DataGrip', '/Google/Chrome/',
             '/com.tencent.xinWeChat/', '/com.tencent.WeWorkMac/', '/Users/andersc/Library/',
             '/works/volumes/', '/Photos Library.photoslibrary', '/.wecom-dayuan/',
             '/.cache/uv/', '/andersc/.codex/', '/.cc-switch/', '/.vscode/',
             '/.workbuddy/', '/.docker/', '/.docker/buildx/',
             '/.Trash/',)

async def main():
    async for changes in awatch('/Users/andersc'):
        # changes is a `set`
        changes = [(action, fp) for action, fp in changes if not any(kw in fp for kw in stopwords)]
        if not changes:
            continue
        # if all(any(kw in change[1] for kw in stopwords) for change in changes):
        #     continue
        print(changes)

asyncio.run(main())
