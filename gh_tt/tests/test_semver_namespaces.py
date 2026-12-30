import pytest

from gh_tt.classes.semver import ExecutionMode, ReleaseType, Semver, SemverVersion
from gh_tt.modules.tt_handlers import handle_semver
from gh_tt.modules.tt_parser import tt_parse
from gh_tt.utils import ContractError

pytestmark = pytest.mark.unittest


def test_prefix_is_an_exact_namespace(capsys):
    semver = Semver(prefix='v', tag_string='v1.0.0\nv1.1.0-alpha.2\n1.2.0\nother-v2.0.0')
    semver.list(filter_type='all')
    output = capsys.readouterr().out
    assert str(semver.get_current_semver()) == 'v1.0.0'
    assert str(semver.get_current_semver(ReleaseType.PRERELEASE)) == 'v1.1.0-alpha.2'
    assert '1.2.0' in output
    assert 'other-v2.0.0' in output


@pytest.mark.parametrize(('tags', 'level', 'release_type', 'expected'), [
    ('v0.1.0', 'patch', ReleaseType.PRERELEASE, 'v0.1.1-alpha.1'),
    ('v0.1.0', 'minor', ReleaseType.PRERELEASE, 'v0.2.0-alpha.1'),
    ('v0.1.0', 'major', ReleaseType.PRERELEASE, 'v1.0.0-alpha.1'),
    ('v0.1.0\nv0.2.0-alpha.1', 'patch', ReleaseType.PRERELEASE, 'v0.2.1-alpha.1'),
    ('v0.1.1-alpha.2', 'prerelease', ReleaseType.PRERELEASE, 'v0.1.1-alpha.3'),
    ('v0.1.1-alpha', 'prerelease', ReleaseType.PRERELEASE, 'v0.1.1-alpha.1'),
    ('', 'patch', ReleaseType.PRERELEASE, 'v0.0.1-alpha.1'),
    ('v0.1.0\nv0.2.0-alpha.2', 'release', ReleaseType.RELEASE, 'v0.2.0'),
    ('v0.2.0-alpha.2', 'release', ReleaseType.RELEASE, 'v0.2.0'),
])
def test_bump_dry_run(tags, level, release_type, expected):
    semver = Semver(prefix='v', tag_string=tags)
    command = semver.bump(level, message=None, release_type=release_type,
                          execution_mode=ExecutionMode.DRY_RUN)
    assert command.endswith(f' {expected}')


@pytest.mark.parametrize(('tags', 'level'), [
    ('', 'prerelease'),
    ('v0.1.0\nv0.1.0-alpha.2', 'prerelease'),
    ('v0.1.0\nv0.1.0-alpha.2', 'release'),
    ('v0.1.1-alpha2', 'prerelease'),
    ('v0.1.0\nv0.2.0-alpha2\nv0.2.0-alpha.3', 'patch'),
])
def test_bump_rejects_stale_or_active_legacy_prereleases(tags, level):
    semver = Semver(prefix='v', tag_string=tags)
    release_type = ReleaseType.RELEASE if level == 'release' else ReleaseType.PRERELEASE
    with pytest.raises(ContractError):
        semver.bump(level, message=None, release_type=release_type,
                    execution_mode=ExecutionMode.DRY_RUN)


def test_superseded_legacy_prerelease_does_not_block_bump():
    semver = Semver(prefix='v', tag_string='v0.1.0-alpha2\nv0.1.0')
    command = semver.bump('patch', message=None, release_type=ReleaseType.PRERELEASE,
                          execution_mode=ExecutionMode.DRY_RUN)
    assert command.endswith(' v0.1.1-alpha.1')


def test_build_metadata_has_no_precedence():
    first = SemverVersion.from_string('1.0.0+1')
    second = SemverVersion.from_string('1.0.0+10')
    assert not first < second
    assert not second < first


def test_empty_namespace_uses_configured_initial_offset():
    semver = Semver(prefix='v', initial='1.2.3', tag_string='')
    command = semver.bump('minor', message=None, release_type=ReleaseType.PRERELEASE,
                          execution_mode=ExecutionMode.DRY_RUN)
    assert command.endswith(' v1.3.0-alpha.1')


def test_build_bump_uses_latest_sequence_and_selected_prefix(monkeypatch, capsys):
    def load(prefix=None):
        return Semver(prefix=prefix, tag_string='v1.0.0+2\nv1.0.0+10\n2.0.0+99')

    monkeypatch.setattr(Semver, 'with_tags_loaded', load)
    handle_semver(tt_parse(['semver', 'bump', '--build', '--no-sha',
                            '--prefix', 'v', '--no-run']))
    assert capsys.readouterr().out.rstrip().endswith(' v1.0.0+11')


