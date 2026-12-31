from unittest.mock import patch

import pytest

from gh_tt.classes.gitter import Gitter
from gh_tt.classes.semver import Semver
from gh_tt.modules.tt_handlers import handle_semver
from gh_tt.modules.tt_parser import tt_parse
from gh_tt.tests.testbed import Testbed


@pytest.fixture
def release_repo(tmp_path, monkeypatch):
    commands = [
        'git init',
        'git config user.name "Test User"',
        'git config user.email "test@example.com"',
        'git config commit.gpgsign false',
        'git commit --allow-empty -m "root"',
        'git commit --allow-empty -m "first release"',
        'git tag v1.0.0',
        'git tag 9.0.0',
        'git tag v1.0.1+build.1',
        'git commit --allow-empty -m "first preview"',
        'git tag v1.1.0-rc.1',
        'git commit --allow-empty -m "second release"',
        'git tag v1.1.0',
        'git commit --allow-empty -m "second preview"',
        'git tag v1.2.0-rc.1',
        'git tag v1.2.0-rc.1+build.1',
        'git tag v1.2.0+build.1',
        'git commit --allow-empty -m "third release"',
        'git tag v1.2.0',
        'git commit --allow-empty -m "later build"',
        'git tag v1.2.0+build.2',
        'git commit --allow-empty -m "later release"',
        'git tag v1.3.0',
        'git branch v0.9.0',
    ]
    Testbed.gitter_run_all(commands, cwd=tmp_path)
    monkeypatch.setattr(Gitter, 'workdir', tmp_path)
    return Semver.with_tags_loaded(prefix='v')


@pytest.mark.unittest
def test_note_from_to_args():
    semver = Semver(tag_string='0.9.0\n1.0.0\n1.0.0-rc1')
    with patch.object(semver, 'note_md', return_value='Mock release note') as note:
        semver.note(from_ref='0.9.0', to_ref='1.0.0')
        note.assert_called_with(from_ref='0.9.0', to_ref='1.0.0')

        semver.note()
        assert str(note.call_args.kwargs['from_ref']) == '0.9.0'
        assert str(note.call_args.kwargs['to_ref']) == '1.0.0'


@pytest.mark.unittest
@pytest.mark.parametrize(('target', 'baseline', 'included', 'excluded'), [
    ('v1.1.0-rc.1', 'v1.0.0', 'first preview', 'first release'),
    ('v1.1.0', 'v1.0.0', 'second release', 'first release'),
    ('v1.2.0-rc.1', 'v1.1.0', 'second preview', 'second release'),
    ('v1.2.0-rc.1+build.1', 'v1.1.0', 'second preview', 'second release'),
    ('v1.3.0', 'v1.2.0', 'later release', 'third release'),
    ('v1.2.0+build.2', 'v1.2.0', 'later build', 'third release'),
])
def test_note_selects_plain_release_for_explicit_target(
        release_repo, target, baseline, included, excluded):
    note = release_repo.note(to_ref=target)
    assert f'../../compare/{baseline}..{target}' in note
    assert included in note
    assert excluded not in note


@pytest.mark.unittest
def test_note_first_release_uses_root_commit(release_repo):
    root, _ = Testbed.gitter_run('git rev-list --max-parents=0 HEAD',
                                 cwd=Gitter.workdir)
    note = release_repo.note(to_ref='v1.0.0')
    assert f'../../compare/{root}..v1.0.0' in note
    assert 'first release' in note


@pytest.mark.unittest
def test_note_preserves_explicit_from_and_non_tag_target(release_repo):
    note = release_repo.note(from_ref='v1.0.0', to_ref='v1.3.0')
    assert '../../compare/v1.0.0..v1.3.0' in note

    note = release_repo.note(to_ref='HEAD')
    assert '../../compare/v1.2.0..HEAD' in note

    note = release_repo.note(to_ref='v0.9.0')
    assert '../../compare/v1.2.0..v0.9.0' in note


@pytest.mark.unittest
@pytest.mark.usefixtures('release_repo')
def test_note_command_writes_release_notes_in_selected_namespace(tmp_path, capsys):
    output = tmp_path / 'release-note.txt'
    handle_semver(tt_parse(['semver', 'note', '--prefix', 'v', '--to', 'v1.1.0',
                            '--filename', str(output)]))
    assert capsys.readouterr().out.strip() == str(output)
    assert '../../compare/v1.0.0..v1.1.0' in output.read_text()
