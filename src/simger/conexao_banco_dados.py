"""Conexão com banco de dados PostgreSQL e inicialização do esquema."""

from sqlalchemy.orm import Session

from . import models, repositories
from .database import engine, SessionLocal, Base


def init_db(seed: bool = True) -> None:
    """Cria todas as tabelas e, opcionalmente, semeia o domínio inicial 'Pedrolingo'."""
    Base.metadata.create_all(bind=engine)
    if seed:
        db = SessionLocal()
        try:
            if not repositories.buscar_dominio_por_nome(db, "Pedrolingo"):
                repositories.criar_dominio(
                    db, nome="Pedrolingo", admin_login="pedro@gmail.com", admin_senha="batata25"
                )
        finally:
            db.close()


def get_db() -> Session:
    return SessionLocal()