@pytest.mark.parametrize('argv', [
    ['semver', '--prefix', 'v'],
    ['semver', 'list', '--prefix', 'v'],
    ['semver', 'note', '--prefix', 'v'],
    ['semver', 'init', '--tag', '1.0.0', '--prefix', 'v'],
    ['semver', 'bump', '--patch', '--prerelease', '--prefix', 'v'],
    ['semver', '--prefix', 'v', 'list'],
])
def test_prefix_is_available_for_all_semver_operations(argv):
    assert tt_parse(argv).prefix == 'v'


def test_handler_loads_selected_prefix_before_bumping(monkeypatch, capsys):
    def load(prefix=None):
        return Semver(prefix=prefix, tag_string='v1.0.0\n2.0.0')

    monkeypatch.setattr(Semver, 'with_tags_loaded', load)
    handle_semver(tt_parse(['semver', 'bump', '--patch', '--prerelease',
                            '--prefix', 'v', '--no-run']))
    assert capsys.readouterr().out.rstrip().endswith(' v1.0.1-alpha.1')


@pytest.mark.parametrize('argv', [
    ['semver', 'bump', '--build', '--pre'],
    ['semver', 'bump', '--release', '--pre'],
    ['semver', 'bump', '--minor', '--patch', '--pre'],
])
def test_invalid_bump_combinations_are_rejected(argv):
    with pytest.raises(SystemExit):
        tt_parse(argv)


def test_empty_prefix_overrides_config(monkeypatch):
    from gh_tt.classes.config import Config

    config = Config.config().copy()
    config['semver'] = {**config['semver'], 'prefix': 'v'}
    monkeypatch.setattr(Config, 'config', lambda: config)
    semver = Semver(prefix='', tag_string='v1.0.0\n2.0.0')
    assert str(semver.get_current_semver()) == '2.0.0'
    assert semver.get('prefix') == ''


def test_configured_prefix_is_used_for_build_without_override(monkeypatch, capsys):
    from gh_tt.classes.config import Config

    config = Config.config().copy()
    config['semver'] = {**config['semver'], 'prefix': 'v'}
    monkeypatch.setattr(Config, 'config', lambda: config)
    monkeypatch.setattr(Semver, 'with_tags_loaded',
                        lambda prefix=None: Semver(prefix=prefix, tag_string='v1.0.0+2\n2.0.0'))
    handle_semver(tt_parse(['semver', 'bump', '--build', '--no-sha', '--no-run']))
    assert capsys.readouterr().out.rstrip().endswith(' v1.0.0+3')


def test_init_ignores_versions_in_other_namespaces(monkeypatch, capsys):
    monkeypatch.setattr(Semver, 'with_tags_loaded',
                        lambda prefix=None: Semver(prefix=prefix, tag_string='1.0.0'))
    handle_semver(tt_parse(['semver', 'init', '--tag', '0.1.0', '--prefix', 'v', '--no-run']))
    assert capsys.readouterr().out.rstrip().endswith(' v0.1.0')


def test_invalid_semver_prerelease_is_classified_as_other():
    semver = Semver(prefix='v', tag_string='v1.0.0-alpha.01\nv1.0.0+01')
    tags = semver.get('semver_tags')['current']
    assert tags['other'] == ['v1.0.0-alpha.01']
    assert str(semver.get_current_semver()) == 'v1.0.0+01'


def test_note_uses_selected_namespace(monkeypatch, capsys):
    def load(prefix=None):
        return Semver(prefix=prefix, tag_string='v1.0.0\nv1.1.0\n9.0.0')

    monkeypatch.setattr(Semver, 'with_tags_loaded', load)
    monkeypatch.setattr(Semver, 'note_md', lambda _self, from_ref, to_ref: f'{from_ref}..{to_ref}')
    handle_semver(tt_parse(['semver', 'note', '--prefix', 'v']))
    assert capsys.readouterr().out.strip() == 'v1.0.0..v1.1.0'


def test_note_skips_equal_precedence_builds(monkeypatch, capsys):
    semver = Semver(prefix='v', tag_string='v1.0.0\nv1.1.0+1\nv1.1.0+2')
    monkeypatch.setattr(semver, 'note_md', lambda from_ref, to_ref: f'{from_ref}..{to_ref}')
    semver.note()
    assert capsys.readouterr().out.strip() == 'v1.0.0..v1.1.0+1'
