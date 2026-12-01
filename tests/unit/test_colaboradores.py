"""Testes unitários — domínio de colaboradores e cálculo de salário (colaboradores.py)."""

import pytest

from simger import colaboradores
from simger.colaboradores import TipoColaborador


# ---------------- Cadastro ----------------

def test_cadastrar_colaborador_padrao_sucesso(db_session):
    """RF005/RF006: cadastro colaborador Padrão."""
    from simger import models
    dominio = db_session.query(models.Dominio).first()
    assert dominio is not None
    ok = colaboradores.cadastrar_colaborador("João Silva", 3000.0, TipoColaborador.Padrao)
    assert ok is True


def test_cadastrar_colaborador_nome_vazio(db_session):
    """RN002: rejeita nome vazio."""
    ok = colaboradores.cadastrar_colaborador("", 3000.0, TipoColaborador.Padrao)
    assert ok is False


def test_cadastrar_colaborador_salario_negativo(db_session):
    """RN003: rejeita salário negativo."""
    ok = colaboradores.cadastrar_colaborador("João", -100.0, TipoColaborador.Padrao)
    assert ok is False


def test_cadastrar_colaborador_comissionado_vendas_negativas(db_session):
    """RN004: rejeita vendas negativas."""
    ok = colaboradores.cadastrar_colaborador("João", 2000.0, TipoColaborador.Comissionado, -100.0)
    assert ok is False


def test_cadastrar_colaborador_producao_adicional_negativo(db_session):
    """RN006/RN007: rejeita adicional negativo para produção."""
    ok = colaboradores.cadastrar_colaborador("João", 1500.0, TipoColaborador.Produtividade, -50.0)
    assert ok is False


# ---------------- Cálculo de salário ----------------

def test_calcular_salario_padrao(db_session):
    """RF010: Padrão = salário base."""
    from simger import models, repositories
    dominio = db_session.query(models.Dominio).first()
    col = repositories.criar_colaborador(
        db_session, nome="João", salario_base=3000.0, tipo=models.TipoColaborador.Padrao, dominio=dominio
    )
    from simger.colaboradores import _orm_para_dominio
    c = _orm_para_dominio(col)
    assert c.calcular_salario_total() == 3000.0


def test_calcular_salario_comissionado(db_session):
    """RF010: Comissionado = base + (vendas × comissão%)."""
    from simger import models, repositories
    dominio = db_session.query(models.Dominio).first()
    col = repositories.criar_colaborador(
        db_session, nome="Maria", salario_base=2000.0, tipo=models.TipoColaborador.Comissionado,
        dominio=dominio, percentual_comissao=5.0, valor_de_vendas=10000.0,
    )
    from simger.colaboradores import _orm_para_dominio
    c = _orm_para_dominio(col)
    assert c.calcular_salario_total() == 2500.0


def test_calcular_salario_producao(db_session):
    """RF010: Produção = base + (quantidade × valor unidade)."""
    from simger import models, repositories
    dominio = db_session.query(models.Dominio).first()
    col = repositories.criar_colaborador(
        db_session, nome="José", salario_base=1500.0, tipo=models.TipoColaborador.Produtividade,
        dominio=dominio, valor_por_unidade_produzida=10.0, quantidade_produzida=100,
    )
    from simger.colaboradores import _orm_para_dominio
    c = _orm_para_dominio(col)
    assert c.calcular_salario_total() == 2500.0


# ---------------- Busca ----------------

def test_encontrar_colaborador_por_matricula(db_session):
    """Encontra colaborador por matrícula."""
    from simger import models, repositories
    from simger.colaboradores import _orm_para_dominio
    dominio = db_session.query(models.Dominio).first()
    col = repositories.criar_colaborador(
        db_session, nome="BuscaTest", salario_base=1000.0, tipo=models.TipoColaborador.Padrao, dominio=dominio
    )
    resultados = colaboradores.encontrar_colaborador(col.matricula, "")
    assert len(resultados) == 1
    assert resultados[0].nome == "BuscaTest"


def test_encontrar_colaborador_por_nome(db_session):
    """Busca por nome (contém, case-insensitive)."""
    from simger import models, repositories
    dominio = db_session.query(models.Dominio).first()
    repositories.criar_colaborador(
        db_session, nome="Carlos Silva", salario_base=1000.0, tipo=models.TipoColaborador.Padrao, dominio=dominio
    )
    resultados = colaboradores.encontrar_colaborador(-1, "carlos")
    assert len(resultados) >= 1


# ---------------- Alterar / Excluir ----------------

def test_alterar_colaborador_sucesso(db_session):
    """RF013: altera dados do colaborador."""
    from simger import models, repositories
    from simger.colaboradores import _orm_para_dominio
    dominio = db_session.query(models.Dominio).first()
    col = repositories.criar_colaborador(
        db_session, nome="Antigo", salario_base=1000.0, tipo=models.TipoColaborador.Padrao, dominio=dominio
    )
    ok = colaboradores.alterar_colaborador(col.matricula, novo_nome="Novo Nome", novo_salario=2000.0)
    assert ok is True
    c = _orm_para_dominio(
        db_session.query(models.Colaborador).filter(models.Colaborador.matricula == col.matricula).first()
    )
    assert c.nome == "Novo Nome"
    assert c.salario_base == 2000.0


def test_excluir_colaborador_sucesso(db_session):
    """RF013: exclui colaborador."""
    from simger import models, repositories
    dominio = db_session.query(models.Dominio).first()
    col = repositories.criar_colaborador(
        db_session, nome="ExcluirMe", salario_base=1000.0, tipo=models.TipoColaborador.Padrao, dominio=dominio
    )
    ok = colaboradores.excluir_colaborador(col.matricula)
    assert ok is True
    assert (
        db_session.query(models.Colaborador).filter(models.Colaborador.matricula == col.matricula).first()
        is None
    )


def test_alterar_colaborador_inexistente(db_session):
    """Retorna False para matrícula inexistente."""
    ok = colaboradores.alterar_colaborador(99999, novo_nome="X")
    assert ok is False
