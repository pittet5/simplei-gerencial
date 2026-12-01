# 11. MANUAL DO USUÁRIO

## Introdução
O Simplei Gerencial é um sistema de folha de pagamento de linha de comando (CLI) que permite o cadastro, gerenciamento e cálculo de salários de colaboradores de diferentes categorias (Padrão, Comissionado e Produção), além da geração de relatórios individuais e consolidados da folha de pagamento.

## Instalação
1. Instale o Python 3 na sua máquina (versão ≥ 3.10).
2. Clone o repositório e instale as dependências:
   - `pip install -r requirements.txt`
   - `pip install -r requirements-dev.txt` (opcional, para desenvolvimento/testes)
3. Configure o banco de dados PostgreSQL. O sistema utiliza a variável de ambiente `DATABASE_URL` para conexão (padrão: `postgresql+psycopg2://postgres:postgres@localhost:5432/simplei_gerencial`).
4. Execute o sistema: `python -m simger` (a partir da raiz do projeto, com `src/` no PYTHONPATH) ou instale em modo editável: `pip install -e .` e rode `simger`.

## Configuração
Configure as credenciais de acesso ao banco de dados PostgreSQL via variável de ambiente `DATABASE_URL` e defina o domínio de atuação antes de usar o sistema. O primeiro administrador é criado com login `pedro@gmail.com` e senha `batata25` (domínio semente `Pedrolingo`).

## Operação
Acesse o sistema via CLI com usuário e senha. Utilize os menus de navegação (setas para cima/baixo, Enter para confirmar, Esc para sair) para:
- Cadastrar, consultar, alterar e excluir colaboradores (Padrão, Comissionado, Produção)
- Cadastrar, consultar, alterar e excluir usuários de domínio
- Gerar folha de pagamento e resumo consolidado
- Exportar relatórios de colaboradores (CSV)
- Visualizar log de auditoria
- Alterar própria senha
- Excluir domínio (confirmação dupla)

Todas as entradas são feitas via teclado.

## Relatórios
O sistema permite gerar a folha de pagamento completa, emitir o resumo consolidado da folha e exportar relatórios de colaboradores para CSV.

## Solução de Problemas
- Senha incorreta: utilize a função "Alterar Própria Senha" ou solicite redefinição ao administrador.
- Conta bloqueada: aguarde 15 minutos após 5 tentativas falhas ou contate o administrador.
- Erro de conexão com o banco: verifique se o PostgreSQL está em execução e as credenciais em `DATABASE_URL` estão corretas.
- E-mail inválido: informe um endereço de e-mail válido (formato `usuario@dominio.com`).
- Matrícula duplicada: cada colaborador recebe matrícula única gerada automaticamente pelo sistema.
