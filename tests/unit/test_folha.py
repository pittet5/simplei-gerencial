"""Testes unitários — relatórios de folha de pagamento (folha_de_pagamento.py)."""

import pytest
from pathlib import Path

from simger import models, repositories
from simger.database import SessionLocal
from simger.folha_de_pagamento import GerarRelatorioDeFolhaDePagamento, GerarRelatorioResumido


def _seed_colaboradores(db_session):
    """Insere colaboradores de teste nos três tipos."""
    dominio = db_session.query(models.Dominio).first()
    repositorio = {
        models.TipoColaborador.Padrao: repositories.criar_colaborador(
            db_session, nome="Padrão Um", salario_base=3000.0, tipo=models.TipoColaborador.Padrao, dominio=dominio
        ),
        models.TipoColaborador.Comissionado: repositories.criar_colaborador(
            db_session, nome="Com Um", salario_base=2000.0, tipo=models.TipoColaborador.Comissionado,
            dominio=dominio, percentual_comissao=10.0, valor_de_vendas=5000.0,
        ),
        models.TipoColaborador.Produtividade: repositories.criar_colaborador(
            db_session, nome="Prod Um", salario_base=1500.0, tipo=models.TipoColaborador.Produtividade,
            dominio=dominio, valor_por_unidade_produzida=20.0, quantidade_produzida=50,
        ),
    }
    return repositorio


def test_gerar_relatorio_folha_cria_arquivo(db_session, tmp_path):
    """RF011: gera folha com dados de todos os colaboradores ativos."""
    _seed_colaboradores(db_session)
    db_session.commit()

    GerarRelatorioDeFolhaDePagamento("folha_teste")

    arquivos = list(Path("output").glob("folha_teste.xlsx"))
    assert len(arquivos) == 1


def test_gerar_relatorio_resumido(db_session, tmp_path):
    """RF012: gera resumo com totais por tipo."""
    _seed_colaboradores(db_session)
    db_session.commit()

    GerarRelatorioResumido("resumo_teste")

    arquivos = list(Path("output").glob("resumo_teste.xlsx"))
    assert len(arquivos) == 1


def test_calcular_salario_total_repositorio(db_session):
    """Verifica cálculo via repositories.calcular_salario_total."""
    cols = _seed_colaboradores(db_session)
    db_session.commit()

    padrao = cols[models.TipoColaborador.Padrao]
    assert repositories.calcular_salario_total(padrao) == 3000.0

    com = cols[models.TipoColaborador.Comissionado]
    assert repositories.calcular_salario_total(com) == 2000.0 + (5000.0 * 0.10)

    prod = cols[models.TipoColaborador.Produtividade]
    assert repositories.calcular_salario_total(prod) == 1500.0 + (50 * 20.0)
