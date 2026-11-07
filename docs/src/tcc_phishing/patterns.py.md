# src/tcc_phishing/patterns.py

Marca indícios descritivos de persuasão e ações solicitadas para revisão.

[Código/arquivo original](../../../src/tcc_phishing/patterns.py) · [Todos os módulos](../../AllModules.md) · [Convenções](../../CONVENCOES.md)

## Papel e workflow

PATTERNS agrupa expressões por urgência, medo/ameaça, autoridade, benefício e ações como clicar/pagar/fornecer dados. detect_patterns testa expressões sem diferenciar maiúsculas e devolve indicadores 0/1 por categoria.

## Entradas e saídas

Entrada: texto. Saída: dict[str, int] com persuasao_* e acao_*. Não produz arquivos por conta própria.

## Dependências e integração

Somente re. prepare inclui os indicadores no corpus; review-sample seleciona essas colunas e cria versões humano_* para anotação.

Imports encontrados (incluindo opcionais/locais): `__future__`, `re`.

## Funções e classes

| Símbolo/assinatura atual | Responsabilidade |
|---|---|
| `detect_patterns(text: str) -> dict[str, int]` | Indica quais categorias descritivas têm regex correspondente. |

As assinaturas refletem o código refatorado. Argumentos, retornos e variáveis próprias têm anotações explícitas; Any fica documentado nas fronteiras dinâmicas e nos dados heterogêneos.

## Falhas, limites e reexecução

Rótulos fracos podem produzir falsos positivos e omissões; não substituem anotação humana nem entram automaticamente nos modelos textuais. Mudanças no vocabulário devem ser documentadas para manter comparabilidade.

## Uso

Módulo de biblioteca: importe as funções pelas dependências indicadas; não há execução direta necessária.

Consulte o [TODO](../../../TODO.txt) para o estado da execução científica e próximos passos.
