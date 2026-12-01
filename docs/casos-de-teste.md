# 8. CASOS DE TESTE

## 8.1 UC01 – Cadastrar Administrador (RF001)

|Código|Requisito|Objetivo|Passo|Ação|
|---|---|---|---|---|
|CT001|RF001|Cadastrar administrador com sucesso|1|Informe e-mail válido e senha ≥ 8 caracteres|
|CT001|RF001|Cadastrar administrador com sucesso|2|Sistema valida formato de e-mail, unicidade e força da senha|
|CT001|RF001|Cadastrar administrador com sucesso|3|Sistema criptografa senha com bcrypt (custo ≥ 12)|
|CT001|RF001|Cadastrar administrador com sucesso|4|Confirmação de cadastro exibida|
|CT002|RF001|Rejeitar e-mail duplicado|1|Informe e-mail já cadastrado no sistema|
|CT002|RF001|Rejeitar e-mail duplicado|2|Sistema exibe erro "E-mail já cadastrado"|
|CT003|RF001|Rejeitar formato de e-mail inválido|1|Informe e-mail sem "@" ou domínio|
|CT003|RF001|Rejeitar formato de e-mail inválido|2|Sistema exibe erro "Formato de e-mail inválido"|
|CT004|RF001|Rejeitar senha com menos de 8 caracteres|1|Informe senha com 1 a 7 caracteres|
|CT004|RF001|Rejeitar senha com menos de 8 caracteres|2|Sistema exibe erro "Senha deve ter no mínimo 8 caracteres"|

## 8.2 UC02 – Login no Sistema (RNF007, RNF008)

|Código|Requisito|Objetivo|Passo|Ação|
|---|---|---|---|---|
|CT005|RNF007|Login com credenciais válidas|1|Informe e-mail e senha corretos|
|CT005|RNF007|Login com credenciais válidas|2|Sistema valida hash bcrypt e cria sessão de 30 min|
|CT006|RNF007|Rejeitar credenciais inválidas|1|Informe senha incorreta|
|CT006|RNF007|Rejeitar credenciais inválidas|2|Sistema exibe erro "E-mail ou senha incorretos"|
|CT007|RNF007|Bloquear conta após 5 tentativas falhas|1|Tente login com senha errada 5 vezes|
|CT007|RNF007|Bloquear conta após 5 tentativas falhas|2|Conta bloqueada por 15 minutos|
|CT008|RNF008|Usuário comum não acessa funções de admin|1|Faça login como usuário comum|
|CT008|RNF008|Usuário comum não acessa funções de admin|2|Tente acessar menu "Opções de Domínio" → retorna 403/erro de permissão|

## 8.3 UC03 – Cadastrar Usuário (RF002)

|Código|Requisito|Objetivo|Passo|Ação|
|---|---|---|---|---|
|CT009|RF002|Cadastrar usuário no domínio|1|Administrador informa nome, e-mail e senha do novo usuário|
|CT009|RF002|Cadastrar usuário no domínio|2|Sistema valida unicidade de e-mail, formato e força da senha|
|CT009|RF002|Cadastrar usuário no domínio|3|Usuário aparece na lista de usuários do domínio|
|CT010|RF002|Rejeitar e-mail duplicado no domínio|1|Informe e-mail já existente no domínio|
|CT010|RF002|Rejeitar e-mail duplicado no domínio|2|Sistema exibe "E-mail já cadastrado neste domínio"|

## 8.4 UC04 – Consultar Usuários (RF003)

|Código|Requisito|Objetivo|Passo|Ação|
|---|---|---|---|---|
|CT011|RF003|Listar usuários paginados|1|Acesse menu "Usuários" > "Consultar"|
|CT011|RF003|Listar usuários paginados|2|Sistema exibe lista com 20 por página (nome, e-mail, data, status)|
|CT012|RF003|Buscar usuário por nome/e-mail|1|Informe termo de busca|
|CT012|RF003|Buscar usuário por nome/e-mail|2|Sistema exibe resultados correspondentes ou "Nenhum usuário encontrado"|

## 8.5 UC05 – Alterar Usuário (RF004)

|Código|Requisito|Objetivo|Passo|Ação|
|---|---|---|---|---|
|CT013|RF004|Alterar dados do usuário|1|Selecione usuário e clique em "Editar"|
|CT013|RF004|Alterar dados do usuário|2|Altere nome, e-mail e/ou status|
|CT013|RF004|Alterar dados do usuário|3|Sistema valida unicidade de e-mail se alterado e registra log de auditoria|
|CT014|RF004|Rejeitar novo e-mail duplicado|1|Informe e-mail já usado por outro usuário|
|CT014|RF004|Rejeitar novo e-mail duplicado|2|Sistema exibe "E-mail já cadastrado neste domínio"|

