# scripts/__init__.py

Identifica as ferramentas auxiliares como pacote sem executá-las.

[Código/arquivo original](../../scripts/__init__.py) · [Todos os módulos](../AllModules.md) · [Convenções](../CONVENCOES.md)

## Papel e workflow

Permite imports estáveis scripts.<módulo> durante testes e análise estática. Os comandos python scripts/<arquivo>.py continuam funcionando.

## Entradas e saídas

Sem entradas, saídas ou configuração automática. Não importa geradores nem realiza rede.

## Dependências e integração

Somente Python. build_speaker_notes mantém suporte ao import como pacote e à execução direta.

## Funções e classes

Este arquivo não define funções/classes próprias; seu comportamento é o fluxo de inicialização descrito acima.

## Falhas, limites e reexecução

Não possui operação de I/O nem tratamento próprio de falhas.

## Uso

Módulo de biblioteca: importe as funções pelas dependências indicadas; não há execução direta necessária.

Consulte o [TODO](../../TODO.txt) para o estado da execução científica e próximos passos.
