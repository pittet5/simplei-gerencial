"""Domínio de colaboradores e cálculo de salário — persistência PostgreSQL."""

from enum import Enum

from . import models, repositories
from .database import SessionLocal


class TipoColaborador(Enum):

    Padrao = 1
    Comissionado = 2
    Produtividade = 3


class Colaborador:

    def __init__(self, matricula: int, nome: str, salario_base: float) -> None:

        self.matricula = matricula
        self.nome = nome
        self.salario_base = salario_base

    def calcular_salario_total(self) -> float:

        return self.salario_base


class ColaboradorComissionado(Colaborador):

    def __init__(
        self,
        matricula: int,
        nome: str,
        salario_base: float,
        percentual_comissao: float,
    ) -> None:

        super().__init__(matricula, nome, salario_base)
        self.percentual_comissao = percentual_comissao
        self.valor_de_vendas: float = 0.00

    def calcular_salario_total(self) -> float:

        return self.salario_base + (self.valor_de_vendas * (self.percentual_comissao / 100.0))


class ColaboradorPorProducao(Colaborador):

    def __init__(
        self,
        matricula: int,
        nome: str,
        salario_base: float,
        valor_por_unidade_produzida: float,
    ) -> None:

        super().__init__(matricula, nome, salario_base)
        self.valor_por_unidade_produzida = valor_por_unidade_produzida
        self.quantidade_produzida: int = 0

    def calcular_salario_total(self) -> float:

        return self.salario_base + (
            self.valor_por_unidade_produzida * self.quantidade_produzida
        )


def _mapear_tipo_para_orm(tipo: TipoColaborador) -> models.TipoColaborador:

    if tipo == TipoColaborador.Padrao:
        return models.TipoColaborador.Padrao
    if tipo == TipoColaborador.Comissionado:
        return models.TipoColaborador.Comissionado
    if tipo == TipoColaborador.Produtividade:
        return models.TipoColaborador.Produtividade
    return models.TipoColaborador.Padrao


def _orm_para_dominio(orm_col: models.Colaborador) -> Colaborador:

    if orm_col.tipo == models.TipoColaborador.Comissionado:
        col = ColaboradorComissionado(
            matricula=orm_col.matricula,
            nome=orm_col.nome,
            salario_base=orm_col.salario_base,
            percentual_comissao=orm_col.percentual_comissao or 0.0,
        )
        col.valor_de_vendas = orm_col.valor_de_vendas or 0.0
        return col
    if orm_col.tipo == models.TipoColaborador.Produtividade:
        col = ColaboradorPorProducao(
            matricula=orm_col.matricula,
            nome=orm_col.nome,
            salario_base=orm_col.salario_base,
            valor_por_unidade_produzida=orm_col.valor_por_unidade_produzida or 0.0,
        )
        col.quantidade_produzida = int(orm_col.quantidade_produzida or 0)
        return col
    return Colaborador(
        matricula=orm_col.matricula,
        nome=orm_col.nome,
        salario_base=orm_col.salario_base,
    )


def _obter_dominio_ativo(db) -> models.Dominio | None:

    return db.query(models.Dominio).first()


def cadastrar_colaborador(
    nome_col: str,
    salario_col: float,
    tipo_col: TipoColaborador = TipoColaborador.Padrao,
    adicional: float = 0.0,
) -> bool:

    db = SessionLocal()
    try:
        # RN002: nome obrigatório
        if not nome_col or not nome_col.strip():
            return False

        # RN003: salário base não negativo
        if salario_col < 0.0:
            return False

        tipo_orm = _mapear_tipo_para_orm(tipo_col)

        # RN004 / RN006 / RN007: adicionais não negativos
        if tipo_col == TipoColaborador.Comissionado and adicional < 0.0:
            return False
        if tipo_col == TipoColaborador.Produtividade and adicional < 0.0:
            return False

        dominio = _obter_dominio_ativo(db)
        if dominio is None:
            return False

        repositories.criar_colaborador(
            db,
            nome=nome_col.strip(),
            salario_base=salario_col,
            tipo=tipo_orm,
            dominio=dominio,
            percentual_comissao=adicional if tipo_col == TipoColaborador.Comissionado else 0.0,
            valor_de_vendas=adicional if tipo_col == TipoColaborador.Comissionado else 0.0,
            valor_por_unidade_produzida=adicional if tipo_col == TipoColaborador.Produtividade else 0.0,
            quantidade_produzida=adicional if tipo_col == TipoColaborador.Produtividade else 0,
        )
        return True
    except Exception:
        return False
    finally:
        db.close()


