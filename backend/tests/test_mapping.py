import pytest
from backend.app.mapping import (
    g3_to_bsu,
    bsu_to_g1_approx,
    absences_from_attendance,
    hours_to_studytime_cat,
)


def test_g3_to_bsu_boundaries():
    assert g3_to_bsu(0) == 1
    assert g3_to_bsu(1) == 1
    assert g3_to_bsu(6) == 3
    assert g3_to_bsu(7) == 4
    assert g3_to_bsu(10) == 5
    assert g3_to_bsu(20) == 10


def test_g3_to_bsu_invalid():
    with pytest.raises(ValueError):
        g3_to_bsu(-1)
    with pytest.raises(ValueError):
        g3_to_bsu(21)


def test_bsu_to_g1_approx():
    assert bsu_to_g1_approx(1) == 1.5
    assert bsu_to_g1_approx(4) == 7.5
    assert bsu_to_g1_approx(10) == 19.5
    with pytest.raises(ValueError):
        bsu_to_g1_approx(0)
    with pytest.raises(ValueError):
        bsu_to_g1_approx(11)


def test_absences_from_attendance():
    assert absences_from_attendance(20, 30) == 10
    assert absences_from_attendance(30, 30) == 0
    assert absences_from_attendance(0, 15) == 15


def test_absences_from_attendance_errors():
    with pytest.raises(ValueError):
        absences_from_attendance(0, 0)
    with pytest.raises(ValueError):
        absences_from_attendance(15, 10)
    with pytest.raises(ValueError):
        absences_from_attendance(-1, 10)


def test_hours_to_studytime_cat():
    assert hours_to_studytime_cat(1.0) == 1
    assert hours_to_studytime_cat(3.5) == 2
    assert hours_to_studytime_cat(7.0) == 3
    assert hours_to_studytime_cat(12.0) == 4