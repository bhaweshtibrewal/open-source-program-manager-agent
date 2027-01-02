"""Tests for scripts/release_check.py. Plain asserts, standard library only.

Strings that look like private data (emails, home paths, network addresses) are built from parts at runtime so this
file itself stays clean for the repo's own lint and secret scan.
"""
from __future__ import annotations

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


# Mistakes found on 2026-12-31: files with other endings were never read, and nothing said so.
def _cli(*args):
    p = subprocess.run([sys.executable, "-I", str(SCRIPT), *map(str, args)], capture_output=True, text=True,
                       cwd=tempfile.mkdtemp())
    return p.returncode, p.stdout + p.stderr


def _repo_and_terms(terms="Acme Corp\n"):
    base = pathlib.Path(tempfile.mkdtemp())
    (base / "repo").mkdir()
    repo = make_repo(base / "repo")
    (base / "terms.txt").write_bytes(terms if isinstance(terms, bytes) else terms.encode())
    return repo, base / "terms.txt"


LEAK = "ACME corp, /" + "Users/sam/x, sam" + AT + "canary-mail.test\n"


def test_every_ending_is_read():
    repo, terms = _repo_and_terms()
    names = ("app.tsx", "main.go", "note.ipynb", "a.rst", ".env.local", "Makefile", "x.lock")
    for n in names:
        (repo / n).write_text(LEAK)
    (repo / "win.txt").write_bytes(LEAK.encode("utf-16"))
    (repo / "old.csv").write_bytes(b"caf\xe9;" + LEAK.encode())
    code, text = _cli(repo, "--terms", terms)
    assert code == 1
    for n in names + ("win.txt", "old.csv"):
        assert text.count(f"{n}:1: leak: ") == 3, (n, text)


def test_a_file_that_is_not_text_is_a_finding_and_an_image_is_named():
    repo, terms = _repo_and_terms()
    (repo / "logo.png").write_bytes(b"\x89PNG\0\0")
    code, text = _cli(repo, "--terms", terms)
    assert code == 0 and "1 binary file(s) not read" in text and "logo.png" in text, text
    (repo / "data.db").write_bytes(b"SQLite\0\0")
    (repo / "nomark.txt").write_bytes("Acme Corp".encode("utf-16-le"))
    code, text = _cli(repo, "--terms", terms)
    assert code == 1 and "data.db: unread" in text and "nomark.txt: unread" in text, text


def test_a_term_that_wraps_or_sits_in_a_file_name_is_found():
    repo, terms = _repo_and_terms(("﻿Acme  Corp\r\nCafé Uno\r\n").encode())
    (repo / "a.md").write_text("we built it for Acme\nCorp last year\nand for Café Uno\n", encoding="utf-8")
    (repo / "acme-corp.md").write_text("x\n")
    (repo / "Acme Corp.md").write_text("x\n")
    code, text = _cli(repo, "--terms", terms)
    assert "a.md:2: leak: private term #1" in text and "a.md:3: leak: private term #2" in text, text
    assert "Acme Corp.md: leak: private term #1 in the file name" in text, text


def test_no_terms_is_said_and_an_empty_list_stops():
    repo, terms = _repo_and_terms("# only a note\n")
    code, text = _cli(repo)
    assert code == 0 and "private terms were NOT checked" in text, text
    assert _cli(repo, "--terms", terms)[0] == 2
    assert _cli(repo, "--terms")[0] == 2
    assert _cli(repo, "--terms", str(terms) + "x")[0] == 2


def test_only_the_exact_example_domains_are_allowed():
    repo, terms = _repo_and_terms()
    (repo / "a.md").write_text("a" + AT + "example.com b" + AT + "mail.example.org\n")
    assert _cli(repo, "--terms", terms)[0] == 0
    (repo / "a.md").write_text("x" + AT + "myexample.com\n")
    code, text = _cli(repo, "--terms", terms)
    assert code == 1 and "a.md:1: leak: email address" in text


def test_provenance_file_without_rows_or_columns_stops():
    repo, terms = _repo_and_terms()
    csv_file = terms.parent / "p.csv"
    for body in ("path,origin,licence,decision,notice\n", "file,where\na,b\n"):
        csv_file.write_text(body)
        assert _cli(repo, "--terms", terms, "--provenance", csv_file)[0] == 2, body
    csv_file.write_bytes("﻿Path,Origin,License,Decision,Notice\na.py,Third-party,MIT,Ship,TRUE\n".encode())
    code, text = _cli(repo, "--terms", terms, "--provenance", csv_file)
    assert code == 0, text


# Independent review of 2026-12-31.
def test_of_a_link_the_place_it_leads_to_is_checked():
    repo, terms = _repo_and_terms("Acme Corp\n")
    home = "/" + "Users/jane.doe/clients"
    (repo / "data.txt").symlink_to(home + "/acme corp/secret.txt")
    (repo / "folder").symlink_to("/" + "home/jane")
    (repo / "node_modules").symlink_to(home)
    (repo / "fine.md").symlink_to("README.md")
    code, out = _cli(str(repo), "--terms", str(terms))[:2]
    assert code == 1 and "4 link(s)" in out and "jane" not in out, out
    for where in ("data.txt", "folder", "node_modules"):
        assert f"{where} (the place this link leads to): leak: personal home path" in out, out
    assert "data.txt: leak: private term #1" in out and "fine.md (" not in out, out


