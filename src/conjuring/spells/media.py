"""Media files: remove empty dirs, clean up picture dirs, download YouTube videos, transcribe audio."""

from __future__ import annotations

import os
import shutil
import tempfile
import time
from enum import Enum
from pathlib import Path
from shlex import quote

from humanize import naturalsize
from invoke import Context, task
from tqdm import tqdm

from conjuring.constants import (
    DOT_DS_STORE,
    DOT_NOMEDIA,
    DOWNLOADS_DIR,
    ONEDRIVE_PICTURES_DIR,
    STOP_FILE_OR_DIR,
)
from conjuring.grimoire import (
    check_stop_file,
    iter_path_with_progress,
    print_error,
    print_normal,
    print_success,
    print_warning,
    run_command,
    run_lines,
    unique_file_name,
)

# keep-sorted start
AUDIO_EXTENSIONS = {"mp3", "m4a", "wav", "aiff", "flac", "ogg", "wma", "opus"}
IMAGE_EXTENSIONS = {"bmp", "gif", "heic", "jpeg", "jpg", "png", "tiff", "webp"}
MAX_COUNT = 1000
MAX_FILE_SIZE_KB = 512
MAX_SIZE = 1_000_000_000  # 1 GB
SHOULD_PREFIX = True
SUBTITLE_EXTENSIONS = {"ass", "srt", "ssa", "sub", "vtt"}
VIDEO_EXTENSIONS = {"avi", "mp4", "mkv", "mov", "wmv", "flv", "webm", "m4v", "mpg", "mpeg"}
# keep-sorted end


def extensions_with_dot(extensions: set[str]) -> set[str]:
    """Return a copy of an extension set with a leading dot on each entry, for use with Path.suffix."""
    return {f".{ext}" for ext in extensions}


def _copy_preserving_mtime(source_file: Path, dst: Path) -> None:
    """Copy file and restore original mtime.

    Uses shutil.copy instead of copy2: copy2 calls chflags to preserve BSD file flags,
    which raises EINVAL on exFAT/NTFS volumes.
    copy doesn't preserve mtime, so we restore it manually.
    """
    shutil.copy(source_file, dst)
    source_mtime = source_file.stat().st_mtime
    os.utime(dst, (source_mtime, source_mtime))


def _convert_to_jpeg(source_file: Path, dst: Path, resize: bool) -> None:
    """Convert image to JPEG via sips, optionally resizing to max 1280px on longest edge.

    Uses subprocess with a list instead of run_command to bypass the shell entirely —
    filenames with spaces or apostrophes pass through verbatim; shell quoting can't
    escape an apostrophe in a single-quoted string (e.g. "Sarah's").
    """
    import subprocess

    resize_args = ["-Z", "1280"] if resize else []
    subprocess.run(  # noqa: S603
        [
            "/usr/bin/sips",
            "-s",
            "format",
            "jpeg",
            "-s",
            "formatOptions",
            "85",
            *resize_args,
            str(source_file),
            "--out",
            str(dst),
        ],
        check=True,
    )
    source_mtime = source_file.stat().st_mtime
    os.utime(dst, (source_mtime, source_mtime))


