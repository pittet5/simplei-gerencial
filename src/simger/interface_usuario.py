import sys
from pathlib import Path

from . import login
from .cli import CLI
from .folha_de_pagamento import GerarRelatorioDeFolhaDePagamento, GerarRelatorioResumido
from .usuarios import Usuario, Administrador, Permissao, possui_permissao, tipo_permissao
from .colaboradores import Colaborador, ColaboradorComissionado, ColaboradorPorProducao, TipoColaborador, cadastrar_colaborador, mostrar_colaborador, encontrar_colaborador, alterar_colaborador, excluir_colaborador

def main():

    cli_login = CLI()

    while True:

        opcao_login_ou_cadastro = cli_login.menu("Bem Vindo ao Sistema de Folha de Pagamento!", ["Login", "Cadastrar"])

        if opcao_login_ou_cadastro == '':
            sys.exit(0)

        if opcao_login_ou_cadastro == "Login":

            usuario_sistema = None

            while usuario_sistema is None:

                cli_login.escreva("Preencha seu usuário e senha.")

                usuario_preenchido = cli_login.preencher_campo("Usuário")
                senha_preenchida = cli_login.preencher_campo("Senha", True)

                try:
                    usuario_sistema = login.fazer_login(usuario_preenchido, senha_preenchida)
                except (login.UsuarioNaoExisteErro, login.SenhaNaoEhValidaErro) as e:
                    tentar_novamente = cli_login.instrucoes([str(e)])
                    if tentar_novamente == False:
                        break
                    continue

            if usuario_sistema is None:
                continue

            if isinstance(usuario_sistema, Administrador):
                login_administrador(usuario_sistema)

            else:
                login_usuario(usuario_sistema)

        if opcao_login_ou_cadastro == "Cadastrar":

            novo_usuario = None

            while novo_usuario is None:

                cli_login.escreva("Escolha seu usuário e senha.")

                usuario_preenchido = cli_login.preencher_campo("Usuário")
                senha_preenchida = cli_login.preencher_campo("Senha", True)
                senha_repetida = cli_login.preencher_campo("Repita a Senha", True)

                if senha_preenchida != senha_repetida:
                    tentar_novamente = cli_login.instrucoes(["Senhas não coincidem."])
                    if tentar_novamente == False:
                        break
                    else:
                        continue

                try:
                    novo_usuario = login.criar_novo_administrador(usuario_preenchido, senha_preenchida)
                except (login.EmailJaExisteErro, login.EmailNaoEhValidoErro, ValueError) as e:
                    tentar_novamente = cli_login.instrucoes([str(e)])
                    if tentar_novamente == False:
                        break
                    continue

            if novo_usuario is None:
                continue

            cli_login.instrucoes(["Usuário cadastrado com sucesso!", "Prosseguindo para a criação de domínio."])

            dominio_criado = False

            while not dominio_criado:

                cli_login.escreva("Preencha o nome do seu domínio.")

                nome_dominio = cli_login.preencher_campo("Domínio")

                try:
                    dominio_criado = login.criar_novo_dominio(nome_dominio, novo_usuario)
                except Exception:
                    dominio_criado = False

                if dominio_criado:
                    break

                cli_login.instrucoes(["Já existe domínio com este nome ou o nome é inválido."])

def login_administrador(admin:Administrador) -> Administrador:

    cli_sistema = CLI()

    nome_dominio = login.dominio_do_administrador(admin)

    cli_sistema.instrucoes([f"Bem Vindo ao Sistema de {nome_dominio}"])

    while True:

        opcao_usuario = cli_sistema.menu(f"Sistema de {nome_dominio}", ["Relatórios", "Colaboradores", "Usuários", "Opções de Domínio", "Sair"])

        match opcao_usuario:

            case 'Relatórios':
                tela_relatorios(admin)

            case 'Colaboradores':
                tela_colaboradores(admin)

            case 'Usuários':
                tela_usuarios(admin)

            case 'Opções de Domínio':
                tela_dominio(admin)

            case 'Sair':
                return admin

