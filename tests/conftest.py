"""Configuração de fixtures e caminhos para os testes do Simplei Gerencial."""

import os
import sys
from pathlib import Path

# Banco SQLite em memória apenas para testes (substitui PostgreSQL de produção)
os.environ["DATABASE_URL"] = "sqlite:///:memory:"

SRC_PATH = Path(__file__).resolve().parents[1] / "src"
if str(SRC_PATH) not in sys.path:
    sys.path.insert(0, str(SRC_PATH))

import pytest

from simger.database import engine, SessionLocal, Base


@pytest.fixture(scope="session", autouse=True)
def setup_database():
    """Cria o esquema do banco uma vez por sessão de testes."""
    Base.metadata.create_all(bind=engine)
    yield
    Base.metadata.drop_all(bind=engine)


@pytest.fixture
def db_session(monkeypatch):
    """Sessão de banco isolada por teste (rollback após cada teste).

    Faz monkeypatch do SessionLocal nos módulos que importam diretamente,
    para que todos compartilhem a mesma sessão e transação do teste.
    """
    connection = engine.connect()
    transaction = connection.begin()
    session = SessionLocal(bind=connection)

    import simger.login as login_mod
    import simger.usuarios as usuarios_mod
    import simger.colaboradores as colaboradores_mod
    import simger.folha_de_pagamento as folha_mod
    import simger.conexao_banco_dados as conexao_mod

    monkeypatch.setattr(login_mod, "SessionLocal", lambda: session)
    monkeypatch.setattr(usuarios_mod, "SessionLocal", lambda: session)
    monkeypatch.setattr(colaboradores_mod, "SessionLocal", lambda: session)
    monkeypatch.setattr(folha_mod, "SessionLocal", lambda: session)
    monkeypatch.setattr(conexao_mod, "SessionLocal", lambda: session)

    yield session

    session.close()
    transaction.rollback()
    connection.close()


@pytest.fixture(autouse=True)
def dominio_pedrolingo(db_session):
    """Cria o domínio Pedrolingo com administrador pedro@gmail.com / batata25 (autouse: disponível em todos os testes)."""
    from simger import repositories

    dominio = repositories.buscar_dominio_por_nome(db_session, "Pedrolingo")
    if dominio is None:
        dominio = repositories.criar_dominio(db_session, nome="Pedrolingo")
        repositories.criar_administrador(
            db_session,
            login="pedro@gmail.com",
            senha="batata25",
            dominio_id=dominio.id,
        )
    return dominio