def shrink_and_copy(  # noqa: C901
    c: Context, source_file: Path, target_dir: Path, verbose: bool = False, dry: bool = False
) -> Path | None:
    """Copy image to target_dir. Returns target Path if copied, None otherwise.

    Converts HEIC and other non-web-safe formats to JPEG (feh can't open them).
    Resizes to max 1280px if over MAX_FILE_SIZE_KB.
    Appends .jpeg suffix (e.g. foo.heic -> foo.heic.jpeg) to make conversion visible.
    """
    if not source_file.is_file():
        return None

    if source_file.suffix.lower() not in {".jpg", ".jpeg", ".png", ".heic"}:
        if verbose:
            print_warning(f"Not an image: {source_file}", dry=dry)
        return None

    try:
        next(target_dir.glob(source_file.stem + ".*"))
    except StopIteration:
        pass
    else:
        if verbose:
            print_warning(f"Already exists: {source_file.stem}", dry=dry)
        return None

    file_size_kb = source_file.stat().st_size / 1024
    print_normal(f"Processing {source_file} (size: {file_size_kb:.2f} KB)", dry=dry)

    # feh can only open jpg/jpeg/png — HEIC must be converted regardless of size.
    # Size only determines whether to also resize.
    needs_conversion = source_file.suffix.lower() not in {".jpg", ".jpeg", ".png"}
    needs_resize = file_size_kb > MAX_FILE_SIZE_KB

    if not needs_conversion and not needs_resize:
        dst = target_dir / source_file.name
        try:
            if not dry:
                _copy_preserving_mtime(source_file, dst)
        except OSError as err:
            print_error(f"Failed to copy {source_file}: {err}")
            return None
        print_success(f"Copied to {target_dir}", dry=dry)
    else:
        jpeg_suffix = ".jpeg" if source_file.suffix.lower() in {".jpg", ".jpeg"} else f"{source_file.suffix}.jpeg"
        dst = target_dir / f"{source_file.stem}{jpeg_suffix}"
        if not dry:
            _convert_to_jpeg(source_file, dst, resize=needs_resize)
        print_success(f"Converted to JPEG at {dst}", dry=dry)

    return dst


@task(
    help={
        "dir": "Directory to clean up. Default: current dir",
        "fd": "Use https://github.com/sharkdp/fd instead of 'find'",
        "delete": "Delete the actual files (dotfiles are always deleted). Default: False",
        "delete_root": "Delete the supplied directories too when they are empty. Default: False",
    },
    iterable=["dir_"],
)
def empty_dirs(
    c: Context, dir_: list[str | Path], delete: bool = False, fd: bool = True, delete_root: bool = False
) -> None:
    """Remove some hidden files first, then remove empty dirs.

    The ending slash is needed to search OneDrive, now that its behaviour changed in macOS Monterey.
    """
    if not dir_:
        dir_ = [Path.cwd()]

    dirs = list(dict.fromkeys(str(Path(d).expanduser().absolute()) for d in dir_))
    xargs = "xargs -0 -r -n 1 rm -v"
    for hidden_file in [DOT_DS_STORE, DOT_NOMEDIA]:
        if fd:
            c.run(f"fd -uu -0 -tf -i {hidden_file} {'/ '.join(dirs)}/ | {xargs}", hide=True)
        else:
            for one_dir in dirs:
                c.run(f"find {one_dir}/ -type f -iname {hidden_file} -print0 | {xargs}", hide=True)

    delete_flag = "-delete" if delete else ""
    root_flag = "-depth" if delete_root else "-mindepth 1"
    run_command(c, "find", *(f"{directory}/" for directory in dirs), f"{root_flag} -type d -empty -print", delete_flag)
    if not delete:
        print_warning("Run with --delete to actually delete the files", dry=True)


@task
def cleanup(c: Context, browse: bool = False) -> None:
    """Cleanup pictures."""
    c.run(f"fd -H -0 -tf -i {DOT_DS_STORE} | xargs -0 rm -v")
    c.run(f"fd -H -0 -tf -i {DOT_NOMEDIA} | xargs -0 rm -v")
    c.run("find . -mindepth 1 -type d -empty -print -delete")

    # Unhide Picasa originals dir
    for line in c.run("fd -H -t d .picasaoriginals", pty=False).stdout.splitlines():
        original_dir = Path(line)
        c.run(f"mv {original_dir} {original_dir.parent}/Picasa_Originals")

    # Keep the original dir as the main dir and rename parent dir to "_Copy"
    for line in c.run("fd -t d originals", pty=False).stdout.splitlines():
        original_dir = Path(line)
        c.run(f"mv {original_dir} {original_dir.parent}_Temp")
        c.run(f"mv {original_dir.parent} {original_dir.parent}_Copy")
        c.run(f"mv {original_dir.parent}_Temp {original_dir.parent}")

    # Merge the copy dir with the main one
    for line in run_command(c, "fd -a -uu -t d --color never _copy", str(ONEDRIVE_PICTURES_DIR)).stdout.splitlines():
        copy_dir = Path(line)
        original_dir = Path(line.replace("_Copy", ""))
        if original_dir.exists():
            if browse:
                c.run(f"open '{original_dir}'")
            c.run(f"merge-dirs '{original_dir}' '{copy_dir}'")
        else:
            c.run(f"mv '{copy_dir}' '{original_dir}'")

    # List dirs with _Copy files
    copy_dirs = set()
    for line in run_command(
        c,
        "fd -H -t f --color never _copy",
        str(ONEDRIVE_PICTURES_DIR),
        hide=True,
    ).stdout.splitlines():
        copy_dirs.add(Path(line).parent)

    for dir_ in sorted(copy_dirs):
        print(dir_)


