"""
Guard tests for the hosts Aletheia names (Issue #959).

`aletheia.study` lapsed on 2026-11-13 and every installed extension stopped
reaching the API, because the host was written out on 14 separate lines. These
tests keep the next host change to the definitions alone:

- No file under extensions/, src/, static/ or provision.sh names the lapsed
  domain, except the Firefox gecko ID, which is an identifier and never
  resolved (changing it would orphan the AMO listing).
- Each extension defines its API base URL once per execution context: auth.js
  for the popup (popup.html loads it before popup.js) and service-worker.js for
  the background, which cannot load auth.js. The copies agree, no other line in
  the extension writes the host out, and the manifest's host permission is
  exactly that base URL.
- The backend and admin dashboard name the same API host as the extensions,
  and the backend's site links all name one site host.
"""

import json
import os
import re
from pathlib import Path
from urllib.parse import urlparse

import pytest

REPO_ROOT = Path(__file__).resolve().parents[2]
EXTENSIONS = ("chrome", "firefox")

LAPSED_DOMAIN = re.compile(r"aletheia\.study", re.IGNORECASE)
GECKO_ID = "extension@aletheia.study"
GECKO_MANIFEST = "extensions/firefox/manifest.json"

# Everything that ships: build_release.py zips each extensions/<browser>/ tree
# whole, and provision.sh zips src/ and static/ whole into the Lambdas.
SCANNED_DIRS = ("extensions", "src", "static")
SCANNED_FILES = ("provision.sh",)
SKIPPED_DIRS = {"__pycache__", "node_modules"}

API_BASE_DEFINITION = re.compile(r"^\s*const\s+ALETHEIA_API_BASE\s*=\s*'([^']*)'\s*;", re.MULTILINE)

# One definition per execution context, and only these.
DEFINITION_FILES = {"auth.js", "service-worker.js"}


def _scanned_paths() -> list[Path]:
    paths = [REPO_ROOT / name for name in SCANNED_FILES]
    for top in SCANNED_DIRS:
        for dirpath, dirnames, filenames in os.walk(REPO_ROOT / top):
            dirnames[:] = [d for d in dirnames if d not in SKIPPED_DIRS]
            paths.extend(Path(dirpath) / name for name in filenames)
    return sorted(paths)


def _rel(path: Path) -> str:
    return path.relative_to(REPO_ROOT).as_posix()


def _read(path: Path) -> str:
    return path.read_bytes().decode("utf-8", errors="replace")


def _extension_dir(browser: str) -> Path:
    return REPO_ROOT / "extensions" / browser


def _extension_text_files(browser: str) -> list[Path]:
    root = _extension_dir(browser)
    return sorted(p for p in root.rglob("*") if p.is_file() and p.suffix in {".js", ".html", ".css", ".json"})


def _api_base_definitions(browser: str) -> dict[str, list[str]]:
    """Map each extension JS file that defines ALETHEIA_API_BASE to its values."""
    found = {}
    for path in sorted(_extension_dir(browser).glob("*.js")):
        values = API_BASE_DEFINITION.findall(_read(path))
        if values:
            found[path.name] = values
    return found


def _api_base(browser: str) -> str:
    definitions = _api_base_definitions(browser)
    values = {value for vals in definitions.values() for value in vals}
    assert len(values) == 1, f"{browser}: ALETHEIA_API_BASE copies disagree: {definitions}"
    return values.pop()


def _origin(url: str) -> str:
    parts = urlparse(url)
    return f"{parts.scheme}://{parts.netloc}"


# --------------------------------------------------------------------------- #
# R5: no file names the lapsed domain
# --------------------------------------------------------------------------- #


def test_scan_covers_the_shipped_trees():
    """The scan must actually see the files it guards, or it proves nothing."""
    scanned = {_rel(p) for p in _scanned_paths()}
    for expected in (
        "provision.sh",
        "extensions/chrome/popup.js",
        "extensions/firefox/manifest.json",
        "src/auth/github_oauth.py",
        "static/admin/metrics.js",
    ):
        assert expected in scanned


def test_no_file_names_the_lapsed_domain_except_the_gecko_id():
    offenders = []
    for path in _scanned_paths():
        rel = _rel(path)
        for number, line in enumerate(_read(path).splitlines(), start=1):
            checked = line.replace(GECKO_ID, "") if rel == GECKO_MANIFEST else line
            if LAPSED_DOMAIN.search(checked):
                offenders.append(f"{rel}:{number}: {line.strip()}")
    assert not offenders, "aletheia.study is gone; name the host through its definition:\n" + "\n".join(offenders)


def test_firefox_gecko_id_is_unchanged():
    """R3: the gecko ID is an identifier; changing it creates a new add-on."""
    manifest = json.loads(_read(REPO_ROOT / GECKO_MANIFEST))
    assert manifest["browser_specific_settings"]["gecko"]["id"] == GECKO_ID