def mostrar_colaborador(col_matricula: int) -> None:

    db = SessionLocal()
    try:
        orm_col = (
            db.query(models.Colaborador)
            .filter(models.Colaborador.matricula == col_matricula)
            .first()
        )
        if orm_col is None:
            print(f"Colaborador com matrícula {col_matricula} não encontrado.")
            return

        col = _orm_para_dominio(orm_col)

        if isinstance(col, ColaboradorComissionado):
            print(
                f"Nome: {col.nome}\nMatrícula: {col.matricula}\nTipo: Comissionado\n"
                f"Salário Base: {col.salario_base}\nPercentual de Comissão: {col.percentual_comissao}\n"
                f"Valor de Vendas: {col.valor_de_vendas}\nSalário Total: {col.calcular_salario_total()}"
            )
        elif isinstance(col, ColaboradorPorProducao):
            print(
                f"Nome: {col.nome}\nMatrícula: {col.matricula}\nTipo: Por Produção\n"
                f"Salário Base: {col.salario_base}\nValor Por Unidade Produzida: {col.valor_por_unidade_produzida}\n"
                f"Quantidade Produzida: {col.quantidade_produzida}\nSalário Total: {col.calcular_salario_total()}"
            )
        else:
            print(
                f"Nome: {col.nome}\nMatrícula: {col.matricula}\nTipo: Padrão\n"
                f"Salário Base: {col.salario_base}\nSalário Total: {col.calcular_salario_total()}"
            )
    finally:
        db.close()


def encontrar_colaborador(buscar_matricula, buscar_nome: str) -> list:

    db = SessionLocal()
    try:
        resultados: list = []

        # Busca por matrícula (ignorar se None, usado como "não buscar por matrícula")
        if buscar_matricula is not None and isinstance(buscar_matricula, int):
            orm_col = (
                db.query(models.Colaborador)
                .filter(models.Colaborador.matricula == buscar_matricula)
                .first()
            )
            if orm_col:
                resultados.append(_orm_para_dominio(orm_col))
                return resultados

        # Busca por nome (contém, case-insensitive)
        if buscar_nome and buscar_nome.strip():
            termo = buscar_nome.strip().lower()
            orm_cols = db.query(models.Colaborador).all()
            for orm_col in orm_cols:
                if termo in orm_col.nome.lower():
                    resultados.append(_orm_para_dominio(orm_col))

        return resultados
    finally:
        db.close()


def alterar_colaborador(
    matricula: int,
    novo_nome: str = "",
    novo_salario: float = 0.00,
    novo_tipo: TipoColaborador = TipoColaborador.Padrao,
    novo_percentual_comissao: float = 0.00,
    novo_valor_vendas: float = 0.00,
    novo_valor_por_producao: float = 0.00,
    nova_quantidade_produzida: int = 0,
) -> bool:

    db = SessionLocal()
    try:
        dominio = _obter_dominio_ativo(db)
        if dominio is None:
            return False

        resultado = repositories.alterar_colaborador(
            db,
            matricula=matricula,
            dominio_id=dominio.id,
            nome=novo_nome if novo_nome else None,
            salario_base=novo_salario if novo_salario != 0.00 else None,
            tipo=_mapear_tipo_para_orm(novo_tipo) if novo_tipo else None,
            percentual_comissao=novo_percentual_comissao if novo_percentual_comissao != 0.00 else None,
            valor_de_vendas=novo_valor_vendas if novo_valor_vendas != 0.00 else None,
            valor_por_unidade_produzida=novo_valor_por_producao if novo_valor_por_producao != 0.00 else None,
            quantidade_produzida=nova_quantidade_produzida if nova_quantidade_produzida != 0 else None,
        )
        return resultado is not None
    except Exception:
        return False
    finally:
        db.close()


def excluir_colaborador(col_matricula: int) -> bool:

    db = SessionLocal()
    try:
        dominio = _obter_dominio_ativo(db)
        if dominio is None:
            return False

        return repositories.excluir_colaborador(db, matricula=col_matricula, dominio_id=dominio.id)
    finally:
        db.close()


# Mantido para compatibilidade com interface_usuario.py (limpeza de estado ao sair)
lista_de_colaboradores: list = []
