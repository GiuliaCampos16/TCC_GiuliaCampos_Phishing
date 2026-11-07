# Convenções para leitura e evolução do projeto

[Mapa dos módulos](AllModules.md) · [TODO](../TODO.txt)

Estas regras orientam código novo e as próximas etapas de refatoração. Os módulos antigos ainda têm tipagem parcial; as páginas individuais mostram as assinaturas atuais. Comentários e documentação serão escritos em português; nomes públicos existentes serão preservados por compatibilidade.

## Tipos explícitos

Anote argumentos, retornos, variáveis globais, locais e atributos. Use tipos concretos para estruturas conhecidas; reserve `Any` para fronteiras dinâmicas justificadas, como artefatos de bibliotecas externas. Funções sem retorno de valor declaram `-> None`. Use sintaxe compatível com Python 3.10, mínimo do projeto.

O Python não aceita `for item: Tipo in itens`. Declare antes a variável de iteração quando a anotação explícita for necessária. O mesmo vale para desempacotamento, gerenciadores de contexto e variáveis capturadas por `except`. Imports e nomes de funções/classes não são variáveis a anotar novamente.

```python
from collections.abc import Iterable


def contar_aprovados(registros: Iterable[dict[str, str]]) -> int:
    quantidade: int = 0
    registro: dict[str, str]

    for registro in registros:
        if registro.get("incluir") == "1":
            quantidade += 1

    return quantidade
```

Em comprehensions e lambdas a linguagem não admite anotações nos bindings. Quando a inferência não bastar para navegação humana, transforme a expressão em loop/função nomeada com tipos explícitos. Não use casts apenas para ocultar inconsistências.

## Blocos de pensamento e comentários

Separe leitura, validação, transformação, comparação e gravação com pelo menos uma linha em branco quando mudar o contexto. Use duas linhas entre funções/classes de nível superior. Prefira nomes que expressem o papel do valor e funções que expliquem uma etapa do workflow.

Comente a intenção e a razão de decisões complexas: por que preservar campanhas no mesmo split, por que calibrar SVM, por que ordenar nomes antes do mascaramento ou por que o híbrido precisa de probabilidades fora da amostra. Não repita em comentário cada atribuição simples. A docstring resume objetivo e contrato; a página do módulo explica o fluxo completo.

```python
# Uma campanha deve permanecer inteira para evitar que variações do mesmo
# template apareçam tanto no treino quanto na avaliação do classificador.
campanhas: list[str] = obter_campanhas(registros)

divisoes: dict[str, str] = distribuir_campanhas(campanhas)
salvar_divisoes(divisoes)
```

O segundo trecho é ilustrativo: seus nomes não representam novas funções públicas do projeto.

## Logging

Os entrypoints chamam `setup_logging`; bibliotecas apenas obtêm `LOGGER: Logger = get_logger(__name__)`. Para scripts, use nome estável como `scripts.create_demo_data`, pois o nome de execução pode ser `__main__`.

```python
from logging import Logger

from tcc_phishing.logging_utils import get_logger, setup_logging


LOGGER: Logger = get_logger(__name__)


def main() -> None:
    setup_logging()
    LOGGER.info("Iniciando preparação.")
```

O destino padrão é `logs/tcc_phishing.log`, relativo ao diretório de execução; o arquivo usa append UTF-8. Para outro destino, use `setup_logging("caminho/execucao.log", verbose=True)` na API Python. A CLI mantém `--verbose` antes do subcomando. Nesta etapa não foi criado parâmetro CLI de caminho de log.

- `INFO`: início, fim, quantidades e localização de artefatos.
- `WARNING`: fonte ausente, meta não atingida ou falha recuperável.
- `ERROR`: operação que falhou; preserve a exceção e o código de saída existentes.
- `DEBUG`: diagnóstico adicional solicitado por `verbose`.

Use parâmetros do logger (`LOGGER.info("Linhas: %s", quantidade)`) e chamada direta para preservar a linha de origem. Logs vão ao `stderr`; dados JSON da CLI ficam no `stdout`. Não configure handlers no import de bibliotecas. Configuração repetida substitui apenas handlers próprios e preserva os externos.

Não registre corpo/assunto privado, nomes, endereços pessoais, credenciais, prompts, respostas brutas ou argumentos completos da execução. Exceções de terceiros podem carregar esses valores: o arquivo recebe tipo e contexto operacional. Na CLI, a mensagem original continua no console para preservar o diagnóstico ao usuário; `--verbose` acrescenta frames sem incluir o texto da exceção no arquivo. A biblioteca não anonimiza automaticamente mensagens arbitrárias enviadas por futuros chamadores.

## Compatibilidade, documentação e verificação

Durante refatorações de estilo, preserve comandos/opções, colunas do corpus e CSVs, `record_id`, rótulos, seeds, formatos joblib/checkpoints e regras do protocolo. Mudanças metodológicas devem ser registradas como tal. Não renomeie módulos serializados ou altere artefatos sem uma estratégia explícita de compatibilidade.

Cada arquivo de código/configuração tem página em `docs/<caminho-original>.md`, mantendo a extensão original: por exemplo, `src/tcc_phishing/prepare.py` corresponde a `docs/src/tcc_phishing/prepare.py.md`. Atualize-a ao mudar funções, entradas/saídas, dependências ou comandos. Acrescente o link no [AllModules](AllModules.md) e registre a conclusão no TODO com evidência. Não documente recursivamente cada página de documentação.

Execute testes de contratos e casos relevantes. Para validação ponta a ponta, use dados sintéticos e destinos temporários; não sobrescreva planilhas revisadas, corpus ou modelos científicos. Coletores e geradores acadêmicos precisam de inspeção/testes isolados quando sua execução faria rede ou substituiria arquivos finais. Sucesso técnico de uma demo não comprova hipótese científica.