def test_one_long_line_does_not_stop_the_check():
    import time
    start = time.time()
    assert not rc.EMAIL_RE.search("ab12" * 250_000) and not rc.EMAIL_RE.search("a@" + "b" * 500_000)
    assert time.time() - start < 5
    assert rc.EMAIL_RE.search("x" * 300 + "jane" + "@" + "corp.test")


# Mistakes found on 2027-01-02.
def test_a_home_folder_at_the_end_of_a_path_is_found():
    repo, terms = _repo_and_terms()
    mac = "/" + "Users/jane"
    for n, text in enumerate((f"cd {mac}", f'"home": "{mac}"', f"file://{mac}", f"HOME={mac}")):
        (repo / "a.md").write_text(text + "\n")
        code, out = _cli(repo, "--terms", terms)
        assert code == 1 and "a.md:1: leak: personal home path" in out, (text, out)
    (repo / "a.md").write_text("/" + "Users/<name> /" + "Users/$USER /" + "Users/... https://example.com/" + "Users/list\n")
    assert _cli(repo, "--terms", terms)[0] == 0


def test_a_term_in_the_name_of_an_image_or_unread_file_is_found():
    repo, terms = _repo_and_terms()
    (repo / "Acme Corp logo.png").write_bytes(b"\x89PNG\0\0")
    (repo / "Acme Corp").mkdir()
    (repo / "Acme Corp" / "data.db").write_bytes(b"SQLite\0\0")
    code, out = _cli(repo, "--terms", terms)
    assert code == 1 and "Acme Corp logo.png: leak: private term #1 in the file name" in out, out
    assert "Acme Corp/data.db: leak: private term #1 in the file name" in out, out


def test_lists_inside_the_folder_are_named_as_not_scanned():
    repo, terms = _repo_and_terms()
    (repo / "provenance.csv").write_text("path,origin,licence,decision,notice\nacme corp/a.py,ours,,ship,\n")
    (repo / "allow.txt").write_text("^Never bundle\n")
    code, out = _cli(repo, "--terms", terms, "--provenance", repo / "provenance.csv", "--allow", repo / "allow.txt")
    assert "the provenance file is inside this folder and was not scanned" in out, out
    assert "the allow file is inside this folder and was not scanned" in out and "terms file is inside" not in out, out


def test_a_known_licence_with_a_limit_added_is_a_finding():
    mit = "MIT License\n\nPermission is hereby granted, free of charge, to any person\n"
    for extra in ("for non-commercial purposes only", '"Commons Clause" License Condition v1.0'):
        repo, terms = _repo_and_terms()
        (repo / "LICENSE").write_text(mit + extra + "\n")
        code, out = _cli(repo, "--terms", terms)
        assert code == 1 and "LICENSE: licence: " in out, (extra, out)
    repo, terms = _repo_and_terms()
    (repo / "LICENSE").write_text("GNU GENERAL PUBLIC LICENSE\nallowed only occasionally and noncommercially\n")
    assert _cli(repo, "--terms", terms)[0] == 0


def test_licence_names_with_a_version():
    for name in ("LICENSE-APACHE-2.0", "LICENSE-2.0.txt", "LICENSE_1_0.txt", "MIT-LICENSE.txt"):
        assert rc.LICENCE_NAME_RE.match(name), name
    for name in ("license-checker.py", "LICENSES.md", "licence-notes.md"):
        assert not rc.LICENCE_NAME_RE.match(name), name


def _line(repo, name, text):
    _, terms = _repo_and_terms()
    (repo / name).parent.mkdir(parents=True, exist_ok=True)
    (repo / name).write_text(text)
    return _cli(repo, "--terms", terms)[1]


def test_a_licence_file_is_not_free_of_the_checks():
    """Security review of 2 January 2027: these passed because the name or one word in the text was enough."""
    gpl = "GNU GENERAL PUBLIC LICENSE\nallowed only occasionally and noncommercially\n"
    for name, text in (("LICENSE", gpl + "For non-commercial use only.\n"), ("LICENSE", gpl + "Commons\nClause\n"), ("vendor/x/LICENSE", "MIT License\nnon commercial use only\n"),
                       ("LICENSE_KEY_LIST.md", "This is confidential.\n"), ("COPYING", "CC BY-NC 4.0\n")):
        out = _line(_repo_and_terms()[0], name, text)
        assert f"{name}:" in out and "right to publish" in out, (name, text, out)
    for name, text in (("vendor/x/COPYING", gpl), ("vendor/x/LICENSE", "All rights reserved.\nproprietary programs\n"),
                       ("vendor/y/COPYING", "This alternative is allowed only for noncommercial\n distribution and only if\n")):
        out = _line(_repo_and_terms()[0], name, text)
        assert "right to publish" not in out, (name, text, out)


def test_a_bare_home_folder_is_named():
    user = "/Us" + "ers/jane"
    for text in (f"-I{user}", f"file://localhost{user}", f'"{user}"'):
        assert "a.txt:1: leak: personal home path" in _line(_repo_and_terms()[0], "a.txt", text + "\n"), text
    out = _line(_repo_and_terms()[0], "a.txt", '"home": "/ho' + 'me/jane"\n')
    assert "a.txt:1" in out and "home folder or a web address" in out, out
    out = _line(_repo_and_terms()[0], "a.txt", "https://api.example/Us" + "ers/1\n")
    assert "home path" not in out and "home folder" not in out, out