def login_usuario(usuario:Usuario) -> Usuario:

    cli_sistema = CLI()

    nome_dominio = login.dominio_do_usuario(usuario)

    cli_sistema.instrucoes([f"Bem Vindo ao Sistema de {nome_dominio}"])

    while True:

        lista_opcoes_usuario = ["Relatórios"]

        for perm in range(1, 5):
            if possui_permissao(usuario, Permissao(perm)):
                lista_opcoes_usuario.append("Colaboradores")
                break

        for perm in range(5, 9):
            if possui_permissao(usuario, Permissao(perm)):
                lista_opcoes_usuario.append("Usuários")
                break
        
        for perm in range(9, 11):
            if possui_permissao(usuario, Permissao(perm)):
                lista_opcoes_usuario.append("Opções de Domínio")
                break

        lista_opcoes_usuario.append("Sair")
        
        opcao_escolhida = cli_sistema.menu(f"Sistema {nome_dominio}", lista_opcoes_usuario)

        match opcao_escolhida:

            case 'Relatórios':
                tela_relatorios(usuario)

            case 'Colaboradores':
                tela_colaboradores(usuario)

            case 'Usuários':
                tela_usuarios(usuario)

            case 'Opções de Domínio':
                tela_dominio(usuario)

            case 'Sair':
                return usuario

def tela_relatorios(usuario:Usuario) -> None:

    cli_relatorio = CLI()

    opcao_relatorio = cli_relatorio.menu("Selecione a opção de relatório.", ["Relatório Completo", "Relatório Resumido", "Sair"])

    match opcao_relatorio:

        case 'Relatório Completo':

            nome_arquivo = cli_relatorio.preencher_campo("Nome do arquivo")

            GerarRelatorioDeFolhaDePagamento(nome_arquivo)

        case 'Relatório Resumido':

            nome_arquivo = cli_relatorio.preencher_campo("Nome do arquivo")

            GerarRelatorioResumido(nome_arquivo)

def tela_colaboradores(usuario:Usuario) -> None:

    cli_colaboradores = CLI()

    lista_opcoes = []

    for perm in Permissao:
        if possui_permissao(usuario, perm):
            match perm:
                case Permissao.CADASTRAR_COLABORADORES:
                    lista_opcoes.append("Cadastrar Novo Colaborador")
                case Permissao.LER_COLABORADORES:
                    lista_opcoes.append("Procurar Colaborador")
                case Permissao.ALTERAR_COLABORADORES:
                    lista_opcoes.append("Alterar Colaborador")
                case Permissao.EXCLUIR_COLABORADORES:
                    lista_opcoes.append("Excluir Colaborador")
                case Permissao.LER_COLABORADORES:
                    lista_opcoes.append("Exportar Relatório de Colaboradores")

    lista_opcoes.append("Sair")

    while True:

        opcao_escolhida = cli_colaboradores.menu("Gerenciar colaboradores.", lista_opcoes)

        match opcao_escolhida:

            case 'Cadastrar Novo Colaborador':
                tela_cadastro_colaborador(usuario)

            case 'Procurar Colaborador':
                tela_procura_colaborador(usuario)

            case 'Alterar Colaborador':
                tela_procura_colaborador(usuario, modo_alteracao=True)

            case 'Excluir Colaborador':
                tela_procura_colaborador(usuario, modo_exclusao=True)

            case 'Exportar Relatório de Colaboradores':
                tela_exportar_colaboradores(usuario)

            case 'Sair':
                break

def tela_cadastro_colaborador(usuario:Usuario) -> None:

    cli_cadastro = CLI()

    while True:

        cli_cadastro.escreva("Preencha os dados do novo colaborador.")

        nome_colaborador = cli_cadastro.preencher_campo("Nome do Colaborador")

        cli_cadastro.escreva(f"Nome do Colaborador: {nome_colaborador}")

        salario_colaborador_str = cli_cadastro.preencher_campo("Salário do Colaborador")

        try:
            salario_colaborador = float(salario_colaborador_str)
        except ValueError:
            cli_cadastro.instrucoes(["Salário inválido. Tente novamente."])
            continue

        cli_cadastro.escreva(f"Nome: {nome_colaborador}\nSalário: {salario_colaborador}")

        tipo_colaborador = cli_cadastro.menu("Qual será o tipo do novo colaborador?", ["Padrão", "Comissionado", "Por Produção", "Sair"])

        if tipo_colaborador == "Sair":
            return

        match tipo_colaborador:
            case "Padrão":
                sucesso = cadastrar_colaborador(nome_colaborador, salario_colaborador, TipoColaborador.Padrao)

            case "Comissionado":
                cli_cadastro.escreva(f"Nome: {nome_colaborador}\nSalário: {salario_colaborador}\nTipo: Comissionado")
                adicional_colaborador_str = cli_cadastro.preencher_campo("Percentual de Comissão (%)")
                try:
                    adicional_colaborador = float(adicional_colaborador_str)
                except ValueError:
                    cli_cadastro.instrucoes(["Valor de comissão inválido."])
                    continue
                sucesso = cadastrar_colaborador(nome_colaborador, salario_colaborador, TipoColaborador.Comissionado, adicional_colaborador)

            case "Por Produção":
                cli_cadastro.escreva(f"Nome: {nome_colaborador}\nSalário: {salario_colaborador}\nTipo: Por Produção")
                adicional_colaborador_str = cli_cadastro.preencher_campo("Valor por Unidade Produzida")
                try:
                    adicional_colaborador = float(adicional_colaborador_str)
                except ValueError:
                    cli_cadastro.instrucoes(["Valor por unidade inválido."])
                    continue
                quantidade_str = cli_cadastro.preencher_campo("Quantidade Produzida")
                try:
                    quantidade_colaborador = float(quantidade_str)
                except ValueError:
                    cli_cadastro.instrucoes(["Quantidade inválida."])
                    continue
                sucesso = cadastrar_colaborador(nome_colaborador, salario_colaborador, TipoColaborador.Produtividade, adicional_colaborador)

            case _:
                cli_cadastro.instrucoes(["Tipo inválido."])
                continue

        if sucesso:
            cli_cadastro.instrucoes(["Colaborador cadastrado com sucesso!"])
            return
        else:
            cli_cadastro.instrucoes(["Falha ao cadastrar colaborador. Verifique os dados."])

