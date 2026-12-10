import subprocess

import pytest

from gh_tt.classes.devbranch import Devbranch
from gh_tt.classes.gitter import Gitter
from gh_tt.modules.tt_handlers import handle_wrapup
from gh_tt.modules.tt_parser import tt_parse

pytestmark = pytest.mark.unittest


def git(repo, *args):
    return subprocess.run(
        [Gitter.git_path, *args], cwd=repo, check=True, capture_output=True, text=True
    ).stdout.strip()


@pytest.fixture
def repo(tmp_path, monkeypatch):
    remote = tmp_path / 'remote.git'
    repo = tmp_path / 'repo'
    repo.mkdir()
    git(tmp_path, 'init', '--bare', str(remote))
    git(repo, 'init', '-b', '63-test')
    git(repo, 'config', 'user.name', 'Test')
    git(repo, 'config', 'user.email', 'test@example.invalid')
    git(repo, 'config', 'commit.gpgsign', 'false')
    (repo / 'base').write_text('base\n')
    git(repo, 'add', '-A')
    git(repo, 'commit', '-m', 'base')
    git(repo, 'remote', 'add', 'origin', str(remote))
    git(repo, 'push', '-u', 'origin', 'HEAD')
    monkeypatch.setattr(Gitter, 'workdir', repo)
    monkeypatch.setattr(Gitter, 'verbose', False)
    monkeypatch.setattr(
        'gh_tt.classes.devbranch.Config.config',
        lambda: {'wrapup': {'policies': {'warn_about_rebase': False}}},
    )

    async def load_props(branch, names):
        values = {
            'branch_name': '63-test',
            'status': git(repo, 'status', '--porcelain'),
            'sha1': git(repo, 'rev-parse', 'HEAD'),
            'remote_sha1': git(repo, 'rev-parse', 'origin/63-test'),
            'merge_base': 'base',
            'default_sha1': 'base',
            'me': 'tester',
        }
        for name in names:
            branch.set(name, values[name])

    monkeypatch.setattr(Devbranch, '_assert_props', load_props)
    monkeypatch.setattr('gh_tt.classes.devbranch.Issue.load', lambda self, **_kwargs: self)
    monkeypatch.setattr('gh_tt.classes.devbranch.Issue.get', lambda _self, _name: [])
    monkeypatch.setattr(Devbranch, '_get_responsibles', lambda _self, **_kwargs: '')
    return repo


@pytest.mark.parametrize(
    ('argv', 'message', 'add_args', 'poll', 'verbose'),
    [
        (['message', '--', 'add', '-A'], 'message', ['-A'], None, False),
        (['-m', 'message', '--poll', '-v', '--', 'add', '--', 'a b'],
         'message', ['--', 'a b'], True, True),
        (['--message', 'message', '--no-poll', '--', 'add', '-u'],
         'message', ['-u'], False, False),
        (['--', 'add'], 'add', None, None, False),
        (['--', '-message'], '-message', None, None, False),
        (['message', '--'], 'message', None, None, False),
    ],
)
def test_wrapup_parser(argv, message, add_args, poll, verbose):
    parsed = tt_parse(['wrapup', *argv])
    assert (parsed.message_by_flag or parsed.message) == message
    assert parsed.add_args == add_args
    assert parsed.poll is poll
    assert parsed.verbose is verbose


@pytest.mark.parametrize('tail', [['add'], ['push', '-f'], ['-A']])
def test_wrapup_parser_rejects_invalid_operations(tail):
    with pytest.raises(SystemExit) as exc:
        tt_parse(['wrapup', 'message', '--', *tail])
    assert exc.value.code == 2


def test_wrapup_help_documents_explicit_staging(capsys):
    with pytest.raises(SystemExit) as exc:
        tt_parse(['wrapup', '--help'])

    assert exc.value.code == 0
    help_text = capsys.readouterr().out
    assert 'gh tt wrapup "message" -- add -A' in help_text
    assert 'gh tt wrapup "message" -- add -- "path with spaces"' in help_text
    assert 'replaces automatic staging' in help_text