@task
def youtube_dl(c: Context, url: str, min_height: int = 360, download_archive_path: str = "") -> None:
    """Download video URLs, try different low-res formats until it finds one."""
    download_archive_path = download_archive_path or os.environ.get("YOUTUBE_DL_DOWNLOAD_ARCHIVE_PATH", "")
    archive_option = f"--download-archive {download_archive_path!r}" if download_archive_path else ""

    all_heights = [h for h in [240, 360, 480, 0] if h >= min_height or h == 0]
    for height in all_heights:
        # https://github.com/ytdl-org/youtube-dl#format-selection-examples
        # Download best format available but no better than the chosen height
        fmt = f"-f 'bestvideo[height<={height}]+bestaudio/best[height<={height}]'" if height else ""

        result = run_command(
            c,
            "yt-dlp --ignore-errors --restrict-filenames",
            # "--get-title --get-id",
            # "--get-thumbnail --get-description --get-duration --get-filename",
            # "--get-format",
            archive_option,
            fmt,
            url,
            warn=True,
        )
        if result.ok or "Unsupported URL:" in result.stdout:
            break


@task
def slideshow(c: Context, start_at: str = "") -> None:
    """Show pictures in the current dir with feh."""
    start_at_option = f"--start-at {start_at}" if start_at else ""
    run_command(c, "feh -r -. -g 1790x1070 -B black --caption-path .", start_at_option)


@task(help={"dir_": "Directory with audios to transcribe"})
def whisper(c: Context, dir_: str | Path) -> None:
    """Transcribe multiple audio file that haven't been transcribed yet, using whisper."""
    dir_ = Path(dir_).expanduser()
    audios: list[Path] = []
    for extension in AUDIO_EXTENSIONS:
        audios.extend(dir_.glob(f"*.{extension}"))
    for file in audios:
        transcript_file = file.with_suffix(".txt")
        if not transcript_file.exists():
            c.run(f"whisper --language pt -f txt '{file}' --output_dir '{file.parent}'")
            continue
        c.run(f"open '{transcript_file}'")


@task(
    help={
        "file": "Video file to transcribe",
        "language": "Spoken language code. Default: detect automatically",
        "model": "Whisper model to use. Default: base",
        "overwrite": "Replace an existing .srt file. Default: False",
    },
)
def video_to_srt(
    c: Context,
    file: str | Path,
    language: str = "",
    model: str = "base",
    overwrite: bool = False,
) -> None:
    """Extract a video's audio to a temporary file and transcribe it to a sibling .srt file."""
    video_file = Path(file).expanduser().absolute()
    subtitle_file = video_file.with_suffix(".srt")
    if not video_file.is_file():
        print_error(f"Video file not found: {video_file}")
        return
    if subtitle_file.exists() and not overwrite:
        print_warning(f"Subtitle already exists: {subtitle_file}. Use --overwrite to replace it")
        return

    language_option = f"--language {quote(language)}" if language else ""
    with tempfile.TemporaryDirectory(prefix="conjuring-whisper-") as tmpdir:
        temp_dir = Path(tmpdir)
        audio_file = temp_dir / "audio.wav"
        temp_subtitle_file = audio_file.with_suffix(".srt")
        c.run(
            f"ffmpeg -nostdin -i {quote(str(video_file))} -vn -ac 1 -ar 16000 -c:a pcm_s16le {quote(str(audio_file))}"
        )
        c.run(
            f"whisper {quote(str(audio_file))} --model {quote(model)} {language_option}"
            f" --output_dir {quote(str(temp_dir))} --output_format srt"
        )
        if c.config.run.dry:
            return
        shutil.move(temp_subtitle_file, subtitle_file)
    print_success(f"Created subtitle: {subtitle_file}")