def tela_procura_colaborador(usuario:Usuario, modo_alteracao:bool=False, modo_exclusao:bool=False) -> None:

    cli_procura = CLI()

    while True:

        opcao_busca = cli_procura.menu("", ["Procurar pelo Nome", "Procurar pela Matrícula", "Sair"])

        if opcao_busca == 'Sair':
            break

        if opcao_busca == 'Procurar pelo Nome':

            nome_colaborador = cli_procura.preencher_campo("Nome")

            possiveis_colaboradores = encontrar_colaborador(-1, nome_colaborador)

            if not possiveis_colaboradores:
                cli_procura.instrucoes(["Nenhum colaborador encontrado."])
                continue

            opcoes_menu = ["Sair"] + [f"{col.matricula} - {col.nome}" for col in possiveis_colaboradores]

            colaborador_selecionado = cli_procura.menu("Selecione o colaborador.", opcoes_menu)

            if colaborador_selecionado == 'Sair':
                continue

            # extrair matrícula da opção selecionada
            try:
                matricula_selecionada = int(colaborador_selecionado.split(' - ')[0])
            except (ValueError, IndexError):
                continue

            if modo_exclusao:
                confirmar = cli_procura.menu(f"Excluir colaborador matrícula {matricula_selecionada}?", ["Sim", "Não"])
                if confirmar == "Sim":
                    if excluir_colaborador(matricula_selecionada):
                        cli_procura.instrucoes(["Colaborador excluído."])
                    else:
                        cli_procura.instrucoes(["Falha ao excluir."])
                continue

            tela_alteracao_colaborador(usuario, matricula_selecionada, modo_alteracao=modo_alteracao)

        elif opcao_busca == 'Procurar pela Matrícula':

            matricula_str = cli_procura.preencher_campo("Matrícula")

            try:
                matricula = int(matricula_str)
            except ValueError:
                cli_procura.instrucoes(["Matrícula inválida."])
                continue

            possiveis_colaboradores = encontrar_colaborador(matricula, "")

            if not possiveis_colaboradores:
                cli_procura.instrucoes(["Nenhum colaborador encontrado."])
                continue

            col = possiveis_colaboradores[0]

            if modo_exclusao:
                confirmar = cli_procura.menu(f"Excluir colaborador matrícula {col.matricula}?", ["Sim", "Não"])
                if confirmar == "Sim":
                    if excluir_colaborador(col.matricula):
                        cli_procura.instrucoes(["Colaborador excluído."])
                    else:
                        cli_procura.instrucoes(["Falha ao excluir."])
                continue

            tela_alteracao_colaborador(usuario, col.matricula, modo_alteracao=modo_alteracao)

