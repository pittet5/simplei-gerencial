"""Lógica de autenticação e domínios — persistência PostgreSQL."""

import bcrypt
import json as _json

from . import usuarios, repositories, models
from .database import SessionLocal
from email_validator import validate_email, EmailNotValidError


class EmailJaExisteErro(Exception):
    """Usuário com este e-mail já existe"""
    pass


class EmailNaoEhValidoErro(Exception):
    """E-mail inválido"""
    pass


class UsuarioNaoExisteErro(Exception):
    """Usuário não existe no sistema"""
    pass


class UsuarioJaExisteErro(Exception):
    """Usuário já existe no sistema"""
    pass


class SenhaNaoEhValidaErro(Exception):
    """Senha ou usuário incorreto"""
    pass


class DominioNaoExisteErro(Exception):
    """Domínio não existe no sistema"""
    pass


def _get_db():
    return SessionLocal()


def criar_novo_administrador(login: str, senha: str) -> usuarios.Administrador:

    db = _get_db()
    try:
        if usuarios.login_existe(login):
            raise EmailJaExisteErro("Usuário com este e-mail já existe")

        try:
            validate_email(login, check_deliverability=False)
        except EmailNotValidError:
            raise EmailNaoEhValidoErro("E-mail inválido")

        if len(senha) < 8:
            raise ValueError("Senha deve ter no mínimo 8 caracteres")

        orm_admin = repositories.criar_administrador(db, login=login, senha=senha, dominio_id=None)
        admin = usuarios.Administrador.__new__(usuarios.Administrador)
        admin.login = orm_admin.login
        admin.senha = orm_admin.senha_hash
        admin.permissoes = list(usuarios.Permissao)
        return admin
    finally:
        db.close()


def criar_novo_dominio(nome_dominio: str, admin_dominio: usuarios.Administrador) -> bool:

    db = _get_db()
    try:
        if repositories.buscar_dominio_por_nome(db, nome_dominio):
            return False

        if len(nome_dominio) <= 4:
            return False

        dominio = repositories.criar_dominio(db, nome=nome_dominio)

        admin_orm = (
            db.query(models.Administrador)
            .filter(models.Administrador.login == admin_dominio.login)
            .first()
        )
        if admin_orm is None:
            return False

        repositories.vincular_administrador_ao_dominio(db, admin=admin_orm, dominio=dominio)
        return True
    finally:
        db.close()


def criar_novo_usuario_dominio(
    usuario_espelho: str, login_usuario: str, senha_usuario: str, dominio: str
) -> usuarios.Usuario:

    db = _get_db()
    try:
        if not usuarios.login_existe(usuario_espelho):
            raise UsuarioNaoExisteErro("Usuário espelho não existe no sistema")

        if usuarios.login_existe(login_usuario):
            raise UsuarioJaExisteErro("Usuário já está cadastrado no sistema")

        dominio_orm = repositories.buscar_dominio_por_nome(db, dominio)
        if dominio_orm is None:
            raise DominioNaoExisteErro("Domínio não existe no sistema")

        espelho_orm = (
            db.query(models.Usuario)
            .filter(
                models.Usuario.login == usuario_espelho,
                models.Usuario.dominio_id == dominio_orm.id,
            )
            .first()
        )
        admin_orm = (
            db.query(models.Administrador)
            .filter(
                models.Administrador.login == usuario_espelho,
                models.Administrador.dominio_id == dominio_orm.id,
            )
            .first()
        )

        if espelho_orm is None and admin_orm is None:
            raise UsuarioNaoExisteErro("Usuário espelho não existe no sistema")

        permissoes = []
        if espelho_orm:
            permissoes = _json.loads(espelho_orm.permissoes or "[]")
        elif admin_orm:
            permissoes = list(usuarios.Permissao)

        orm_usuario = repositories.criar_usuario(
            db,
            login=login_usuario,
            senha=senha_usuario,
            dominio=dominio_orm,
            permissoes=permissoes,
        )
        return usuarios.Usuario.from_orm(orm_usuario)
    finally:
        db.close()


def fazer_login(login_usuario: str, senha_usuario: str) -> usuarios.Usuario:

    db = _get_db()
    try:
        if not usuarios.login_existe(login_usuario):
            raise UsuarioNaoExisteErro("Usuário não existe no sistema")

        admin = (
            db.query(models.Administrador)
            .filter(models.Administrador.login == login_usuario)
            .first()
        )
        if admin:
            admin_obj = usuarios.Administrador.from_orm(admin)
            if admin_obj.eh_senha_correta(senha_usuario):
                return admin_obj
            raise SenhaNaoEhValidaErro("Senha ou usuário incorreto")

        usuario = (
            db.query(models.Usuario)
            .filter(models.Usuario.login == login_usuario)
            .first()
        )
        if usuario:
            usuario_obj = usuarios.Usuario.from_orm(usuario)
            if usuario_obj.eh_senha_correta(senha_usuario):
                return usuario_obj
            raise SenhaNaoEhValidaErro("Senha ou usuário incorreto")

        raise UsuarioNaoExisteErro("Usuário não existe no sistema")
    finally:
        db.close()


def dominio_do_usuario(usuario: usuarios.Usuario) -> str:

    db = _get_db()
    try:
        for dom in db.query(models.Dominio).all():
            for u in dom.usuarios:
                if u.login == usuario.login:
                    return dom.nome
        return ''
    finally:
        db.close()


def dominio_do_administrador(admin: usuarios.Administrador) -> str:

    db = _get_db()
    try:
        for dom in db.query(models.Dominio).all():
            if dom.administrador and dom.administrador.login == admin.login:
                return dom.nome
        return ''
    finally:
        db.close()


def excluir_usuario(usuario: usuarios.Usuario) -> bool:

    db = _get_db()
    try:
        dominio_orm = None
        for dom in db.query(models.Dominio).all():
            for u in dom.usuarios:
                if u.login == usuario.login:
                    dominio_orm = dom
                    break
            if dominio_orm:
                break

        if dominio_orm is None:
            return False

        orm_usuario = (
            db.query(models.Usuario)
            .filter(models.Usuario.login == usuario.login, models.Usuario.dominio_id == dominio_orm.id)
            .first()
        )
        if orm_usuario:
            db.delete(orm_usuario)
            db.commit()
            return True
        return False
    finally:
        db.close()
