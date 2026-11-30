"""Unit tests for MariaDB client skip-ssl config (ERPNext v16.61+).

frappe/erpnext images from ~v16.61 ship MariaDB client 11.8+, which requires
TLS by default. demostackkit's compose MariaDB has no TLS, so bench new-site
fails unless /home/frappe/.my.cnf sets skip-ssl.
"""

from __future__ import annotations

from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]
MY_CNF = REPO_ROOT / "infra" / "frappe-my.cnf"
COMPOSE = REPO_ROOT / "infra" / "docker-compose.yml"


def test_frappe_my_cnf_sets_skip_ssl() -> None:
    text = MY_CNF.read_text(encoding="utf-8")
    assert "[client]" in text
    assert "skip-ssl" in text


def test_compose_mounts_my_cnf_into_erpnext_containers() -> None:
    text = COMPOSE.read_text(encoding="utf-8")
    assert "./frappe-my.cnf:/home/frappe/.my.cnf:ro" in text