## 8.6 UC06 – Excluir Usuário (RF004)

|Código|Requisito|Objetivo|Passo|Ação|
|---|---|---|---|---|
|CT015|RF004|Excluir usuário com confirmação|1|Selecione usuário e clique em "Excluir"|
|CT015|RF004|Excluir usuário com confirmação|2|Confirme exclusão no dialog|
|CT015|RF004|Excluir usuário com confirmação|3|Usuário removido e não aparece mais nas consultas|

## 8.7 UC07 – Cadastrar Colaborador Padrão (RF005, RF006)

|Código|Requisito|Objetivo|Passo|Ação|
|---|---|---|---|---|
|CT016|RF005,RF006|Cadastrar colaborador Padrão|1|Informe matrícula única, nome, salário base, tipo "Padrão"|
|CT016|RF005,RF006|Cadastrar colaborador Padrão|2|Sistema valida matrícula única, nome obrigatório, salário não negativo|
|CT016|RF005,RF006|Cadastrar colaborador Padrão|3|Salário final = salário base; não permite vendas/comissão/produção|
|CT017|RN001|Rejeitar matrícula duplicada|1|Informe matrícula já existente|
|CT017|RN001|Rejeitar matrícula duplicada|2|Sistema exibe "Matrícula já cadastrada"|
|CT018|RN002|Rejeitar nome vazio|1|Deixe campo nome em branco|
|CT018|RN002|Rejeitar nome vazio|2|Sistema exibe "Nome é obrigatório"|
|CT019|RN003|Rejeitar salário negativo|1|Informe salário base < 0|
|CT019|RN003|Rejeitar salário negativo|2|Sistema exibe "Salário base não pode ser negativo"|

## 8.8 UC08 – Cadastrar Colaborador Comissionado (RF005, RF007)

|Código|Requisito|Objetivo|Passo|Ação|
|---|---|---|---|---|
|CT020|RF005,RF007|Cadastrar colaborador Comissionado|1|Informe matrícula, nome, salário base, valor vendas, percentual comissão|
|CT020|RF005,RF007|Cadastrar colaborador Comissionado|2|Sistema valida vendas não negativo e comissão não negativo|
|CT020|RF005,RF007|Cadastrar colaborador Comissionado|3|Salário final = base + (vendas × comissão%)|
|CT021|RN004|Rejeitar vendas negativas|1|Informe valor de vendas < 0|
|CT021|RN004|Rejeitar vendas negativas|2|Sistema exibe "Valor de vendas não pode ser negativo"|
|CT022|RN005|Rejeitar comissão negativa|1|Informe percentual de comissão < 0|
|CT022|RN005|Rejeitar comissão negativa|2|Sistema exibe "Percentual de comissão não pode ser negativo"|

## 8.9 UC09 – Cadastrar Colaborador por Produção (RF005, RF008)

|Código|Requisito|Objetivo|Passo|Ação|
|---|---|---|---|---|
|CT023|RF005,RF008|Cadastrar colaborador Produção|1|Informe matrícula, nome, salário base, qtd produzida, valor por unidade|
|CT023|RF005,RF008|Cadastrar colaborador Produção|2|Sistema valida produção não negativa e valor unidade não negativo|
|CT023|RF005,RF008|Cadastrar colaborador Produção|3|Salário final = base + (quantidade × valor unidade)|
|CT024|RN006|Rejeitar produção negativa|1|Informe quantidade produzida < 0|
|CT024|RN006|Rejeitar produção negativa|2|Sistema exibe "Quantidade produzida não pode ser negativa"|
|CT025|RN007|Rejeitar valor unidade negativo|1|Informe valor por unidade < 0|
|CT025|RN007|Rejeitar valor unidade negativo|2|Sistema exibe "Valor por unidade não pode ser negativo"|

## 8.10 UC10 – Consultar Colaboradores (RF009)

|Código|Requisito|Objetivo|Passo|Ação|
|---|---|---|---|---|
|CT026|RF009|Listar colaboradores com dados remuneratórios|1|Acesse menu "Colaboradores" > "Consultar"|
|CT026|RF009|Listar colaboradores com dados remuneratórios|2|Sistema exibe matrícula, nome, tipo, salário base, salário final|
|CT027|RF009|Filtrar por tipo de colaborador|1|Selecione filtro "Padrão"/"Comissionado"/"Produção"|
|CT027|RF009|Filtrar por tipo de colaborador|2|Sistema exibe apenas colaboradores do tipo selecionado|
|CT028|RF009|Ordenar por nome ou matrícula|1|Clique em ordenar por nome ou matrícula|
|CT028|RF009|Ordenar por nome ou matrícula|2|Lista reordenada conforme critério escolhido|

