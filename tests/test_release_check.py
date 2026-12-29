"""Tests for scripts/release_check.py. Plain asserts, standard library only.

Strings that look like private data (emails, home paths, network addresses) are built from parts at runtime so this
file itself stays clean for the repo's own lint and secret scan.
"""
import importlib.util
import json
import pathlib
import subprocess
import sys
import tempfile

ROOT = pathlib.Path(__file__).resolve().parent.parent
SCRIPT = ROOT / "skills" / "open-source-program-manager-agent" / "scripts" / "release_check.py"
_spec = importlib.util.spec_from_file_location("release_check", SCRIPT)
rc = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(rc)

APACHE = "                                 Apache License\n                           Version 2.0, January 2004\n"
AT = "@"


def make_repo(d: pathlib.Path, extra: dict | None = None) -> pathlib.Path:
    files = {
        "LICENSE": APACHE,
        "NOTICE": "Sample tool. Copyright 2026 Sample Maker.\n",
        "README.md": "# Sample tool\n\nA generic helper.\n",
        "CHANGELOG.md": "# Changelog\n\n## 0.1.0\n- First release.\n",
        "CITATION.cff": "cff-version: 1.2.0\ntitle: Sample tool\n",
        "llms.txt": "# Sample tool\n> A generic helper.\n",
        "src/tool.py": "print('hello')\n",
    }
    files.update(extra or {})
    for rel, text in files.items():
        p = d / rel
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(text, encoding="utf-8")
    return d


def checks(findings):
    return [f["check"] for f in findings]


def test_clean_repo_has_no_findings():
    with tempfile.TemporaryDirectory() as t:
        repo = make_repo(pathlib.Path(t))
        assert rc.check_repo(repo, [], set()) == []


def test_missing_release_files_and_unknown_licence():
    with tempfile.TemporaryDirectory() as t:
        repo = make_repo(pathlib.Path(t), {"LICENSE": "Use it however.\n"})
        (repo / "llms.txt").unlink()
        c = checks(rc.check_repo(repo, [], set()))
        assert "files" in c and "licence" in c


def test_restricted_text_and_nested_licence():
    with tempfile.TemporaryDirectory() as t:
        repo = make_repo(pathlib.Path(t), {
            "vendor/lib/LICENSE": "Some upstream licence\n",
            "docs/notes.md": "This guide is licensed for non-commercial use.\nInternal use only.\n",
        })
        c = checks(rc.check_repo(repo, [], set()))
        assert "nested" in c
        assert c.count("restricted") == 2


def test_leaks_terms_email_home_path_and_ip():
    with tempfile.TemporaryDirectory() as t:
        email = "jane.doe" + AT + "acme-widgets.test"
        ok_email = "12345+maker" + AT + "users.noreply.github.com"
        home = "/" + "Users" + "/jdoe/projects/x"
        ip = "192." + "168.4.20"
        repo = make_repo(pathlib.Path(t), {
            "src/config.md": f"Owner: Acme Widgets\nContact {email}\nBot {ok_email}\nPath {home}\nHost {ip}\n",
            "src/placeholder.md": "Use /" + "Users/<name>/ as the example path.\n",
        })
        f = rc.check_repo(repo, ["Acme Widgets"], set())
        msgs = [x["message"] for x in f if x["check"] == "leak"]
        assert "private term #1 found" in msgs
        assert msgs.count("email address") == 1
        assert "personal home path" in msgs
        assert "private network address" in msgs
        assert all("placeholder" not in x["where"] for x in f)
        assert all("Acme" not in x["message"] for x in f)  # terms are never printed


def test_provenance_rules():
    rows = [
        {"path": "a", "origin": "ours", "licence": "", "decision": "rewrite", "notice": ""},
        {"path": "b", "origin": "unknown", "licence": "", "decision": "ship", "notice": ""},
        {"path": "c", "origin": "third-party", "licence": "cc-by-nc-4.0", "decision": "ship", "notice": "yes"},
        {"path": "d", "origin": "third-party", "licence": "mit", "decision": "ship", "notice": "no"},
        {"path": "e", "origin": "third-party", "licence": "mit", "decision": "ship", "notice": "yes"},
        {"path": "f", "origin": "third-party", "licence": "", "decision": "drop", "notice": ""},
        {"path": "g", "origin": "mine", "licence": "", "decision": "ship", "notice": ""},
        {"path": "h", "origin": "ours", "licence": "", "decision": "maybe", "notice": ""},
    ]
    f = rc.check_provenance(rows)
    flagged = sorted({x["message"].split(":")[0] for x in f})
    assert flagged == ["b", "c", "d", "g", "h"]


