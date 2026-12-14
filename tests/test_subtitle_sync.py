"""Tests for subtitle selection and syncing."""

from __future__ import annotations

import os
import shutil
import time
from typing import TYPE_CHECKING

import pytest
from invoke import Config, Context

from conjuring.spells.media import sync_subtitle

if TYPE_CHECKING:
    from pathlib import Path


@pytest.fixture
def subtitle_tools(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    """Use real fd and replace the interactive picker and slow sync tool."""
    if not shutil.which("fd"):
        pytest.skip("fd is required")
    bin_dir = tmp_path / "bin"
    bin_dir.mkdir()
    log = tmp_path / "events"

    picker = bin_dir / "fzf"
    picker.write_text(
        """#!/bin/sh
for arg; do
    case "$arg" in
        --preview=*) preview=${arg#--preview=} ;;
    esac
done
IFS= read -r selected || exit 1
if [ -n "$preview" ]; then
    printf 'pick %s\\n' "$selected" >> "$EVENTS"
    sed 's/^/offer /' >> "$EVENTS"
    export SELECTED="$selected"
    command=$(printf '%s' "$preview" | sed 's/{}/"$SELECTED"/g')
    sh -c "$command" > "$EVENTS.preview"
    [ -z "$CANCEL_ON" ] || [ "$selected" != "$CANCEL_ON" ] || exit 130
fi
printf '%s\\n' "$selected"
""",
    )
    sync = bin_dir / "ffsubsync"
    sync.write_text(
        """#!/bin/sh
[ "$1" = --max-offset-seconds ] && [ "$2" = 600 ] &&
    [ "$3" = --overwrite-input ] && [ "$5" = -i ] || exit 2
printf 'sync %s : %s\\n' "$4" "$6" >> "$EVENTS"
""",
    )

    for tool in (picker, sync):
        tool.chmod(0o755)
    monkeypatch.setenv("PATH", str(bin_dir), prepend=":")
    monkeypatch.setenv("EVENTS", str(log))
    monkeypatch.chdir(tmp_path)
    return log


def test_selects_all_subtitles_before_syncing(tmp_path: Path, subtitle_tools: Path) -> None:
    first = tmp_path / "Season 1"
    second = tmp_path / "Season 2" / "Extras"
    first.mkdir()
    second.mkdir(parents=True)
    episode_one = first / "Episode [01].mkv"
    episode_two = second / "Episode 02's.MP4"
    for path in (episode_one, episode_two, second / "Episode 03.mov", second / "Trailer.avi"):
        path.touch()
    subtitle_one = first / "Episode [01].en.srt"
    alternate = first / "Episode [01].fr.ass"
    subtitle_two = second / "Episode 02's.srt"
    (first / "._Episode [01].mkv").touch()
    for path in (
        subtitle_one,
        alternate,
        subtitle_two,
        first / "._Episode [01].en.srt",
        first / "episode [01].srt",
        first / "Wrong Episode [01].srt",
        first / "Episode [01].txt",
        first / "Episode [01].upper.SRT",
        first / "Episode 02's.srt",
        second / "Trailer.srt",
    ):
        path.write_text("subtitle")

    sync_subtitle.body(Context(), "Episode", ["1", "Season 2"], skip_recent_hours=0)

    assert subtitle_tools.read_text().splitlines() == [
        f"pick {subtitle_one}",
        f"offer {alternate}",
        f"pick {subtitle_two}",
        f"sync {episode_one} : {subtitle_one}",
        f"sync {episode_two} : {subtitle_two}",
    ]


def test_subtitle_preview_shows_only_first_100_lines(tmp_path: Path, subtitle_tools: Path) -> None:
    (tmp_path / "Movie.mp4").touch()
    subtitle = tmp_path / "Movie's.srt"
    lines = [f"Subtitle line {number}" for number in range(1, 106)]
    subtitle.write_text("\n".join(lines) + "\n")

    sync_subtitle.body(Context(Config(overrides={"run": {"in_stream": False}})), "Movie", skip_recent_hours=0)

    assert subtitle_tools.with_suffix(".preview").read_text().splitlines() == lines[:100]


def test_cancel_leaves_all_subtitles_unsynced(
    tmp_path: Path, subtitle_tools: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    for name in ("Episode 1", "Episode 2"):
        (tmp_path / f"{name}.mkv").touch()
        (tmp_path / f"{name}.srt").write_text("subtitle")
    cancelled = tmp_path / "Episode 2.srt"
    monkeypatch.setenv("CANCEL_ON", str(cancelled))

    sync_subtitle.body(Context(), dir_=["."], skip_recent_hours=0)

    assert subtitle_tools.read_text().splitlines() == [
        f"pick {tmp_path / 'Episode 1.srt'}",
        f"pick {cancelled}",
    ]


def test_batch_filters_by_literal_partial_name(tmp_path: Path, subtitle_tools: Path) -> None:
    video = tmp_path / "Episode [01].mkv"
    subtitle = video.with_suffix(".srt")
    video.touch()
    subtitle.write_text("subtitle")

    sync_subtitle.body(Context(), "Episode [01]", ["."], skip_recent_hours=0)

    assert subtitle_tools.read_text().splitlines() == [f"pick {subtitle}", f"sync {video} : {subtitle}"]


def test_batch_does_not_sync_same_subtitle_twice(tmp_path: Path, subtitle_tools: Path) -> None:
    (tmp_path / "Episode.mkv").touch()
    (tmp_path / "Episode.mp4").touch()
    subtitle = tmp_path / "Episode.srt"
    subtitle.write_text("subtitle")

    with pytest.raises(SystemExit) as error:
        sync_subtitle.body(Context(), dir_=["."], skip_recent_hours=0)

    assert error.value.code == 1
    assert subtitle_tools.read_text().splitlines() == [f"pick {subtitle}", f"pick {subtitle}"]


def test_batch_prefers_exact_directory_name(tmp_path: Path, subtitle_tools: Path) -> None:
    (tmp_path / "Season 1").mkdir()
    exact = tmp_path / "1"
    exact.mkdir()
    video = exact / "Episode.mkv"
    subtitle = video.with_suffix(".srt")
    video.touch()
    subtitle.write_text("subtitle")

    sync_subtitle.body(Context(), dir_=["1"], skip_recent_hours=0)

    assert subtitle_tools.read_text().splitlines() == [f"pick {subtitle}", f"sync {video} : {subtitle}"]


def test_batch_reports_ambiguous_directory_name(
    tmp_path: Path, subtitle_tools: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    (tmp_path / "Season 1").mkdir()
    (tmp_path / "Season 10").mkdir()

    with pytest.raises(SystemExit) as error:
        sync_subtitle.body(Context(), dir_=["1"], skip_recent_hours=0)

    output = capsys.readouterr().out
    assert error.value.code == 1
    assert "Season 1\n" in output
    assert "Season 10" in output
    assert not subtitle_tools.exists()


def test_skips_recently_modified_subtitles(tmp_path: Path, subtitle_tools: Path) -> None:
    video = tmp_path / "Episode.mkv"
    subtitle = video.with_suffix(".srt")
    video.touch()
    subtitle.write_text("subtitle")

    sync_subtitle.body(Context(), dir_=["."])

    assert not subtitle_tools.exists()

    old = time.time() - 25 * 3600
    os.utime(subtitle, (old, old))
    sync_subtitle.body(Context(), dir_=["."])

    assert subtitle_tools.read_text().splitlines() == [f"pick {subtitle}", f"sync {video} : {subtitle}"]
