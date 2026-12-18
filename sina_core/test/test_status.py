from sina_core.status import build_status


def test_build_status_formats_uptime():
    assert build_status('OB-3K', 125) == 'OB-3K online, uptime 2m 5s'


def test_build_status_drops_fractional_seconds():
    assert build_status('OB-3K', 59.9) == 'OB-3K online, uptime 0m 59s'
