import pytest

from microsoft365_core import DriveOperations
from onedrive import OneDrive
from sharepoint import SharePointSite


class Lib:
    def __init__(self, name):
        self.name = name


class FakeSite:
    def __init__(self):
        self.libs = [Lib("Documents"), Lib("Reports")]

    def list_document_libraries(self):
        return self.libs

    def get_default_document_library(self, request_drive=False):
        return self.libs[0]


class FakeAccount:
    def __init__(self):
        self.calls = []

    def sharepoint(self):
        account = self

        class _SP:
            def get_site(self, host, path):
                account.calls.append((host, path))
                return FakeSite()
        return _SP()

    def storage(self, resource=None):
        account = self

        class _Storage:
            def get_default_drive(self, request_drive=False):
                account.calls.append(("drive", resource))
                return "user-drive"
        return _Storage()


def test_sharepoint_library_lookup_is_case_insensitive():
    account = FakeAccount()
    site = SharePointSite(account, "/sites/Finance", host="tenant.sharepoint.com")
    assert account.calls == [("tenant.sharepoint.com", "/sites/Finance")]
    lib = site.library("reports")
    assert isinstance(lib, DriveOperations) and lib.drive.name == "Reports"
    assert site.library().drive.name == "Documents"
    with pytest.raises(LookupError):
        site.library("Missing")


def test_sharepoint_requires_host(monkeypatch):
    monkeypatch.delenv("M365_SHAREPOINT_HOST", raising=False)
    with pytest.raises(ValueError):
        SharePointSite(FakeAccount(), "/sites/x")


def test_onedrive_uses_user_drive(monkeypatch):
    monkeypatch.setenv("M365_ONEDRIVE_USER", "ana@example.com")
    account = FakeAccount()
    drive = OneDrive(account)
    assert drive.drive == "user-drive" and account.calls == [("drive", "ana@example.com")]
