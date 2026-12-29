"""Maintainer-only POSIX admission of explicitly selected, pinned snapshots.

No directory enumeration or path discovery. The ordinary native app receives
only its own fixed data paths and the caller-approved exact manifest digest.
The Python wrapper is not a required Wang GUI or ordinary app dependency.
"""
import hashlib
import os
from pathlib import Path, PurePosixPath
import re
import stat

SHA = re.compile(r"[0-9a-f]{64}\Z")
GUID = re.compile(r"[0-9a-f]{32}\Z")

def _sha(data):
    return hashlib.sha256(data).hexdigest()

def _root(path):
    path = Path(path)
    if os.name != "posix" or not path.is_absolute() or ".." in path.parts:
        raise ValueError("Explicit canonical POSIX snapshot root required")
    fd = os.open("/", os.O_RDONLY | os.O_DIRECTORY | os.O_CLOEXEC)
    try:
        for part in path.parts[1:]:
            other = os.open(part, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW | os.O_CLOEXEC, dir_fd=fd)
            os.close(fd)
            fd = other
        return fd
    except BaseException:
        os.close(fd)
        raise

def _read(rootfd, path, limit):
    # Never open an unselected path component as a symlink or special file.
    fd = os.dup(rootfd)
    try:
        parts = PurePosixPath(path).parts
        for part in parts[:-1]:
            other = os.open(part, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW | os.O_CLOEXEC, dir_fd=fd)
            os.close(fd)
            fd = other
        child = os.open(parts[-1], os.O_RDONLY | os.O_NOFOLLOW | os.O_CLOEXEC | os.O_NONBLOCK, dir_fd=fd)
        try:
            before = os.fstat(child)
            if not stat.S_ISREG(before.st_mode) or before.st_nlink != 1 or not 0 <= before.st_size <= limit:
                raise ValueError("Expected a bounded singly-linked regular file")
            data = bytearray()
            while len(data) <= limit:
                chunk = os.read(child, min(65536, limit + 1 - len(data)))
                if not chunk:
                    break
                data.extend(chunk)
            after = os.fstat(child)
            if (len(data) > limit or len(data) != before.st_size or
                (before.st_dev, before.st_ino, before.st_size, before.st_mtime_ns, before.st_ctime_ns, before.st_nlink) !=
                (after.st_dev, after.st_ino, after.st_size, after.st_mtime_ns, after.st_ctime_ns, after.st_nlink)):
                raise ValueError("Resource changed during the held read")
            return bytes(data)
        finally:
            os.close(child)
    finally:
        os.close(fd)

def _safe_asset(path):
    if len(path.encode("utf-8")) > 256 or not path.endswith(".png") or any(
        ord(c) < 32 or ord(c) == 127 or c in '\\"*:<>?|' for c in path):
        return False
    parts = path.split("/")
    return all(part not in ("", ".", "..") and not part.endswith((" ", ".")) for part in parts)

def _manifest(data):
    lines = data.decode("utf-8", "strict").split("\n")
    if not 3 <= len(lines) <= 7 or lines[0] != "OPENSPINE-TYPED-PROJECT/1" or lines[-1]:
        raise ValueError("Invalid canonical project manifest")
    source = lines[1].split("\t")
    if len(source) != 2 or source[0] != "source" or not SHA.fullmatch(source[1]):
        raise ValueError("Invalid project source pin")
    pins = []
    guids = set()
    paths = set()
    for line in lines[2:-1]:
        row = line.split("\t")
        if (len(row) != 4 or row[0] != "asset" or not GUID.fullmatch(row[1]) or row[1] == "0"*32 or
            not _safe_asset(row[2]) or not SHA.fullmatch(row[3]) or row[1] in guids or row[2] in paths):
            raise ValueError("Invalid asset identity")
        guids.add(row[1]); paths.add(row[2]); pins.append((row[2], row[3]))
    return source[1], pins

def materialize(source_root, manifest_sha, private_session):
    """Read explicitly named data, validate all exact digests, then copy new-only.

    source_root contains fixed Document.spx, ProjectManifest.tsv and Assets/.
    private_session/data is an already-created, owned private directory.
    Never copy the source before all named files' pins have been verified.
    """
    if not SHA.fullmatch(manifest_sha):
        raise ValueError("Exact manifest SHA-256 required")
    fd = _root(source_root)
    try:
        manifest = _read(fd, "ProjectManifest.tsv", 4096)
        if _sha(manifest) != manifest_sha:
            raise ValueError("Manifest SHA-256 mismatch")
        source_sha, pins = _manifest(manifest)
        document = _read(fd, "Document.spx", 1048576)
        if _sha(document) != source_sha:
            raise ValueError("Project SHA-256 mismatch")
        payloads = [("Document.spx", document), ("ProjectManifest.tsv", manifest)]
        for path, sha in pins:
            relative = "Assets/" + path
            content = _read(fd, relative, 1048576)
            if _sha(content) != sha:
                raise ValueError("Asset SHA-256 mismatch")
            payloads.append((relative, content))
    finally:
        os.close(fd)
    destination = Path(private_session) / "data"
    info = destination.lstat()
    if not stat.S_ISDIR(info.st_mode) or info.st_uid != os.getuid() or stat.S_IMODE(info.st_mode) & 0o077:
        raise ValueError("Private destination data directory required")
    # Must be new. Only exact caller-selected input files are staged, after
    # all source validation; no replace or deletion outside private scratch.
    for name, content in payloads:
        target = destination / name
        if target.exists() or target.is_symlink():
            raise FileExistsError("Snapshot destination must be new")
    assets = destination / "Assets"
    if assets.exists() or assets.is_symlink():
        raise FileExistsError("Snapshot asset root must be new")
    for name, content in payloads:
        target = destination / name
        target.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
        fd = os.open(target, os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW | os.O_CLOEXEC, 0o600)
        with os.fdopen(fd, "wb") as stream:
            stream.write(content)
    return manifest_sha
