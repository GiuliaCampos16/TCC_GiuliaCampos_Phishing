# src/tcc_phishing/__main__.py

Permite executar o pacote com python -m tcc_phishing.

[Código/arquivo original](../../../src/tcc_phishing/__main__.py) · [Todos os módulos](../../AllModules.md) · [Convenções](../../CONVENCOES.md)

## Papel e workflow

O interpretador carrega o pacote, importa main de cli e chama essa função somente quando este arquivo é o entrypoint. Parsing, logging e despacho ficam em cli.py.

## Entradas e saídas

Entrada: argumentos do terminal. Saída: resultado do comando em stdout, logs em stderr/arquivo e código de saída da CLI.

## Dependências e integração

Requer instalação editável do pacote e dependências do comando escolhido. É equivalente ao atalho tcc-phishing declarado em pyproject.toml.

Dependências internas detalhadas:

- [src/tcc_phishing/cli.py](cli.py.md)

## Funções e classes

Este arquivo não define funções/classes próprias; seu comportamento é o fluxo de inicialização descrito acima.

## Falhas, limites e reexecução

Propaga o resultado da CLI: erro operacional termina com 1, interrupção tratada com 130 e erros de argparse normalmente com 2. --help termina com 0.

## Como executar

Execute a partir da raiz do projeto, em ambiente com o pacote instalado. Consulte os pré-requisitos acima antes de rodar operações que gravam arquivos. Exemplos com dados reais são instruções futuras, não comprovação de execução.

```powershell
python -m tcc_phishing --help
```

Consulte o [TODO](../../../TODO.txt) para o estado da execução científica e próximos passos.
