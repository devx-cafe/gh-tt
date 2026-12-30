from unittest.mock import patch

import pytest

from gh_tt.classes.semver import Semver


@pytest.mark.unittest
def test_note_from_to_args():
    semver = Semver(tag_string='0.9.0\n1.0.0\n1.0.0-rc1')
    with patch.object(semver, 'note_md', return_value='Mock release note') as note:
        semver.note(from_ref='0.9.0', to_ref='1.0.0')
        note.assert_called_with(from_ref='0.9.0', to_ref='1.0.0')

        semver.note()
        assert str(note.call_args.kwargs['from_ref']) == '0.9.0'
        assert str(note.call_args.kwargs['to_ref']) == '1.0.0'
