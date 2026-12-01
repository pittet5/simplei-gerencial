"""Domínio de usuários e autenticação — persistência PostgreSQL."""

import bcrypt
import json
from enum import Enum

from .database import SessionLocal
from . import models


class Permissao(Enum):

    CADASTRAR_COLABORADORES = 1
    LER_COLABORADORES = 2
    ALTERAR_COLABORADORES = 3
    EXCLUIR_COLABORADORES = 4
    CRIAR_USUARIOS = 5
    LER_USUARIOS = 6
    ALTERAR_USUARIOS = 7
    EXCLUIR_USUARIOS = 8
    ALTERAR_NOME_DOMINIO = 9
    EXCLUIR_DOMINIO = 10


class Usuario:

    def __init__(self, login: str, senha: str, permissoes: list | None = None):

        if len(senha) < 8:
            raise ValueError("Senha deve ter no mínimo 8 caracteres")

        self.login = login
        self.senha = bcrypt.hashpw(senha.encode("utf-8"), bcrypt.gensalt(rounds=12)).decode("utf-8")
        self.permissoes = permissoes if permissoes is not None else []

    @classmethod
    def from_orm(cls, orm_usuario: models.Usuario) -> "Usuario":

        instance = cls.__new__(cls)
        instance.login = orm_usuario.login
        instance.senha = orm_usuario.senha_hash
        try:
            instance.permissoes = json.loads(orm_usuario.permissoes or "[]")
        except (json.JSONDecodeError, TypeError):
            instance.permissoes = []
        return instance

    def mudar_senha(self, senha_atual: str, nova_senha: str) -> bool:

        if len(nova_senha) < 8:
            return False

        if self.eh_senha_correta(senha_atual):
            self.senha = bcrypt.hashpw(nova_senha.encode("utf-8"), bcrypt.gensalt(rounds=12)).decode("utf-8")
            db = SessionLocal()
            try:
                orm = (
                    db.query(models.Usuario)
                    .filter(models.Usuario.login == self.login)
                    .first()
                )
                if orm:
                    orm.senha_hash = self.senha
                    orm.permissoes = json.dumps(self.permissoes, ensure_ascii=False)
                    db.commit()
            finally:
                db.close()
            return True
        return False

    def eh_senha_correta(self, senha_atual: str) -> bool:

        return bcrypt.checkpw(senha_atual.encode("utf-8"), self.senha.encode("utf-8"))


class Administrador(Usuario):

    def __init__(self, login: str, senha: str):

        if len(senha) < 8:
            raise ValueError("Senha deve ter no mínimo 8 caracteres")

        self.login = login
        self.senha = bcrypt.hashpw(senha.encode("utf-8"), bcrypt.gensalt(rounds=12)).decode("utf-8")
        self.permissoes = list(Permissao)

    @classmethod
    def from_orm(cls, orm_admin: models.Administrador) -> "Administrador":

        instance = cls.__new__(cls)
        instance.login = orm_admin.login
        instance.senha = orm_admin.senha_hash
        instance.permissoes = list(Permissao)
        return instance


def login_existe(login: str) -> bool:

    db = SessionLocal()
    try:
        admin = db.query(models.Administrador).filter(models.Administrador.login == login).first()
        usuario = db.query(models.Usuario).filter(models.Usuario.login == login).first()
        return admin is not None or usuario is not None
    finally:
        db.close()


def usuario_existe(login: str) -> bool:

    return login_existe(login)


def buscar_usuario_por_login(login: str) -> Usuario | Administrador | None:

    db = SessionLocal()
    try:
        admin = db.query(models.Administrador).filter(models.Administrador.login == login).first()
        if admin:
            return Administrador.from_orm(admin)
        usuario = db.query(models.Usuario).filter(models.Usuario.login == login).first()
        if usuario:
            return Usuario.from_orm(usuario)
        return None
    finally:
        db.close()


def persistir_usuario(usuario: Usuario) -> None:

    db = SessionLocal()
    try:
        orm = (
            db.query(models.Usuario)
            .filter(models.Usuario.login == usuario.login)
            .first()
        )
        if orm:
            orm.senha_hash = usuario.senha
            orm.permissoes = json.dumps(usuario.permissoes, ensure_ascii=False)
            db.commit()
    finally:
        db.close()


def possui_permissao(usuario: Usuario, permissao: Permissao) -> bool:

    for perm in usuario.permissoes:
        if perm == permissao:
            return True

    return False


def copiar_permissoes(login: str) -> list:

    usuario = buscar_usuario_por_login(login)
    return usuario.permissoes if usuario else []


def tipo_permissao(perm: Permissao) -> str:

    if perm in range(1, 5):
        return "colaborador"

    if perm in range(5, 9):
        return "usuario"

    if perm in range(9, 11):
        return "dominio"

    return ''
