import re

from screenshot import build_output_path, capture_page, capture_screen


class FakePage:
    def __init__(self, fail=False, write=True):
        self.fail, self.write, self.calls = fail, write, []

    def screenshot(self, path, full_page):
        self.calls.append((path, full_page))
        if self.fail:
            raise RuntimeError("boom")
        if self.write:
            with open(path, "wb") as fh:
                fh.write(b"png")


def fake_grabber(path):
    with open(path, "wb") as fh:
        fh.write(b"png")


def test_build_output_path_creates_folder_and_adds_extension(tmp_path):
    target = tmp_path / "a" / "b"
    path = build_output_path(target, "proof")
    assert target.is_dir() and path.name == "proof.png"
    assert build_output_path(target, "x.PNG").name == "x.PNG"


def test_build_output_path_timestamped_default(tmp_path):
    path = build_output_path(tmp_path, None, prefix="page")
    assert re.fullmatch(r"page_\d{8}_\d{6}\.png", path.name)


def test_capture_screen_with_stub_backend(tmp_path):
    ok, path = capture_screen(tmp_path, "desk", grabber=fake_grabber)
    assert ok and path.endswith("desk.png")


def test_capture_screen_failure_returns_false(tmp_path):
    def bad(path):
        raise OSError("no display")

    assert capture_screen(tmp_path, grabber=bad) == (False, None)


def test_capture_screen_backend_writes_nothing(tmp_path):
    assert capture_screen(tmp_path, grabber=lambda p: None) == (False, None)


def test_capture_page_success_and_full_page_flag(tmp_path):
    page = FakePage()
    ok, path = capture_page(page, tmp_path, "evidence", full_page=False)
    assert ok and path.endswith("evidence.png")
    assert page.calls[0][1] is False


def test_capture_page_failure_and_none(tmp_path):
    assert capture_page(FakePage(fail=True), tmp_path) == (False, None)
    assert capture_page(None, tmp_path) == (False, None)
    assert capture_page(FakePage(write=False), tmp_path) == (False, None)
