"""Repositórios de acesso a dados — substituem as listas em memória."""

from datetime import datetime
import json
import bcrypt
from sqlalchemy.orm import Session

from . import models
from .database import SessionLocal


def get_db() -> Session:
    return SessionLocal()


# ---------- Auditoria (RNF009) ----------

def registrar_auditoria(
    db: Session,
    usuario: str,
    acao: str,
    entidade_afetada: str,
    valores_antes: dict | None = None,
    valores_depois: dict | None = None,
) -> None:
    log = models.LogAuditoria(
        usuario=usuario,
        acao=acao,
        timestamp=datetime.utcnow(),
        entidade_afetada=entidade_afetada,
        valores_antes=json.dumps(valores_antes, ensure_ascii=False) if valores_antes else None,
        valores_depois=json.dumps(valores_depois, ensure_ascii=False) if valores_depois else None,
    )
    db.add(log)
    db.commit()


# ---------- Domínio ----------

def criar_dominio(db: Session, nome: str) -> models.Dominio:
    if db.query(models.Dominio).filter(models.Dominio.nome == nome).first():
        raise ValueError(f"Domínio '{nome}' já existe")
    if len(nome) <= 4:
        raise ValueError("Domínio deve ter mais de 4 caracteres")
    dominio = models.Dominio(nome=nome)
    db.add(dominio)
    db.commit()
    db.refresh(dominio)
    return dominio


def buscar_dominio_por_nome(db: Session, nome: str) -> models.Dominio | None:
    return db.query(models.Dominio).filter(models.Dominio.nome == nome).first()


def listar_dominios(db: Session) -> list[models.Dominio]:
    return db.query(models.Dominio).all()


# ---------- Administrador ----------

def criar_administrador(
    db: Session, login: str, senha: str, dominio_id: int | None = None
) -> models.Administrador:
    if db.query(models.Administrador).filter(models.Administrador.login == login).first():
        raise ValueError(f"Administrador '{login}' já existe")
    if len(senha) < 8:
        raise ValueError("Senha deve ter no mínimo 8 caracteres")
    senha_hash = bcrypt.hashpw(senha.encode("utf-8"), bcrypt.gensalt(rounds=12)).decode("utf-8")
    admin = models.Administrador(
        login=login,
        senha_hash=senha_hash,
        dominio_id=dominio_id,
    )
    db.add(admin)
    db.commit()
    db.refresh(admin)
    return admin


def vincular_administrador_ao_dominio(
    db: Session, admin: models.Administrador, dominio: models.Dominio
) -> None:
    admin.dominio_id = dominio.id
    db.commit()
    db.refresh(admin)


def buscar_administrador_por_login(db: Session, login: str) -> models.Administrador | None:
    return db.query(models.Administrador).filter(models.Administrador.login == login).first()


# ---------- Usuário ----------

def criar_usuario(
    db: Session,
    login: str,
    senha: str,
    dominio: models.Dominio,
    permissoes: list | None = None,
) -> models.Usuario:
    if db.query(models.Usuario).filter(models.Usuario.login == login).first():
        raise ValueError(f"Usuário '{login}' já existe")
    if len(senha) < 8:
        raise ValueError("Senha deve ter no mínimo 8 caracteres")
    senha_hash = bcrypt.hashpw(senha.encode("utf-8"), bcrypt.gensalt(rounds=12)).decode("utf-8")
    usuario = models.Usuario(
        login=login,
        senha_hash=senha_hash,
        permissoes=json.dumps([p.value if hasattr(p, 'value') else p for p in (permissoes or [])], ensure_ascii=False),
        dominio_id=dominio.id,
    )
    db.add(usuario)
    db.commit()
    db.refresh(usuario)
    return usuario


def buscar_usuario_por_login_e_dominio(
    db: Session, login: str, dominio_id: int
) -> models.Usuario | None:
    return (
        db.query(models.Usuario)
        .filter(models.Usuario.login == login, models.Usuario.dominio_id == dominio_id)
        .first()
    )


def listar_usuarios_por_dominio(db: Session, dominio_id: int) -> list[models.Usuario]:
    return db.query(models.Usuario).filter(models.Usuario.dominio_id == dominio_id).all()


def excluir_usuario(db: Session, usuario: models.Usuario) -> None:
    db.delete(usuario)
    db.commit()


# ---------- Colaborador ----------

def proxima_matricula(db: Session, dominio_id: int) -> int:
    ultimo = (
        db.query(models.Colaborador.matricula)
        .filter(models.Colaborador.dominio_id == dominio_id)
        .order_by(models.Colaborador.matricula.desc())
        .first()
    )
    return (ultimo[0] if ultimo else -1) + 1


