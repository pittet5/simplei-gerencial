# 9. REGISTRO DE DEFEITOS

|ID|Descrição|Severidade|Prioridade|Status|Responsável|
|---|---|---|---|---|---|
|BUG001|`calcular_salario_total` definido como `@classmethod` mas chamado como método de instância, causando erro de cálculo de salário|Crítica|Alta|Fechada|Desenvolvedor|
|BUG002|Senhas armazenadas em texto plano sem criptografia (RNF006 não atendido)|Crítica|Alta|Fechada|Desenvolvedor|
|BUG003|`alterar_colaborador` reassignava variável local em vez de mutar o objeto na lista (alteração não persistia)|Alta|Alta|Fechada|Desenvolvedor|
|BUG004|`encontrar_colaborador` usava `str.find()` incorretamente, retornando resultados duplicados ou incorretos|Média|Média|Fechada|Desenvolvedor|
|BUG005|`excluir_usuario` usava índice hardcoded `[1]` em vez da chave `'Usuarios'`, falhando na remoção|Alta|Alta|Fechada|Desenvolvedor|
|BUG006|`criar_novo_administrador` e `fazer_login` retornavam classes de exceção em vez de levantar (`raise`), impedindo tratamento adequado|Média|Média|Fechada|Desenvolvedor|
|BUG007|`tela_procura_colaborador` off-by-one ao mapear índice do menu para lista de colaboradores|Média|Média|Fechada|Desenvolvedor|
|BUG008|`__main__.py` usava `import interface_usuario` (import de irmão) em vez de import absoluto `from simger import interface_usuario`, falhando ao rodar `python -m simger` da raiz|Alta|Alta|Fechada|Desenvolvedor|