class CompareDirsAction(Enum):
    """Actions to take when comparing two directories."""

    # keep-sorted start
    DELETE_IDENTICAL = "identical_deleted"
    DIFF_FAILED = "diff_failed"
    DO_NOTHING = None
    MOVE_IDENTICAL = "identical"
    MOVE_NOT_FOUND = "not_found"
    # keep-sorted end


@task(
    help={
        "from_dir": "Source root directory to compare from",
        "to_dir": "Destination root directory to compare to",
        "count": f"Max number of files to compare. Default: {MAX_COUNT}",
        "size": f"Max size of files to compare. Default: {naturalsize(MAX_SIZE)}",
        "delete": "Delete identical files from the source dir",
        "move": "Move identical files from the source dir to the output dir",
        "wildcard_search": "If not found with the exact name,"
        " search the destination dir using the file name with wildcards",
    },
)
def compare_dirs(  # noqa: PLR0913
    c: Context,
    from_dir: str,
    to_dir: str,
    count: int = MAX_COUNT,
    size: int = MAX_SIZE,
    delete: bool = False,
    move: bool = False,
    wildcard_search: bool = False,
) -> None:
    """Compare files in two directories. Stops when it reaches max count or size."""
    if delete and move:
        print_error("Choose either --delete or --move, not both")
        return
    dry = not (delete or move) or c.config.run.dry

    # Use a slug to compare multiple dirs at the same time
    abs_from_dir = Path(from_dir).expanduser().absolute()
    slug = str(abs_from_dir.relative_to(Path.home())).replace(os.sep, "-")
    output_dir = DOWNLOADS_DIR / "compare-dirs-output" / slug

    print_success("Output dir:", str(output_dir), "/ Stop file or dir:", str(STOP_FILE_OR_DIR))

    current_count = 0
    current_size = 0

    max_results = f"--max-results {count}" if count else ""
    lines = run_lines(c, "fd -t f -u", max_results, ".", str(abs_from_dir), "| sort", dry=False)

    with tqdm(lines) as pbar:
        for line in pbar:
            if check_stop_file():
                break

            source_file: Path = Path(line).absolute()
            if source_file.name == DOT_DS_STORE:
                continue

            current_count += 1
            file_size = source_file.stat().st_size
            current_size += file_size

            partial_source_path = source_file.relative_to(abs_from_dir)
            destination_file: Path = to_dir / partial_source_path

            action, file_description = _determine_action(
                c,
                source_file,
                to_dir,
                destination_file,
                delete,
                move,
                wildcard_search,
            )

            pbar.set_postfix(count=current_count, size=naturalsize(file_size), total_size=naturalsize(current_size))

            # Check the file size after running the diff, so remote on-demand files are downloaded locally
            if size and current_size > size:
                print_error(
                    f"Current size ({naturalsize(current_size)})",
                    f"exceeded --size ({naturalsize(size)}), stopping",
                    dry=dry,
                )
                break

            if action == CompareDirsAction.DO_NOTHING:
                print_normal(file_description, dry=dry)
                continue

            _execute(
                action,
                source_file,
                file_description,
                output=output_dir / action.value / partial_source_path,
                dry=dry,
            )


def _determine_action(  # noqa: PLR0913
    c: Context,
    source_file: Path,
    to_dir: str,
    destination_file: Path,
    delete: bool,
    move: bool,
    wildcard_search: bool,
) -> tuple[CompareDirsAction, str]:
    action = CompareDirsAction.DO_NOTHING
    if not destination_file.exists():
        if wildcard_search:
            # Clean common chars to try to find a file that was renamed in a simple way
            clean_stem = source_file.stem
            for char in "_-() ":
                clean_stem = clean_stem.replace(char, "?")
            quoted_regex_name = f'".*{clean_stem}.*{source_file.suffix}"'
            found_lines = run_lines(c, f"fd -t f -u {quoted_regex_name}", str(to_dir), dry=False, hide=False)
            if found_lines:
                if len(found_lines) > 1:
                    return action, f"Found more than one file for {quoted_regex_name}: {found_lines}"

                destination_file = Path(found_lines[0]).absolute()
                return _compare_files(c, source_file, destination_file, delete, move)

        if delete or move:
            action = CompareDirsAction.MOVE_NOT_FOUND
        return action, f"Missing file {destination_file}"

    return _compare_files(c, source_file, destination_file, delete, move)


