# src/tcc_phishing/__init__.py

Identifica o pacote e expõe sua versão.

[Código/arquivo original](../../../src/tcc_phishing/__init__.py) · [Todos os módulos](../../AllModules.md) · [Convenções](../../CONVENCOES.md)

## Papel e workflow

É carregado no primeiro import de tcc_phishing. Define __version__ = 0.1.0; não inicia o pipeline, não configura logs e não importa modelos pesados.

## Entradas e saídas

Entrada: import do pacote. Saída: constante __version__. Não lê nem grava arquivos.

## Dependências e integração

Não tem dependências de terceiros nem execução independente. A versão também aparece no pyproject.toml; manter ambas coerentes nas futuras versões.

Imports encontrados (incluindo opcionais/locais): `__future__`.

## Funções e classes

Este arquivo não define funções/classes próprias; seu comportamento é o fluxo de inicialização descrito acima.

## Falhas, limites e reexecução

Não possui recuperação de falhas própria; não realiza I/O. Use os entrypoints CLI ou Streamlit para executar operações.

## Uso

Módulo de biblioteca: importe as funções pelas dependências indicadas; não há execução direta necessária.

Consulte o [TODO](../../../TODO.txt) para o estado da execução científica e próximos passos.
