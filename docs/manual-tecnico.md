# 12. MANUAL TÉCNICO

## Arquitetura
O sistema é um CLI de folha de pagamento com interface de linha de comando, camada de negócio em Python e persistência em banco de dados PostgreSQL via SQLAlchemy (ORM). A navegação é feita por teclado (setas, Enter, Esc) através da classe `CLI`.

## Modelo de Dados
O modelo de dados contempla as seguintes entidades (tabelas PostgreSQL):
- `dominios`: domínio de atuação (nome, data de criação)
- `administradores`: administrador de domínio (login, senha hash bcrypt, vínculo ao domínio)
- `usuarios`: usuários de domínio (login, senha hash bcrypt, permissões serializadas em JSON, vínculo ao domínio)
- `colaboradores`: colaboradores (matrícula única, nome, salário base, tipo Padrão/Comissionado/Produção, campos específicos por tipo, vínculo ao domínio)
- `auditoria`: log de ações (usuário, ação, timestamp, entidade afetada, valores antes/depois)

## Estrutura do Projeto
```
src/simger/
  __main__.py      - ponto de entrada; inicializa banco e inicia CLI
  __init__.py      - versão do pacote
  cli.py           - interface de linha de comando (menus, cursor)
  database.py      - engine SQLAlchemy, sessão, URL PostgreSQL
  models.py        - modelos ORM (Dominio, Administrador, Usuario, Colaborador, LogAuditoria)
  repositories.py  - camada de acesso a dados (CRUD, auditoria, cálculo de salário)
  conexao_banco_dados.py - inicialização do esquema e seed do domínio Pedrolingo
  usuarios.py      - domínio de usuários/autenticação (bcrypt, custo 12)
  login.py         - fluxos de login, cadastro admin/usuário, domínios
  colaboradores.py - domínio de colaboradores e cálculo de salário
  folha_de_pagamento.py - geração de relatórios de folha e resumo (Excel)
  interface_usuario.py - telas do sistema (19 casos de uso via CLI)
```

## Build
O pacote é distribuído via setuptools. Instale em modo de desenvolvimento:
`pip install -e .`
ou diretamente:
`pip install -r requirements.txt`

## Deploy
O sistema roda localmente. Para uso em servidor dedicado, configure o banco PostgreSQL e defina a variável de ambiente `DATABASE_URL`. Rode `python -m simger` a partir da raiz com `src/` no `PYTHONPATH`.

## Manutenção
A manutenção é feita sobre o código-fonte Python, com versionamento via Git e revisões técnicas antes de cada release. Os testes automatizados estão em `tests/` (pytest) e rodam em CI (GitHub Actions) nas versões Python 3.10, 3.11 e 3.12.