# --------------------------------------------------------------------------- #
# R1, R2, R5: one API base URL per extension, and the manifest matches it
# --------------------------------------------------------------------------- #


@pytest.mark.parametrize("browser", EXTENSIONS)
def test_api_base_is_defined_once_per_execution_context(browser):
    definitions = _api_base_definitions(browser)
    assert set(definitions) == DEFINITION_FILES, (
        f"{browser}: ALETHEIA_API_BASE must be defined in exactly {sorted(DEFINITION_FILES)}, found {sorted(definitions)}"
    )
    for name, values in definitions.items():
        assert len(values) == 1, f"{browser}/{name} defines ALETHEIA_API_BASE {len(values)} times"


@pytest.mark.parametrize("browser", EXTENSIONS)
def test_api_base_copies_agree_and_are_a_bare_https_origin(browser):
    base = _api_base(browser)
    parts = urlparse(base)
    assert parts.scheme == "https"
    assert parts.netloc
    assert base == f"https://{parts.netloc}", f"{browser}: ALETHEIA_API_BASE must have no path or trailing slash: {base}"


@pytest.mark.parametrize("browser", EXTENSIONS)
def test_manifest_host_permission_is_the_api_base(browser):
    manifest = json.loads(_read(_extension_dir(browser) / "manifest.json"))
    assert manifest["host_permissions"] == [f"{_api_base(browser)}/*"]


@pytest.mark.parametrize("browser", EXTENSIONS)
def test_api_host_is_written_only_in_its_definitions(browser):
    """Every call site derives from ALETHEIA_API_BASE; none spells the host itself."""
    host = urlparse(_api_base(browser)).netloc
    allowed = len(DEFINITION_FILES)  # one definition line per context
    allowed += 1  # manifest.json host_permissions
    occurrences = []
    for path in _extension_text_files(browser):
        for number, line in enumerate(_read(path).splitlines(), start=1):
            if host in line:
                occurrences.append(f"{_rel(path)}:{number}: {line.strip()}")
    assert len(occurrences) == allowed, f"{browser}: {host} written outside its definitions:\n" + "\n".join(occurrences)


def test_both_extensions_call_the_same_api():
    assert _api_base("chrome") == _api_base("firefox")


@pytest.mark.parametrize("browser", EXTENSIONS)
def test_popup_loads_auth_before_popup(browser):
    """popup.js reads ALETHEIA_API_BASE from auth.js, so auth.js must load first."""
    html = _read(_extension_dir(browser) / "popup.html")
    scripts = re.findall(r'<script[^>]*\ssrc="([^"]+)"', html)
    assert "auth.js" in scripts and "popup.js" in scripts
    assert scripts.index("auth.js") < scripts.index("popup.js")


@pytest.mark.parametrize("browser", EXTENSIONS)
def test_background_context_is_the_service_worker_alone(browser):
    """The background copy of the definition lives in service-worker.js."""
    background = json.loads(_read(_extension_dir(browser) / "manifest.json"))["background"]
    if browser == "chrome":
        assert background == {"service_worker": "service-worker.js"}
    else:
        assert background == {"scripts": ["service-worker.js"]}


# --------------------------------------------------------------------------- #
# R4: the backend names the same hosts
# --------------------------------------------------------------------------- #


def _single_match(path: str, pattern: str) -> str:
    matches = re.findall(pattern, _read(REPO_ROOT / path), re.MULTILINE)
    assert len(matches) == 1, f"{path}: expected one match for {pattern!r}, found {matches}"
    return matches[0]


def test_backend_and_admin_name_the_extensions_api_host():
    from src.auth.github_oauth import _API_BASE, CALLBACK_URL, DASHBOARD_URL

    api_base = _api_base("chrome")
    assert _API_BASE == api_base
    assert _origin(CALLBACK_URL) == api_base
    assert _origin(DASHBOARD_URL) == api_base
    assert _single_match("static/admin/metrics.js", r"^const API_BASE = '([^']+)';") == api_base
    assert _single_match("provision.sh", r'^API_ORIGIN="([^"]+)"') == api_base
    assert _read(REPO_ROOT / "provision.sh").count("AllowOrigins=['${API_ORIGIN}']") == 4


def test_backend_site_links_name_one_site_host():
    from auth.auth_middleware import _UPGRADE_URL
    from src.auth.metrics_handler import _build_response
    from src.auth.stripe_handler import _SITE_BASE

    cors_origin = _build_response(200, {})["headers"]["Access-Control-Allow-Origin"]
    origins = {_origin(_UPGRADE_URL), _SITE_BASE, cors_origin}
    assert len(origins) == 1, f"site links disagree: {origins}"
    site = origins.pop()
    assert site.startswith("https://")
    assert site != _api_base("chrome"), "site links must point at the site host, not the API host"
