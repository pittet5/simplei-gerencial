"""Modelos ORM — domínio de dados do Simplei Gerencial (PostgreSQL)."""

from datetime import datetime
from sqlalchemy import (
    Column,
    Integer,
    String,
    Float,
    DateTime,
    ForeignKey,
    Text,
    Enum as SAEnum,
)
from sqlalchemy.orm import relationship
from .database import Base
import enum


class TipoColaborador(str, enum.Enum):
    Padrao = "Padrao"
    Comissionado = "Comissionado"
    Produtividade = "Produtividade"


class Dominio(Base):
    __tablename__ = "dominios"

    id = Column(Integer, primary_key=True, index=True)
    nome = Column(String(100), unique=True, nullable=False, index=True)
    data_criacao = Column(DateTime, default=datetime.utcnow)

    administrador = relationship("Administrador", back_populates="dominio", uselist=False)
    usuarios = relationship("Usuario", back_populates="dominio")
    colaboradores = relationship("Colaborador", back_populates="dominio")


class Administrador(Base):
    __tablename__ = "administradores"

    id = Column(Integer, primary_key=True, index=True)
    login = Column(String(150), unique=True, nullable=False, index=True)
    senha_hash = Column(String(255), nullable=False)
    dominio_id = Column(Integer, ForeignKey("dominios.id"), nullable=True)

    dominio = relationship("Dominio", back_populates="administrador", uselist=False)


class Usuario(Base):
    __tablename__ = "usuarios"

    id = Column(Integer, primary_key=True, index=True)
    login = Column(String(150), nullable=False, index=True)
    senha_hash = Column(String(255), nullable=False)
    permissoes = Column(Text, nullable=True, default="[]")
    dominio_id = Column(Integer, ForeignKey("dominios.id"), nullable=False)

    dominio = relationship("Dominio", back_populates="usuarios")


class Colaborador(Base):
    __tablename__ = "colaboradores"

    id = Column(Integer, primary_key=True, index=True)
    matricula = Column(Integer, unique=True, nullable=False, index=True)
    nome = Column(String(150), nullable=False)
    salario_base = Column(Float, nullable=False, default=0.0)
    tipo = Column(SAEnum(TipoColaborador), nullable=False, default=TipoColaborador.Padrao)
    percentual_comissao = Column(Float, default=0.0)
    valor_de_vendas = Column(Float, default=0.0)
    valor_por_unidade_produzida = Column(Float, default=0.0)
    quantidade_produzida = Column(Float, default=0.0)
    dominio_id = Column(Integer, ForeignKey("dominios.id"), nullable=False)

    dominio = relationship("Dominio", back_populates="colaboradores")


class LogAuditoria(Base):
    __tablename__ = "auditoria"

    id = Column(Integer, primary_key=True, index=True)
    usuario = Column(String(150), nullable=False)
    acao = Column(String(100), nullable=False)
    timestamp = Column(DateTime, default=datetime.utcnow, index=True)
    entidade_afetada = Column(String(100), nullable=False)
    valores_antes = Column(Text, nullable=True)
    valores_depois = Column(Text, nullable=True)
