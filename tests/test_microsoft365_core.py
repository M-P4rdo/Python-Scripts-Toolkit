import datetime as dt

import pytest

from microsoft365_core import DriveOperations, parse_bytes, token_needs_refresh
from microsoft365_core import drive as drive_module


class FakeBackend:
    def __init__(self, expiration):
        self._expiration = expiration

    def token_expiration_datetime(self):
        return self._expiration


@pytest.mark.parametrize(
    "expiration, expected",
    [
        (None, True),
        (dt.datetime.now() - dt.timedelta(minutes=5), True),
        (dt.datetime.now() + dt.timedelta(seconds=30), True),
        (dt.datetime.now() + dt.timedelta(minutes=30), False),
    ],
)
def test_token_needs_refresh(expiration, expected):
    assert token_needs_refresh(FakeBackend(expiration)) is expected


def test_parse_txt_skips_blank_and_null_chars():
    assert parse_bytes("notes.txt", b"one\n\n\x00two \n") == ["one", "two"]


def test_parse_csv_returns_dataframe():
    df = parse_bytes("data.csv", b"sku,qty\nA1,3\nB2,5\n")
    assert list(df.columns) == ["sku", "qty"] and df["qty"].sum() == 8


def test_parse_unsupported_extension():
    with pytest.raises(ValueError):
        parse_bytes("image.png", b"")


# ---- DriveOperations with an in-memory fake drive -------------------------
class FakeFolder:
    def __init__(self, drive, path):
        self.drive, self.path, self.name = drive, path, path.rsplit("/", 1)[-1]
        self.uploads = []

    def create_child_folder(self, name):
        child = FakeFolder(self.drive, f"{self.path}/{name}".strip("/"))
        self.drive.items[child.path] = child
        return child

    def upload_file(self, item, item_name, upload_in_chunks, conflict_handling):
        self.uploads.append((item_name, upload_in_chunks, conflict_handling))
        return True


class FakeDrive:
    def __init__(self):
        self.root = FakeFolder(self, "")
        self.items = {}

    def get_root_folder(self):
        return self.root

    def get_item_by_path(self, path):
        if path not in self.items:
            raise LookupError(path)
        return self.items[path]


def test_ensure_folder_creates_missing_levels():
    fake = FakeDrive()
    folder = DriveOperations(fake).ensure_folder("Reports/2026/Q1")
    assert folder.path == "Reports/2026/Q1"
    assert {"Reports", "Reports/2026", "Reports/2026/Q1"} <= set(fake.items)


def test_upload_keeps_local_name_and_uses_chunks_for_big_files(tmp_path, monkeypatch):
    monkeypatch.setattr(drive_module, "CHUNKED_UPLOAD_THRESHOLD", 10)
    local = tmp_path / "big.csv"
    local.write_bytes(b"x" * 50)
    fake = FakeDrive()
    DriveOperations(fake).upload(local, "Inbox/", overwrite=False)
    assert fake.items["Inbox"].uploads == [("big.csv", True, "fail")]


def test_missing_item_raises():
    with pytest.raises(FileNotFoundError):
        DriveOperations(FakeDrive()).delete("nope.txt")