def _compare_files(
    c: Context,
    source_file: Path,
    destination_file: Path,
    delete: bool,
    move: bool,
) -> tuple[CompareDirsAction, str]:
    action = CompareDirsAction.DO_NOTHING
    result = c.run(f'diff "{source_file}" "{destination_file}"', dry=c.config.run.dry, warn=True)
    if c.config.run.dry:
        file_description = "diff command was not actually executed"
    elif result.ok:
        file_description = "Identical file"
        if delete:
            action = CompareDirsAction.DELETE_IDENTICAL
        elif move:
            action = CompareDirsAction.MOVE_IDENTICAL
    else:
        file_description = "File with failed diff"
        if delete or move:
            action = CompareDirsAction.DIFF_FAILED
    return action, file_description


def _execute(action: CompareDirsAction, source_file: Path, file_description: str, *, output: Path, dry: bool) -> None:
    output.parent.mkdir(parents=True, exist_ok=True)
    if action == CompareDirsAction.DELETE_IDENTICAL:
        if not dry:
            source_file.unlink()
            output.touch()
        print_warning(f"{file_description} deleted from {source_file}", dry=dry)
    elif action in (
        CompareDirsAction.MOVE_IDENTICAL,
        CompareDirsAction.MOVE_NOT_FOUND,
        CompareDirsAction.DIFF_FAILED,
    ):
        if not dry:
            source_file.rename(output)
        print_success(f"{file_description} moved to {output}", dry=dry)
    else:
        msg = f"Unexpected {action}, adjust the code"
        raise RuntimeError(msg)


@task(
    help={
        "dir": "Root directory to zip. Default: current dir",
        "count": "Max number of sub dirs to zip. Default: 1",
        "delete": "Delete the directory after zipping with success. Default: False",
    },
    iterable=["dir_"],
)
def zip_tree(c: Context, dir_: list[str | Path], count: int = 1, depth: int = 5, delete: bool = False) -> None:
    """Zip files in a directory tree, creating a .tar.gz file."""
    if not dir_:
        dir_ = [Path.cwd()]

    for raw_dir in dir_:
        path_dir = Path(raw_dir)
        for path_to_zip in iter_path_with_progress(
            c,
            "-t f --exclude '*.tar.gz' .",
            str(raw_dir),
            "--exec echo {//} | sort --unique --ignore-case",
            max_count=count,
            reverse_depth=depth,
        ):
            if path_to_zip == path_dir:
                continue

            tar_gz_file = unique_file_name(path_to_zip.with_suffix(".tar.gz"))
            with c.cd(path_to_zip.parent):
                run_command(
                    c,
                    "gtar",
                    "--remove-files" if delete else "",
                    "--exclude='*.tar.gz'",
                    f'-czf "{tar_gz_file.name}" -C . "./{path_to_zip.name}"',
                    warn=True,
                )


@task(
    help={
        "dir": "Root directory to unzip. Default: current dir",
        "count": "Max number of files to unzip. Default: 1",
        "delete": "Delete the .tar.gz file after unzipping with success. Default: False",
    },
    iterable=["dir_"],
)
def unzip_tree(c: Context, dir_: list[str | Path], count: int = 1, delete: bool = False) -> None:
    """Unzip .tar.gz files in a directory tree."""
    if not dir_:
        dir_ = [Path.cwd()]

    for one_dir in dir_:
        for tar_gz_path in iter_path_with_progress(
            c,
            "-t f .tar.gz",
            str(one_dir),
            "| sort --ignore-case",
            max_count=count,
        ):
            result = run_command(c, f"gtar -xzf '{tar_gz_path}' -C '{tar_gz_path.parent}'")
            if result.ok and delete:
                run_command(c, f"rm '{tar_gz_path}'")


