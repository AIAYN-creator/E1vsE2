import pytest

from e1vse2 import __version__
from e1vse2.cli import main


def test_version_flag_prints_the_package_version(capsys):
    with pytest.raises(SystemExit) as exit_info:
        main(["--version"])
    assert exit_info.value.code == 0
    assert __version__ in capsys.readouterr().out


def test_without_the_engine_it_says_so_instead_of_guessing(capsys):
    assert main([]) == 2
    assert "todavía no" in capsys.readouterr().err