## 8.11 UC11 – Alterar Colaborador (RF013)

|Código|Requisito|Objetivo|Passo|Ação|
|---|---|---|---|---|
|CT029|RF013|Alterar dados do colaborador|1|Selecione colaborador e clique em "Editar"|
|CT029|RF013|Alterar dados do colaborador|2|Altere nome, salário ou tipo (exceto matrícula)|
|CT029|RF013|Alterar dados do colaborador|3|Sistema recalcula salário automaticamente (RN008) e registra log de auditoria|
|CT030|RF013|Impedir alteração de matrícula|1|Tente alterar matrícula do colaborador|
|CT030|RF013|Impedir alteração de matrícula|2|Sistema exibe "Matrícula imutável após criação"|

## 8.12 UC12 – Excluir Colaborador (RF013)

|Código|Requisito|Objetivo|Passo|Ação|
|---|---|---|---|---|
|CT031|RF013|Excluir colaborador com confirmação|1|Selecione colaborador e clique em "Excluir"|
|CT031|RF013|Excluir colaborador com confirmação|2|Confirme exclusão no dialog|
|CT031|RF013|Excluir colaborador com confirmação|3|Colaborador removido da folha de pagamento|

## 8.13 UC13 – Calcular Salário Automaticamente (RF010)

|Código|Requisito|Objetivo|Passo|Ação|
|---|---|---|---|---|
|CT032|RF010|Calcular salário Padrão|1|Cadastre colaborador Padrão com salário base R$ 3.000,00|
|CT032|RF010|Calcular salário Padrão|2|Sistema calcula salário final = R$ 3.000,00|
|CT033|RF010|Calcular salário Comissionado|1|Cadastre colaborador Comissionado: base R$ 2.000,00, vendas R$ 10.000,00, comissão 5%|
|CT033|RF010|Calcular salário Comissionado|2|Sistema calcula salário final = 2.000 + (10.000 × 0,05) = R$ 2.500,00|
|CT034|RF010|Calcular salário Produção|1|Cadastre colaborador Produção: base R$ 1.500,00, 100 unidades, R$ 10,00/unidade|
|CT034|RF010|Calcular salário Produção|2|Sistema calcula salário final = 1.500 + (100 × 10,00) = R$ 2.500,00|
|CT035|RF010|Recálculo ao alterar variável|1|Altere valor de vendas de colaborador Comissionado|
|CT035|RF010|Recálculo ao alterar variável|2|Salário final recalculado imediatamente|

## 8.14 UC14 – Gerar Folha de Pagamento (RF011)

|Código|Requisito|Objetivo|Passo|Ação|
|---|---|---|---|---|
|CT036|RF011|Gerar folha de pagamento|1|Acesse "Relatórios" > "Folha de Pagamento" > "Gerar"|
|CT036|RF011|Gerar folha de pagamento|2|Sistema lista colaboradores ativos com matrícula, nome, tipo, salário final|
|CT036|RF011|Gerar folha de pagamento|3|Totalizador no rodapé e data de geração registrada|
|CT037|RF011|Exportar folha para PDF/CSV|1|Selecione formato de exportação|
|CT037|RF011|Exportar folha para PDF/CSV|2|Arquivo baixado com dados da folha|
|CT038|RF011|Nenhum colaborador ativo|1|Gere folha sem colaboradores cadastrados|
|CT038|RF011|Nenhum colaborador ativo|2|Sistema exibe "Nenhum colaborador ativo para gerar folha"|

## 8.15 UC15 – Emitir Resumo da Folha (RF012)

|Código|Requisito|Objetivo|Passo|Ação|
|---|---|---|---|---|
|CT039|RF012|Exibir valor total da folha|1|Acesse "Relatórios" > "Resumo da Folha"|
|CT039|RF012|Exibir valor total da folha|2|Sistema exibe valor total em formato R$ 1.234,56|
|CT040|RF012|Atualização automática|1|Altere um cadastro de colaborador|
|CT040|RF012|Atualização automática|2|Valor total do resumo atualiza automaticamente|

## 8.16 UC16 – Excluir Domínio (RF014)