def test_wrapup_handler_passes_add_arguments(mocker):
    wrapup = mocker.patch('gh_tt.modules.tt_handlers.Devbranch.wrapup')
    args = tt_parse(['wrapup', '-m', 'message', '--no-poll', '--', 'add', '-A'])
    handle_wrapup(args)
    wrapup.assert_called_once_with('message', add_args=['-A'])


@pytest.mark.parametrize('already_staged', [False, True])
def test_wrapup_implicit_staging(repo, already_staged):
    (repo / 'one').write_text('one')
    (repo / 'two').write_text('two')
    if already_staged:
        git(repo, 'add', 'one')

    Devbranch().wrapup('message')

    committed = set(git(repo, 'diff-tree', '--no-commit-id', '--name-only', '-r', 'HEAD').splitlines())
    assert committed == ({'one'} if already_staged else {'one', 'two'})
    assert git(repo, 'status', '--porcelain') == ('?? two' if already_staged else '')


def test_wrapup_explicit_add_all_includes_existing_and_unstaged(repo):
    (repo / 'one').write_text('one')
    (repo / 'two').write_text('two')
    git(repo, 'add', 'one')

    Devbranch().wrapup('message', ['-A'])

    assert set(git(repo, 'diff-tree', '--no-commit-id', '--name-only', '-r', 'HEAD').splitlines()) == {'one', 'two'}
    assert git(repo, 'status', '--porcelain') == ''
    assert git(repo, 'rev-parse', 'HEAD') == git(repo, 'rev-parse', 'origin/63-test')


def test_wrapup_explicit_add_preserves_path_as_data(repo):
    name = 'file $(touch injected) {{braces}} with spaces'
    (repo / name).write_text('target')
    (repo / 'other').write_text('other')

    Devbranch().wrapup('message', ['--', name])

    assert git(repo, 'show', f'HEAD:{name}') == 'target'
    assert not (repo / 'injected').exists()
    assert git(repo, 'status', '--porcelain') == '?? other'


def test_wrapup_explicit_add_recognizes_staged_rename(repo):
    git(repo, 'mv', 'base', 'renamed')
    (repo / 'other').write_text('other')

    Devbranch().wrapup('message', ['--', 'other'])

    assert git(repo, 'show', 'HEAD:renamed') == 'base'
    assert git(repo, 'show', 'HEAD:other') == 'other'


@pytest.mark.parametrize('kind', ['modified', 'added', 'renamed', 'deleted'])
def test_status_preserves_both_staged_and_unstaged_changes(repo, kind):
    path = repo / ('new' if kind in {'added', 'deleted'} else 'base')
    if kind == 'renamed':
        git(repo, 'mv', 'base', 'renamed')
        path = repo / 'renamed'
    else:
        path.write_text('staged')
        git(repo, 'add', path.name)
    if kind == 'deleted':
        path.unlink()
    else:
        path.write_text('unstaged')

    branch = Devbranch()
    branch._load_status()

    assert len(branch.get('staged_changes')) == 1
    assert branch.get('staged_changes') == branch.get('unstaged_changes')


@pytest.mark.parametrize('add_args', [['--', 'missing'], ['--', 'base']])
def test_wrapup_explicit_add_failure_never_commits_or_pushes(repo, add_args, capsys):
    (repo / 'ahead').write_text('ahead')
    git(repo, 'add', 'ahead')
    git(repo, 'commit', '-m', 'ahead')
    (repo / 'unstaged').write_text('unstaged')
    head = git(repo, 'rev-parse', 'HEAD')
    remote = git(repo, 'rev-parse', 'origin/63-test')

    with pytest.raises(SystemExit) as exc:
        Devbranch().wrapup('message', add_args)

    assert exc.value.code == 1
    assert 'git add' in capsys.readouterr().err
    assert git(repo, 'rev-parse', 'HEAD') == head
    assert git(repo, 'rev-parse', 'origin/63-test') == remote
    assert git(repo, 'status', '--porcelain') == '?? unstaged'