def test_cli_terms_file_is_excluded_and_exit_codes():
    with tempfile.TemporaryDirectory() as t:
        repo = make_repo(pathlib.Path(t) / "repo")
        terms = repo / "private-terms.txt"
        terms.write_text("# comment\nAcme Widgets\n", encoding="utf-8")
        prov = repo / "provenance.csv"
        prov.write_text("path,origin,licence,decision,notice\nsrc/tool.py,ours,,ship,\n", encoding="utf-8")
        run = lambda *a: subprocess.run([sys.executable, "-I", str(SCRIPT), *map(str, a)], capture_output=True, text=True)
        good = run(repo, "--terms", terms, "--provenance", prov)
        assert good.returncode == 0, good.stdout
        (repo / "README.md").write_text("# Sample tool\nBuilt for Acme Widgets.\n", encoding="utf-8")
        bad = run(repo, "--terms", terms, "--json")
        assert bad.returncode == 1
        assert json.loads(bad.stdout)["count"] == 1
        assert "Acme" not in bad.stdout
        assert run(pathlib.Path(t) / "missing").returncode == 2


def test_allow_patterns_skip_restricted_but_not_leaks():
    with tempfile.TemporaryDirectory() as t:
        repo = make_repo(pathlib.Path(t), {
            "docs/licences.md": "Never bundle non-commercial or proprietary material.\nOwner: Acme Widgets\n",
        })
        f = rc.check_repo(repo, ["Acme Widgets"], set())
        assert [x["check"] for x in f].count("restricted") == 1  # one finding per line, both labels
        assert "non-commercial and proprietary" in [x for x in f if x["check"] == "restricted"][0]["message"]
        f = rc.check_repo(repo, ["Acme Widgets"], set(), allow=[r"^Never bundle"])
        assert [x["check"] for x in f] == ["leak"]


def test_version_numbers_are_not_network_addresses():
    assert not rc.IP_RE.search("Tested on macOS 10.15.7 and tool 10.0.1")
    assert rc.IP_RE.search("host " + "10." + "1.2.3")


def test_licence_file_names():
    names = ["LICENSE", "LICENSE.md", "licence.txt", "COPYING", "NOTICE", "LICENSE-MIT", "LICENSE_APACHE"]
    assert all(rc.LICENCE_NAME_RE.match(n) for n in names)
    assert not any(rc.LICENCE_NAME_RE.match(n) for n in ["licences.md", "notice-board.md", "README.md"])



# --- crew profile (.crew/) -------------------------------------------------------------------------------
def _load_fresh(rel, name):
    import importlib.util as _iu
    import pathlib as _pl
    root = _pl.Path(__file__).resolve().parents[1]
    sp = _iu.spec_from_file_location(name + "_profile_test", root / rel)
    mod = _iu.module_from_spec(sp)
    sp.loader.exec_module(mod)
    return mod


def _in_temp_dir(fn):
    import os as _os
    import tempfile as _tf
    old = _os.getcwd()
    with _tf.TemporaryDirectory() as tmp:
        _os.chdir(tmp)
        try:
            return fn(tmp)
        finally:
            _os.chdir(old)

REL = "skills/open-source-program-manager-agent/scripts/release_check.py"


def test_runs_with_no_crew_folder_and_self_test_finds_canary():
    import contextlib, io, os
    mod = _load_fresh(REL, "release_check")
    assert mod.self_test(["examplecanaryterm"], []) == []
    def body(tmp):
        repo = os.path.join(tmp, "repo")
        os.makedirs(repo)
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            code = mod.main([repo])
        assert code == 1 and "files" in out.getvalue()
        with open(os.path.join(tmp, "terms.txt"), "w") as fh:
            fh.write("examplecanaryterm\n")
        os.makedirs(".crew")
        with open(".crew/profile.md", "w") as fh:
            fh.write("terms_file: terms.txt\n")
        with open(os.path.join(repo, "notes.md"), "w") as fh:
            fh.write("mentions examplecanaryterm here\n")
        out2 = io.StringIO()
        with contextlib.redirect_stdout(out2):
            mod.main([repo])
        assert "leak" in out2.getvalue(), out2.getvalue()
    _in_temp_dir(body)


def test_self_test_reports_a_blind_scanner():
    mod = _load_fresh(REL, "release_check")
    real = mod.check_repo
    try:
        mod.check_repo = lambda *a, **k: []
        assert "email" in mod.self_test([], [])
    finally:
        mod.check_repo = real