def tela_alteracao_colaborador(usuario:Usuario, matricula:int, modo_alteracao:bool=True) -> None:

    cli_alteracao = CLI()

    from .database import SessionLocal
    from . import models
    db = SessionLocal()
    orm_col = db.query(models.Colaborador).filter(models.Colaborador.matricula == matricula).first()
    db.close()

    if orm_col is None:
        cli_alteracao.instrucoes(["Colaborador não encontrado."])
        return

    from .colaboradores import _orm_para_dominio
    col = _orm_para_dominio(orm_col)

    cli_alteracao.escreva(f"Colaborador: {col.nome} | Matrícula: {col.matricula} | Tipo: {col.__class__.__name__} | Salário: {col.calcular_salario_total()}")

    if not modo_alteracao:
        return

    lista_opcoes = []

    for perm in Permissao:
        if possui_permissao(usuario, perm):
            match perm:
                case Permissao.ALTERAR_COLABORADORES:
                    lista_opcoes.append("Alterar dados do Colaborador")
                case Permissao.EXCLUIR_COLABORADORES:
                    lista_opcoes.append("Excluir Colaborador")

    lista_opcoes.append("Sair")

    opcao_selecionada = cli_alteracao.menu("Selecione a opção.", lista_opcoes)

    match opcao_selecionada:
        case 'Alterar dados do Colaborador':

            cli_alteracao.escreva(f"Nome atual: {col.nome}")
            novo_nome_col = cli_alteracao.preencher_campo("Novo nome")

            cli_alteracao.escreva(f"Salário atual: {col.salario_base}")
            novo_salario_str = cli_alteracao.preencher_campo("Novo salário")

            try:
                novo_salario_col = float(novo_salario_str)
            except ValueError:
                cli_alteracao.instrucoes(["Salário inválido."])
                return

            novo_tipo_col = cli_alteracao.menu("Novo tipo?", ["Padrão", "Comissionado", "Por Produção", "Manter"])

            tipo_enum = col.__class__
            if novo_tipo_col == "Padrão":
                tipo_enum = TipoColaborador.Padrao
            elif novo_tipo_col == "Comissionado":
                tipo_enum = TipoColaborador.Comissionado
            elif novo_tipo_col == "Por Produção":
                tipo_enum = TipoColaborador.Produtividade

            sucesso = alterar_colaborador(
                matricula,
                novo_nome=novo_nome_col if novo_nome_col else "",
                novo_salario=novo_salario_col,
                novo_tipo=tipo_enum,
            )

            if sucesso:
                cli_alteracao.instrucoes(["Colaborador alterado com sucesso!"])
            else:
                cli_alteracao.instrucoes(["Falha ao alterar colaborador."])

        case 'Excluir Colaborador':
            confirmar = cli_alteracao.menu("Confirma exclusão?", ["Sim", "Não"])
            if confirmar == "Sim":
                if excluir_colaborador(matricula):
                    cli_alteracao.instrucoes(["Colaborador excluído."])
                else:
                    cli_alteracao.instrucoes(["Falha ao excluir."])

def tela_usuarios(usuario:Usuario) -> None:

    cli_usuarios = CLI()

    lista_opcoes = []

    for perm in Permissao:
        if possui_permissao(usuario, perm):
            match perm:
                case Permissao.CRIAR_USUARIOS:
                    lista_opcoes.append("Cadastrar Novo Usuario")
                case Permissao.LER_USUARIOS:
                    lista_opcoes.append("Procurar Usuario")
                case Permissao.ALTERAR_USUARIOS:
                    lista_opcoes.append("Alterar Usuario")
                case Permissao.EXCLUIR_USUARIOS:
                    lista_opcoes.append("Excluir Usuario")

    lista_opcoes.append("Sair")

    while True:

        opcao_escolhida = cli_usuarios.menu("Gerenciar usuários.", lista_opcoes)

        match opcao_escolhida:

            case 'Cadastrar Novo Usuario':
                tela_cadastro_usuario(usuario)

            case 'Sair':
                break

def tela_cadastro_usuario(usuario:Usuario) -> None:

    cli_cadastro = CLI()

    while True:

        cli_cadastro.escreva("Cadastre o novo usuário.")

        usuario_preenchido = cli_cadastro.preencher_campo("Usuário")
        senha_preenchida = cli_cadastro.preencher_campo("Senha", True)
        espelho_preenchido = cli_cadastro.preencher_campo("Usuário Espelho")

        if isinstance(usuario, Administrador):
            dominio_nome = login.dominio_do_administrador(usuario)
        else:
            dominio_nome = login.dominio_do_usuario(usuario)

        try:
            login.criar_novo_usuario_dominio(
                espelho_preenchido, usuario_preenchido, senha_preenchida, dominio_nome
            )
            cli_cadastro.instrucoes(["Usuário cadastrado com sucesso!"])
            return
        except login.UsuarioJaExisteErro:
            tentar_novamente = cli_cadastro.instrucoes(["Usuário já está cadastrado no sistema."])
            if tentar_novamente == False:
                return
        except login.UsuarioNaoExisteErro:
            tentar_novamente = cli_cadastro.instrucoes(["Usuário espelho não existe no sistema."])
            if tentar_novamente == False:
                return
        except login.DominioNaoExisteErro:
            tentar_novamente = cli_cadastro.instrucoes(["Erro de domínio."])
            if tentar_novamente == False:
                return