|Código|Requisito|Objetivo|Passo|Ação|
|---|---|---|---|---|
|CT041|RF014|Excluir domínio com confirmação dupla|1|Acesse "Configurações" > "Excluir Domínio"|
|CT041|RF014|Excluir domínio com confirmação dupla|2|Confirme primeira vez|
|CT041|RF014|Excluir domínio com confirmação dupla|3|Confirme segunda vez|
|CT041|RF014|Excluir domínio com confirmação dupla|4|Sistema remove admin, usuários e colaboradores; domínio inacessível|
|CT042|RF014|Ação irreversível|1|Tente acessar domínio excluído|
|CT042|RF014|Ação irreversível|2|Sistema informa que domínio não existe / inacessível|

## 8.17 UC17 – Visualizar Log de Auditoria (RNF009)

|Código|Requisito|Objetivo|Passo|Ação|
|---|---|---|---|---|
|CT043|RNF009|Visualizar logs de auditoria|1|Acesse "Auditoria" > "Logs"|
|CT043|RNF009|Visualizar logs de auditoria|2|Sistema exibe usuário, ação, timestamp, entidade, antes/depois|
|CT044|RNF009|Logs imutáveis e acesso restrito|1|Tente editar ou excluir um log de auditoria|
|CT044|RNF009|Logs imutáveis e acesso restrito|2|Sistema impede alteração (apenas admin visualiza)|

## 8.18 UC18 – Alterar Própria Senha (RNF006, RNF007)

|Código|Requisito|Objetivo|Passo|Ação|
|---|---|---|---|---|
|CT045|RNF006,RNF007|Alterar própria senha|1|Informe senha atual, nova senha (≥ 8 chars) e confirmação|
|CT045|RNF006,RNF007|Alterar própria senha|2|Sistema valida senha atual, criptografa nova com bcrypt, registra log|
|CT046|RNF006|Rejeitar senha atual incorreta|1|Informe senha atual errada|
|CT046|RNF006|Rejeitar senha atual incorreta|2|Sistema exibe "Senha atual incorreta"|
|CT047|RNF006|Rejeitar nova senha fraca|1|Informe nova senha com < 8 caracteres|
|CT047|RNF006|Rejeitar nova senha fraca|2|Sistema exibe requisitos de senha|

## 8.19 UC19 – Exportar Relatório de Colaboradores (RF009, RF011)

|Código|Requisito|Objetivo|Passo|Ação|
|---|---|---|---|---|
|CT048|RF009,RF011|Exportar colaboradores para CSV|1|Na tela de consulta, clique em "Exportar" e selecione CSV|
|CT048|RF009,RF011|Exportar colaboradores para CSV|2|Arquivo CSV baixado com dados conforme filtros atuais|
|CT049|RF009,RF011|Exportar colaboradores para PDF|1|Na tela de consulta, clique em "Exportar" e selecione PDF|
|CT049|RF009,RF011|Exportar colaboradores para PDF|2|Arquivo PDF baixado com dados conforme filtros atuais|

## 8.20 Regras de Negócio (RN001–RN008)

|Código|Requisito|Objetivo|Passo|Ação|
|---|---|---|---|---|
|CT050|RN001|Matrícula única|1|Tente cadastrar colaborador com matrícula existente|
|CT050|RN001|Matrícula única|2|Sistema impede e exibe erro claro|
|CT051|RN008|Cálculo automático obrigatório|1|Tente definir salário final manualmente|
|CT051|RN008|Cálculo automático obrigatório|2|Sistema não permite campo manual; cálculo é automático|

## 8.21 Requisitos Não Funcionais (RNF001–RNF009)

|Código|Requisito|Objetivo|Passo|Ação|
|---|---|---|---|---|
|CT052|RNF001|Entrada via teclado|1|Navegue por todos os menus usando apenas teclado (Tab, Enter, setas)|
|CT052|RNF001|Entrada via teclado|2|Nenhum elemento exige mouse obrigatoriamente|
|CT053|RNF002|Filtro de entrada|1|Informe dados inválidos (e-mail, número negativo)|
|CT053|RNF002|Filtro de entrada|2|Sistema exibe mensagem de erro clara e não salva|
|CT054|RNF003|Facilidade de uso|1|Usuário novato cadastra colaborador em ≤ 5 minutos sem documentação|
|CT055|RNF005|Tempo de resposta|1|Gere folha de pagamento com 100 colaboradores|
|CT055|RNF005|Tempo de resposta|2|Resposta ≤ 2 segundos|
|CT056|RNF009|Auditoria de ações|1|Realize CRUD de colaborador e usuário|
|CT056|RNF009|Auditoria de ações|2|Verifique que todas as ações estão no log de auditoria|