@task
def invidious(c: Context) -> None:
    """Parse Invidious instances to be used in the Chrome plugin random instance pool.

    "Invidious random instance pool (comma-separated)" text field config
    from [Privacy Redirect](https://chromewebstore.google.com/detail/privacy-redirect/pmcmeagblkinmogikoikkdjiligflglb).
    """
    instances = run_lines(c, "curl -s https://api.invidious.io/instances.json | jq -rs '.[].[][1].uri'")
    filtered = ",".join([i for i in instances if not i.endswith(".onion") and not i.endswith(".i2p")])
    run_command(c, f"echo {filtered} | pbcopy")


@task(
    help={"file": "Video file stem(s) to fix (without extension), supports wildcards"},
    iterable=["file"],
)
def fix_video(c: Context, file: list[str]) -> None:
    """Fix video files by re-encoding audio to MP3 192k while copying the video stream."""
    if not file:
        print_error("Provide at least one --file argument")
        return

    matched: list[Path] = []
    for raw_pattern in file:
        clean = raw_pattern.replace("\\ ", " ").replace("\\", "")
        for ext in VIDEO_EXTENSIONS:
            matched.extend(
                p for p in sorted(Path.cwd().glob(f"{clean}.{ext}")) if p.is_file() and "-FIXED" not in p.stem
            )

    if not matched:
        print_error("No matching files found")
        return

    for old_file in matched:
        extension = old_file.suffix.lstrip(".")
        new_file = old_file.with_name(f"{old_file.stem}-FIXED.{extension}")
        run_command(
            c,
            f'ffmpeg -i "{old_file}" -c:v copy -c:a mp3 -b:a 192k',
            f'-fflags +genpts -avoid_negative_ts make_zero "{new_file}"',
        )
        run_command(c, f'touch -r "{old_file}" "{new_file}"')


def _find_media_files(
    c: Context, pattern: str, dirs: list[Path], extensions: set[str], *, batch: bool = False
) -> list[Path]:
    extension_flags = [f"--extension {ext}" for ext in sorted(extensions)]
    result = run_command(
        c,
        "fd --type file --absolute-path",
        "--fixed-strings --hidden --no-ignore" if batch else "",
        "--exclude '._*'",  # macOS metadata files can have video or subtitle extensions.
        *extension_flags,
        "--",
        quote(pattern),
        *(quote(str(directory)) for directory in dirs),
        hide="stdout",
        echo=False,
        in_stream=False,
    )
    return sorted({Path(line) for line in result.stdout.splitlines()})


def _pick_media_file(c: Context, paths: list[Path], header: str, *, preview: str = "") -> str:
    if not paths:
        return ""
    # Show only the file name, but keep the full path for the preview and sync.
    preview_options = "--delimiter=/ --with-nth=-1 --keep-right --height=100% --preview-window=right:30%"
    result = run_command(
        c,
        "printf '%s\\n'",
        *(quote(str(path)) for path in paths),
        "| fzf --reverse --info=inline --no-multi --select-1",
        f"--header={quote(header)}",
        preview_options if preview else "--height=40%",
        f"--preview={quote(preview)}" if preview else "",
        hide="stdout",
        echo=False,
        pty=False,
        in_stream=False,
        warn=True,
    )
    if result.exited in (1, 130):
        return ""
    if result.failed:
        print_error(f"fzf failed (exit {result.exited})")
        raise SystemExit(1)
    return result.stdout.strip()


def _pick_subtitle(c: Context, video: Path, subtitles: list[Path]) -> str:
    return _pick_media_file(c, subtitles, f"Choose a subtitle for {video.name}", preview="head -n 100 {}")


def _is_recently_modified(path: Path, skip_recent_hours: float) -> bool:
    """Tell if the file changed within the last hours (ffsubsync overwrites the file, so this marks synced ones)."""
    return skip_recent_hours > 0 and time.time() - path.stat().st_mtime < skip_recent_hours * 3600