def tela_exportar_colaboradores(usuario:Usuario) -> None:

    cli = CLI()

    formato = cli.menu("Escolha o formato de exportação.", ["CSV", "PDF", "Sair"])

    if formato == "Sair":
        return

    nome_arquivo = cli.preencher_campo("Nome do arquivo (sem extensão)")

    from . import models
    from .database import SessionLocal

    db = SessionLocal()
    try:
        from . import repositories
        dominio = db.query(models.Dominio).first()
        if dominio is None:
            cli.instrucoes(["Nenhum domínio encontrado."])
            return

        colaboradores = (
            db.query(models.Colaborador)
            .filter(models.Colaborador.dominio_id == dominio.id)
            .all()
        )

        linhas = ["Matrícula,Nome,Tipo,Salário Base,Salário Total"]
        for col in colaboradores:
            salario = repositories.calcular_salario_total(col)
            tipo = col.tipo.value if col.tipo else "Padrão"
            linhas.append(f"{col.matricula},{col.nome},{tipo},{col.salario_base},{salario}")

        caminho = Path(f"{nome_arquivo}.csv")
        caminho.write_text("\n".join(linhas), encoding="utf-8")
        cli.instrucoes([f"Exportado para {caminho.resolve()}"])
    finally:
        db.close()

def tela_dominio(usuario:Usuario) -> None:

    cli_dominio = CLI()

    if isinstance(usuario, Administrador):
        nome_dominio = login.dominio_do_administrador(usuario)
    else:
        nome_dominio = login.dominio_do_usuario(usuario)

    while True:

        opcao = cli_dominio.menu(f"Domínio: {nome_dominio}", ["Excluir Domínio", "Alterar Própria Senha", "Visualizar Auditoria", "Sair"])

        match opcao:

            case 'Excluir Domínio':
                tela_excluir_dominio(usuario, nome_dominio)

            case 'Alterar Própria Senha':
                tela_alterar_senha(usuario)

            case 'Visualizar Auditoria':
                tela_auditoria(usuario)

            case 'Sair':
                return

def tela_excluir_dominio(usuario:Usuario, nome_dominio:str) -> None:

    cli = CLI()

    confirma1 = cli.menu(f"EXCLUIR DOMÍNIO '{nome_dominio}'? Esta ação é IRREVERSÍVEL.", ["Sim", "Não"])

    if confirma1 != "Sim":
        return

    confirma2 = cli.menu("CONFIRME A EXCLUSÃO DO DOMÍNIO.", ["Sim, excluir", "Não"])

    if confirma2 != "Sim, excluir":
        return

    from . import repositories
    from .database import SessionLocal

    db = SessionLocal()
    try:
        from . import models
        dominio = db.query(models.Dominio).filter(models.Dominio.nome == nome_dominio).first()
        if dominio is None:
            cli.instrucoes(["Domínio não encontrado."])
            return

        # excluir colaboradores, usuários, administrador
        for col in list(dominio.colaboradores):
            db.delete(col)
        for usr in list(dominio.usuarios):
            db.delete(usr)
        if dominio.administrador:
            db.delete(dominio.administrador)
        db.delete(dominio)
        db.commit()
        cli.instrucoes(["Domínio excluído com sucesso."])
    except Exception as e:
        cli.instrucoes([f"Falha ao excluir domínio: {e}"])
    finally:
        db.close()

def tela_alterar_senha(usuario:Usuario) -> None:

    cli = CLI()

    cli.escreva("Alterar senha")

    senha_atual = cli.preencher_campo("Senha atual", True)
    nova_senha = cli.preencher_campo("Nova senha", True)
    confirma_senha = cli.preencher_campo("Confirme a nova senha", True)

    if nova_senha != confirma_senha:
        cli.instrucoes(["Senhas não coincidem."])
        return

    if usuario.mudar_senha(senha_atual, nova_senha):
        cli.instrucoes(["Senha alterada com sucesso!"])
    else:
        cli.instrucoes(["Senha atual incorreta ou nova senha inválida (mín. 8 caracteres)."])

def tela_auditoria(usuario:Usuario) -> None:

    from . import models
    from .database import SessionLocal

    db = SessionLocal()
    try:
        logs = db.query(models.LogAuditoria).order_by(models.LogAuditoria.timestamp.desc()).limit(20).all()

        linhas = []
        for log in logs:
            linhas.append(f"{log.timestamp} | {log.usuario} | {log.acao} | {log.entidade_afetada}")

        if not linhas:
            linhas = ["Nenhum registro de auditoria."]

    finally:
        db.close()

    cli_auditoria = CLI()
    cli_auditoria.instrucoes(linhas + ["Pressione 'Esc' para sair"])
