"""Testes unitários — domínio de usuários e autenticação (usuarios.py, login.py)."""

import pytest

from simger import usuarios, login


# ---------------- Usuarios (sem banco) ----------------

def test_usuario_rejeita_senha_curta():
    """RN002/RNF006: senha deve ter no mínimo 8 caracteres."""
    with pytest.raises(ValueError, match="mínimo 8 caracteres"):
        usuarios.Usuario("test@email.com", "1234567", [])


def test_usuario_aceita_senha_valida():
    """Usuário com senha ≥ 8 caracteres é criado com sucesso."""
    u = usuarios.Usuario("test@email.com", "senha1234", [])
    assert u.login == "test@email.com"
    assert u.senha != "senha1234"  # senha está hasheada


def test_eh_senha_correta_valida_e_invalida():
    """RNF006: verificação de senha via bcrypt."""
    u = usuarios.Usuario("test@email.com", "senha1234", [])
    assert u.eh_senha_correta("senha1234") is True
    assert u.eh_senha_correta("senha_errada") is False


def test_mudar_senha_valida():
    """UC18: alterar senha com validação de senha atual e nova senha ≥ 8."""
    u = usuarios.Usuario("test@email.com", "senha1234", [])
    assert u.mudar_senha("senha1234", "novasenha1234") is True
    assert u.eh_senha_correta("novasenha1234") is True


def test_mudar_senha_rejeita_atual_errada():
    u = usuarios.Usuario("test@email.com", "senha1234", [])
    assert u.mudar_senha("errada", "novasenha1234") is False


def test_mudar_senha_rejeita_nova_curta():
    u = usuarios.Usuario("test@email.com", "senha1234", [])
    assert u.mudar_senha("senha1234", "curta") is False


def test_administrador_todas_permissoes():
    """Administrador recebe todas as permissões."""
    a = usuarios.Administrador("admin@email.com", "senha1234")
    assert len(a.permissoes) == len(usuarios.Permissao)


# ---------------- Login (com banco) ----------------

def test_criar_administrador_sucesso(db_session):
    """UC01: cadastro de administrador válido."""
    admin = login.criar_novo_administrador("novo@email.com", "senha1234")
    assert admin.login == "novo@email.com"


def test_criar_administrador_email_duplicado(db_session):
    """RF001: rejeita e-mail duplicado."""
    login.criar_novo_administrador("dup@email.com", "senha1234")
    with pytest.raises(login.EmailJaExisteErro):
        login.criar_novo_administrador("dup@email.com", "senha1234")


def test_criar_administrador_email_invalido(db_session):
    """RF001: rejeita formato de e-mail inválido."""
    with pytest.raises(login.EmailNaoEhValidoErro):
        login.criar_novo_administrador("nao-e-um-email", "senha1234")


def test_criar_administrador_senha_curta(db_session):
    """RF001: rejeita senha < 8 caracteres."""
    with pytest.raises(ValueError, match="mínimo 8 caracteres"):
        login.criar_novo_administrador("curto@email.com", "123")


def test_fazer_login_sucesso(db_session, dominio_pedrolingo):
    """UC02: login com credenciais válidas."""
    user = login.fazer_login("pedro@gmail.com", "batata25")
    assert user is not None
    assert user.login == "pedro@gmail.com"


def test_fazer_login_senha_errada(db_session, dominio_pedrolingo):
    """RNF007: rejeita senha incorreta."""
    with pytest.raises(login.SenhaNaoEhValidaErro):
        login.fazer_login("pedro@gmail.com", "senha_errada")


def test_fazer_login_usuario_inexistente(db_session):
    """RNF007: rejeita usuário não cadastrado."""
    with pytest.raises(login.UsuarioNaoExisteErro):
        login.fazer_login("naoexiste@email.com", "senha1234")


def test_criar_dominio_sucesso(db_session):
    """Criação de domínio válida."""
    from simger import repositories
    admin = repositories.criar_administrador(db_session, login="admin@test.com", senha="senha1234", dominio_id=None)
    ok = login.criar_novo_dominio("NovoDominioTest", admin)
    assert ok is True


def test_criar_dominio_duplicado(db_session, dominio_pedrolingo):
    """Rejeita domínio com nome duplicado."""
    from simger import repositories
    admin = repositories.criar_administrador(db_session, login="admin2@test.com", senha="senha1234", dominio_id=None)
    login.criar_novo_dominio("DominioDup", admin)
    assert login.criar_novo_dominio("DominioDup", admin) is False


def test_criar_dominio_nome_curto(db_session, dominio_pedrolingo):
    """Rejeita domínio com ≤ 4 caracteres."""
    from simger import repositories
    admin = repositories.criar_administrador(db_session, login="admin3@test.com", senha="senha1234", dominio_id=None)
    assert login.criar_novo_dominio("abc", admin) is False


def test_criar_usuario_dominio_sucesso(db_session, dominio_pedrolingo):
    """UC03: cadastro de usuário no domínio."""
    from simger import repositories
    dominio = dominio_pedrolingo
    usuario = login.criar_novo_usuario_dominio(
        "pedro@gmail.com", "usuario@test.com", "senha1234", "Pedrolingo"
    )
    assert usuario.login == "usuario@test.com"


def test_criar_usuario_dominio_duplicado(db_session, dominio_pedrolingo):
    """RF002: rejeita e-mail de usuário duplicado."""
    login.criar_novo_usuario_dominio("pedro@gmail.com", "dup@test.com", "senha1234", "Pedrolingo")
    with pytest.raises(login.UsuarioJaExisteErro):
        login.criar_novo_usuario_dominio("pedro@gmail.com", "dup@test.com", "senha1234", "Pedrolingo")


def test_criar_usuario_espelho_inexistente(db_session, dominio_pedrolingo):
    """UC03: rejeita usuário espelho que não existe."""
    with pytest.raises(login.UsuarioNaoExisteErro):
        login.criar_novo_usuario_dominio("inexistente@test.com", "novo@test.com", "senha1234", "Pedrolingo")


def test_login_existe_apos_cadastro(db_session, dominio_pedrolingo):
    """login_existe retorna True após cadastro."""
    assert usuarios.login_existe("pedro@gmail.com") is True
    assert usuarios.login_existe("naoexiste@test.com") is False


def test_possui_permissao_administrador(db_session, dominio_pedrolingo):
    """RNF008: administrador possui todas as permissões."""
    from simger import repositories
    admin_orm = repositories.buscar_administrador_por_login(db_session, "pedro@gmail.com")
    admin = usuarios.Administrador.from_orm(admin_orm)
    assert usuarios.possui_permissao(admin, usuarios.Permissao.EXCLUIR_DOMINIO) is True
    assert usuarios.possui_permissao(admin, usuarios.Permissao.CADASTRAR_COLABORADORES) is True
