"""Unit tests for input validation helpers."""

import pytest
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from utils.validators import validate_email, validate_date, validate_status


class TestValidateEmail:
    def test_valid_email(self):
        assert validate_email("User@Example.COM") == "user@example.com"

    def test_strips_whitespace(self):
        assert validate_email("  dev@test.io  ") == "dev@test.io"

    def test_missing_at_raises(self):
        with pytest.raises(ValueError):
            validate_email("notanemail")

    def test_missing_domain_raises(self):
        with pytest.raises(ValueError):
            validate_email("user@")

    def test_missing_tld_raises(self):
        with pytest.raises(ValueError):
            validate_email("user@domain")


class TestValidateDate:
    def test_valid_date(self):
        assert validate_date("2026-12-31") == "2026-12-31"

    def test_strips_whitespace(self):
        assert validate_date("  2026-01-01  ") == "2026-01-01"

    def test_wrong_format_raises(self):
        with pytest.raises(ValueError):
            validate_date("31/12/2026")

    def test_invalid_month_raises(self):
        with pytest.raises(ValueError):
            validate_date("2026-13-01")

    def test_invalid_day_raises(self):
        with pytest.raises(ValueError):
            validate_date("2026-02-30")


class TestValidateStatus:
    def test_todo(self):
        assert validate_status("todo") == "todo"

    def test_in_progress(self):
        assert validate_status("in-progress") == "in-progress"

    def test_done(self):
        assert validate_status("done") == "done"

    def test_case_insensitive(self):
        assert validate_status("TODO") == "todo"
        assert validate_status("DONE") == "done"

    def test_invalid_raises(self):
        with pytest.raises(ValueError):
            validate_status("pending")