def criar_colaborador(
    db: Session,
    nome: str,
    salario_base: float,
    tipo: models.TipoColaborador,
    dominio: models.Dominio,
    percentual_comissao: float = 0.0,
    valor_de_vendas: float = 0.0,
    valor_por_unidade_produzida: float = 0.0,
    quantidade_produzida: float = 0.0,
) -> models.Colaborador:
    if not nome or not nome.strip():
        raise ValueError("Nome é obrigatório")
    if salario_base < 0:
        raise ValueError("Salário base não pode ser negativo")
    if tipo == models.TipoColaborador.Comissionado and (
        percentual_comissao < 0 or valor_de_vendas < 0
    ):
        raise ValueError("Valores de comissão não podem ser negativos")
    if tipo == models.TipoColaborador.Produtividade and (
        valor_por_unidade_produzida < 0 or quantidade_produzida < 0
    ):
        raise ValueError("Valores de produção não podem ser negativos")

    matricula = proxima_matricula(db, dominio.id)
    colaborador = models.Colaborador(
        matricula=matricula,
        nome=nome.strip(),
        salario_base=salario_base,
        tipo=tipo,
        percentual_comissao=percentual_comissao,
        valor_de_vendas=valor_de_vendas,
        valor_por_unidade_produzida=valor_por_unidade_produzida,
        quantidade_produzida=quantidade_produzida,
        dominio_id=dominio.id,
    )
    db.add(colaborador)
    db.commit()
    db.refresh(colaborador)
    return colaborador


def buscar_colaborador_por_matricula(
    db: Session, matricula: int, dominio_id: int
) -> models.Colaborador | None:
    return (
        db.query(models.Colaborador)
        .filter(models.Colaborador.matricula == matricula, models.Colaborador.dominio_id == dominio_id)
        .first()
    )


def listar_colaboradores_por_dominio(db: Session, dominio_id: int) -> list[models.Colaborador]:
    return db.query(models.Colaborador).filter(models.Colaborador.dominio_id == dominio_id).all()


def alterar_colaborador(
    db: Session,
    matricula: int,
    dominio_id: int,
    nome: str | None = None,
    salario_base: float | None = None,
    tipo: models.TipoColaborador | None = None,
    percentual_comissao: float | None = None,
    valor_de_vendas: float | None = None,
    valor_por_unidade_produzida: float | None = None,
    quantidade_produzida: float | None = None,
) -> models.Colaborador | None:
    """Altera dados cadastrais. Matrícula é imutável. Recalcula salário conforme tipo."""
    col = buscar_colaborador_por_matricula(db, matricula, dominio_id)
    if col is None:
        return None

    antes = {
        "nome": col.nome,
        "salario_base": col.salario_base,
        "tipo": col.tipo.value if col.tipo else None,
        "percentual_comissao": col.percentual_comissao,
        "valor_de_vendas": col.valor_de_vendas,
        "valor_por_unidade_produzida": col.valor_por_unidade_produzida,
        "quantidade_produzida": col.quantidade_produzida,
    }

    if nome is not None:
        if not nome.strip():
            raise ValueError("Nome é obrigatório")
        col.nome = nome.strip()
    if salario_base is not None:
        if salario_base < 0:
            raise ValueError("Salário base não pode ser negativo")
        col.salario_base = salario_base
    if tipo is not None:
        col.tipo = tipo
    if percentual_comissao is not None:
        if percentual_comissao < 0:
            raise ValueError("Percentual de comissão não pode ser negativo")
        col.percentual_comissao = percentual_comissao
    if valor_de_vendas is not None:
        if valor_de_vendas < 0:
            raise ValueError("Valor de vendas não pode ser negativo")
        col.valor_de_vendas = valor_de_vendas
    if valor_por_unidade_produzida is not None:
        if valor_por_unidade_produzida < 0:
            raise ValueError("Valor por unidade não pode ser negativo")
        col.valor_por_unidade_produzida = valor_por_unidade_produzida
    if quantidade_produzida is not None:
        if quantidade_produzida < 0:
            raise ValueError("Quantidade produzida não pode ser negativa")
        col.quantidade_produzida = quantidade_produzida

    db.commit()
    db.refresh(col)

    depois = {
        "nome": col.nome,
        "salario_base": col.salario_base,
        "tipo": col.tipo.value if col.tipo else None,
        "percentual_comissao": col.percentual_comissao,
        "valor_de_vendas": col.valor_de_vendas,
        "valor_por_unidade_produzida": col.valor_por_unidade_produzida,
        "quantidade_produzida": col.quantidade_produzida,
    }
    return col, antes, depois


def excluir_colaborador(db: Session, matricula: int, dominio_id: int) -> bool:
    col = buscar_colaborador_por_matricula(db, matricula, dominio_id)
    if col is None:
        return False
    db.delete(col)
    db.commit()
    return True


def calcular_salario_total(colaborador: models.Colaborador) -> float:
    if colaborador.tipo == models.TipoColaborador.Comissionado:
        return colaborador.salario_base + (
            colaborador.valor_de_vendas * (colaborador.percentual_comissao / 100.0)
        )
    if colaborador.tipo == models.TipoColaborador.Produtividade:
        return colaborador.salario_base + (
            colaborador.valor_por_unidade_produzida * colaborador.quantidade_produzida
        )
    return colaborador.salario_base
