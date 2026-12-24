import threading
import time

from download_waiter import DownloadResult, wait_for_download


def _later(delay, fn):
    t = threading.Timer(delay, fn)
    t.start()
    return t


def test_missing_directory(tmp_path):
    r = wait_for_download(tmp_path / "nope", timeout=1)
    assert not r.success and r.path is None and r.reason == "directory_not_found"


def test_timeout_when_nothing_arrives(tmp_path):
    r = wait_for_download(tmp_path, timeout=0.5, poll_interval=0.05)
    assert not r.success and r.reason == "timeout"


def test_detects_new_file(tmp_path):
    (tmp_path / "old.csv").write_text("old")
    t = _later(0.2, lambda: (tmp_path / "new.csv").write_text("data"))
    r = wait_for_download(tmp_path, timeout=20, poll_interval=0.05, stable_for=0.3)
    t.join()
    assert isinstance(r, DownloadResult) and r.success
    assert r.path.endswith("new.csv") and r.reason == "ok"


def test_ignores_partial_files_until_renamed(tmp_path):
    part = tmp_path / "report.xlsx.crdownload"
    part.write_text("half")

    def finish():
        part.rename(tmp_path / "report.xlsx")

    t = _later(0.4, finish)
    r = wait_for_download(tmp_path, timeout=20, poll_interval=0.05, stable_for=0.3)
    t.join()
    assert r.success and r.path.endswith("report.xlsx")


def test_only_partial_file_times_out(tmp_path):
    t = _later(0.1, lambda: (tmp_path / "a.part").write_text("x"))
    r = wait_for_download(tmp_path, timeout=1.5, poll_interval=0.05, stable_for=0.1)
    t.join()
    assert not r.success and r.path is None


def test_waits_for_stable_size(tmp_path):
    target = tmp_path / "big.bin"

    def grow():
        with open(target, "wb") as fh:
            for _ in range(5):
                fh.write(b"x" * 10)
                fh.flush()
                time.sleep(0.1)

    t = _later(0.05, grow)
    r = wait_for_download(tmp_path, timeout=20, poll_interval=0.05, stable_for=0.5)
    t.join()
    assert r.success and target.stat().st_size == 50


def test_custom_ignore_extensions_and_elapsed(tmp_path):
    t = _later(0.1, lambda: (tmp_path / "x.tmpdl").write_text("x"))
    r = wait_for_download(tmp_path, timeout=1.0, poll_interval=0.05, stable_for=0.1,
                          ignore_extensions=(".tmpdl",))
    t.join()
    assert not r.success and r.elapsed >= 0.9
