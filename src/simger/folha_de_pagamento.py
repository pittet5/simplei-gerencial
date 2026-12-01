"""Relatórios de folha de pagamento — dados do PostgreSQL."""

import pandas as pd
from pathlib import Path

from . import models, repositories
from .database import SessionLocal


def _obter_dominio_ativo(db):
    return db.query(models.Dominio).first()


def GerarRelatorioDeFolhaDePagamento(nome_arquivo: str):

    db = SessionLocal()
    try:
        dominio = _obter_dominio_ativo(db)
        if dominio is None:
            print("Nenhum domínio encontrado.")
            return

        colaboradores = (
            db.query(models.Colaborador)
            .filter(models.Colaborador.dominio_id == dominio.id)
            .all()
        )

        dados = {
            "Matrícula": [],
            "Nome": [],
            "Tipo de Colaborador": [],
            "Salário Base": [],
            "Adicionais": [],
            "Salário Total": [],
        }

        for col in colaboradores:
            dados["Matrícula"].append(col.matricula)
            dados["Nome"].append(col.nome)
            dados["Salário Base"].append(col.salario_base)

            if col.tipo == models.TipoColaborador.Comissionado:
                adicional = col.valor_de_vendas * (col.percentual_comissao / 100.0)
                dados["Tipo de Colaborador"].append("Comissionado")
                dados["Adicionais"].append(adicional)
                dados["Salário Total"].append(repositories.calcular_salario_total(col))
            elif col.tipo == models.TipoColaborador.Produtividade:
                adicional = col.valor_por_unidade_produzida * col.quantidade_produzida
                dados["Tipo de Colaborador"].append("Por Produção")
                dados["Adicionais"].append(adicional)
                dados["Salário Total"].append(repositories.calcular_salario_total(col))
            else:
                dados["Tipo de Colaborador"].append("Padrão")
                dados["Adicionais"].append(0.0)
                dados["Salário Total"].append(repositories.calcular_salario_total(col))

        output_dir = Path("output")
        output_dir.mkdir(exist_ok=True)

        df = pd.DataFrame(dados)
        df.to_excel(output_dir / f"{nome_arquivo}.xlsx", index=False)
        print(f"Relatório gerado: {output_dir / f'{nome_arquivo}.xlsx'}")
    finally:
        db.close()


def GerarRelatorioResumido(nome_arquivo: str):

    db = SessionLocal()
    try:
        dominio = _obter_dominio_ativo(db)
        if dominio is None:
            print("Nenhum domínio encontrado.")
            return

        colaboradores = (
            db.query(models.Colaborador)
            .filter(models.Colaborador.dominio_id == dominio.id)
            .all()
        )

        quantidade_colaboradores = len(colaboradores)

        valor_total_da_folha = 0.00
        valor_total_padrao = 0.00
        valor_total_comissionado = 0.00
        valor_total_produtividade = 0.00

        for col in colaboradores:
            salario = repositories.calcular_salario_total(col)
            valor_total_da_folha += salario

            if col.tipo == models.TipoColaborador.Comissionado:
                valor_total_comissionado += salario
            elif col.tipo == models.TipoColaborador.Produtividade:
                valor_total_produtividade += salario
            else:
                valor_total_padrao += salario

        output_dir = Path("output")
        output_dir.mkdir(exist_ok=True)

        df = pd.DataFrame(
            {
                "Quantidade de colaboradores": [quantidade_colaboradores],
                "Valor Total da Folha": [valor_total_da_folha],
                "Valor Total de colaboradores Padrão": [valor_total_padrao],
                "Valor Total de colaboradores Comissionados": [valor_total_comissionado],
                "Valor Total de colaboradores Por Produção": [valor_total_produtividade],
            }
        )
        df.to_excel(output_dir / f"{nome_arquivo}.xlsx", index=False)
        print(f"Resumo gerado: {output_dir / f'{nome_arquivo}.xlsx'}")
    finally:
        db.close()