def _collect_subtitle_pairs(c: Context, videos: list[Path], skip_recent_hours: float = 0) -> list[tuple[Path, str]]:
    pairs: list[tuple[Path, str]] = []
    selected_paths: set[Path] = set()
    with tqdm(videos, desc="Selecting subtitles", unit="video") as progress:
        for video in progress:
            subtitles = sorted(
                path
                for path in video.parent.iterdir()
                if path.name.startswith(video.stem) and path.suffix[1:] in SUBTITLE_EXTENSIONS and path.is_file()
            )
            subtitles = [path for path in subtitles if not _is_recently_modified(path, skip_recent_hours)]
            if not subtitles:
                tqdm.write(f"No matching or old enough subtitles for {video}")
                continue
            subtitle = _pick_subtitle(c, video, subtitles)
            if not subtitle:
                tqdm.write("Selection cancelled. No subtitles were synced.")
                return []
            path = Path(subtitle).resolve()
            if path in selected_paths:
                tqdm.write(f"Selected {subtitle} for more than one video. No subtitles were synced.")
                raise SystemExit(1)
            selected_paths.add(path)
            pairs.append((video, subtitle))
    return pairs


def _sync_subtitle_pairs(c: Context, pairs: list[tuple[Path, str]]) -> None:
    if not pairs:
        return
    failed = []
    # No outer progress bar: ffsubsync draws its own bar on stderr, and two bars garble each other.
    # A pty makes ffsubsync show that bar live, and invoke still captures the output.
    for index, (video, subtitle) in enumerate(pairs, start=1):
        print_success(f"Syncing subtitle {index}/{len(pairs)}: {Path(subtitle).name}")
        result = run_command(
            c,
            "ffsubsync --max-offset-seconds 600 --overwrite-input",
            quote(str(video)),
            "-i",
            quote(subtitle),
            hide=False,
            pty=True,
            in_stream=False,
            warn=True,
        )
        if result.failed:
            failed.append(subtitle)
            print_error(f"Could not sync {subtitle}")
    if failed:
        print_error(f"Failed to sync {len(failed)} of {len(pairs)} subtitles")
        raise SystemExit(1)


def _resolve_subtitle_dir(name: str) -> Path:
    directory = Path(name).expanduser()
    if directory.is_dir():
        return directory.resolve()

    parent = directory.parent
    partial_name = directory.name.casefold()
    if parent.is_dir():
        matches = sorted(path for path in parent.iterdir() if partial_name in path.name.casefold() and path.is_dir())
        if len(matches) == 1:
            return matches[0].resolve()
        if matches:
            print_error(f"More than one match for {name!r}. Use an exact path:", *map(str, matches), join_nl=True)
            raise SystemExit(1)

    print_error(f"No directory matches {name!r}")
    raise SystemExit(1)


@task(
    help={
        "dir": "Directory path or unique partial name to scan recursively. Repeat for more directories",
        "partial_file_name": "Limit the search by file name",
        "skip_recent_hours": "Skip subtitles modified in the last N hours (default: 24). Use 0 to sync them all",
    },
    iterable=["dir_"],
)
def sync_subtitle(
    c: Context, partial_file_name: str = "", dir_: list[str] | None = None, skip_recent_hours: float = 24
) -> None:
    """Choose subtitles, then sync the selected files in place."""
    if not (dir_ or partial_file_name):
        print_error("Provide --dir or --partial-file-name")
        raise SystemExit(1)

    dirs = [_resolve_subtitle_dir(directory) for directory in dir_] if dir_ else [Path.cwd()]

    videos = _find_media_files(c, partial_file_name, dirs, VIDEO_EXTENSIONS, batch=bool(dir_))
    if not videos:
        print_warning("No matching videos found")
        return
    if dir_:
        _sync_subtitle_pairs(c, _collect_subtitle_pairs(c, videos, skip_recent_hours))
        return

    chosen_video = _pick_media_file(c, videos, "Choose a video file")
    if not chosen_video:
        return
    video = Path(chosen_video)
    subtitles = [
        path
        for path in _find_media_files(c, partial_file_name, dirs, SUBTITLE_EXTENSIONS)
        if path.suffix[1:] in SUBTITLE_EXTENSIONS and not _is_recently_modified(path, skip_recent_hours)
    ]
    if not subtitles:
        print_warning("No matching subtitles found (or all were modified recently)")
        return
    subtitle = _pick_subtitle(c, video, subtitles)
    if subtitle:
        _sync_subtitle_pairs(c, [(video, subtitle)])
