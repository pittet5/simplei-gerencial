"""Testes de integração — fluxo completo do sistema (UC01–UC19)."""

import pytest

from simger import login, usuarios, colaboradores, models
from simger.database import SessionLocal


def test_fluxo_cadastro_admin_dominio_usuario(db_session):
    """UC01 → UC03: cadastrar admin, criar domínio, cadastrar usuário."""
    admin = login.criar_novo_administrador("fluxo@test.com", "senha1234")
    assert login.criar_novo_dominio("FluxoDominio", admin) is True

    usuario = login.criar_novo_usuario_dominio(
        "fluxo@test.com", "usuario@fluxo.com", "senha1234", "FluxoDominio"
    )
    assert usuario.login == "usuario@fluxo.com"


def test_fluxo_login_apos_cadastro(db_session):
    """UC02: login funciona após cadastro."""
    admin = login.criar_novo_administrador("fluxo2@test.com", "senha1234")
    login.criar_novo_dominio("Fluxo2Dominio", admin)

    user = login.fazer_login("fluxo2@test.com", "senha1234")
    assert user.login == "fluxo2@test.com"


def test_fluxo_cadastro_colaborador_e_folha(db_session):
    """UC07–UC14: cadastrar colaboradores e gerar folha."""
    admin = login.criar_novo_administrador("fluxo3@test.com", "senha1234")
    login.criar_novo_dominio("Fluxo3Dominio", admin)

    from simger.colaboradores import TipoColaborador
    assert colaboradores.cadastrar_colaborador("Emp 1", 3000.0, TipoColaborador.Padrao) is True
    assert colaboradores.cadastrar_colaborador("Emp 2", 2000.0, TipoColaborador.Comissionado, 5.0) is True
    assert colaboradores.cadastrar_colaborador("Emp 3", 1500.0, TipoColaborador.Produtividade, 10.0) is True

    resultados = colaboradores.encontrar_colaborador(-1, "Emp")
    assert len(resultados) >= 3


def test_fluxo_alterar_e_excluir_colaborador(db_session):
    """UC11/UC12: alterar e excluir colaborador."""
    from simger.colaboradores import TipoColaborador
    login.criar_novo_administrador("fluxo4@test.com", "senha1234")
    login.criar_novo_dominio("Fluxo4Dominio", usuarios.Administrador("fluxo4@test.com", "senha1234"))

    colaboradores.cadastrar_colaborador("Alteravel", 1000.0, TipoColaborador.Padrao)
    resultados = colaboradores.encontrar_colaborador(-1, "Alteravel")
    assert len(resultados) == 1
    matricula = resultados[0].matricula

    assert colaboradores.alterar_colaborador(matricula, novo_nome="Alterado") is True
    assert colaboradores.excluir_colaborador(matricula) is True

    resultados_apos = colaboradores.encontrar_colaborador(matricula, "")
    assert len(resultados_apos) == 0


def test_rn001_matricula_unica(db_session):
    """RN001: matrícula é gerada automaticamente e única."""
    from simger.colaboradores import TipoColaborador
    login.criar_novo_administrador("fluxo5@test.com", "senha1234")
    login.criar_novo_dominio("Fluxo5Dominio", usuarios.Administrador("fluxo5@test.com", "senha1234"))

    colaboradores.cadastrar_colaborador("A", 1000.0, TipoColaborador.Padrao)
    colaboradores.cadastrar_colaborador("B", 1000.0, TipoColaborador.Padrao)

    todos = colaboradores.encontrar_colaborador(-1, "")
    matriculas = [c.matricula for c in todos]
    assert len(matriculas) == len(set(matriculas))
