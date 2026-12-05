"""Atheris fuzz harness for the pure moderation helpers.

The helpers in ``app.moderation_ext`` run on every message the bot sees, on
attacker-controlled text, and they are pure functions with no gateway
dependency — exactly the surface worth fuzzing. A pathological regex, an
unhandled type or an index error here is a moderation bypass or a gateway
stall, not a cosmetic bug.

Run locally::

    python fuzz/fuzz_moderation_ext.py -max_total_time=60

Run under ClusterFuzzLite: see ``.clusterfuzzlite/build.sh``.
"""

from __future__ import annotations

import sys
from datetime import UTC, datetime
from pathlib import Path

# Resolve the repository root both when run in place (fuzz/ is one level down)
# and when ClusterFuzzLite copies this harness into $OUT beside a copy of app/.
for candidate in (Path(__file__).resolve().parent.parent, Path.cwd()):
    if (candidate / "app").is_dir():
        sys.path.insert(0, str(candidate))
        break

import atheris  # noqa: E402 - sys.path must be set before importing app/moderation_ext

with atheris.instrument_imports():
    from app import moderation_ext as mod

ALLOWLIST = ["discord.com", "github.com", "wickedyoda.com"]
RULES = [
    {"pattern": r"(?i)free\s*nitro", "reason": "nitro scam"},
    {"pattern": r"(?i)\bdiscord\.gift/", "reason": "gift scam"},
]
BLOCKED_EXTENSIONS = ["exe", "bat", "cmd", "com", "scr", "msi", "ps1", "vbs"]
SETTINGS = {
    "duplicate_threshold": 3,
    "mention_limit": 5,
    "emoji_limit": 10,
    "caps_ratio": 0.7,
}


def TestOneInput(data: bytes) -> None:
    fdp = atheris.FuzzedDataProvider(data)
    text = fdp.ConsumeUnicodeNoSurrogates(fdp.ConsumeIntInRange(0, 4096))

    mod.contains_invite(text)

    urls = mod.extract_urls(text)
    for url in urls[:16]:
        mod.url_allowed(url, ALLOWLIST)

    mod.match_regex_rules(text, RULES)

    mod.detect_spam(
        content=text,
        recent_contents=[text, text[:256]],
        mention_count=fdp.ConsumeIntInRange(0, 50),
        emoji_count=fdp.ConsumeIntInRange(0, 50),
        settings=SETTINGS,
    )

    mod.attachment_violation(
        [{"filename": text[:120], "size": fdp.ConsumeIntInRange(0, 60_000_000)}],
        BLOCKED_EXTENSIONS,
        fdp.ConsumeIntInRange(0, 100),
    )

    mod.in_quiet_hours(
        datetime.now(UTC),
        fdp.ConsumeIntInRange(-50, 50),
        fdp.ConsumeIntInRange(-50, 50),
    )


def main() -> None:
    atheris.Setup(sys.argv, TestOneInput)
    atheris.Fuzz()


if __name__ == "__main__":
    main()
