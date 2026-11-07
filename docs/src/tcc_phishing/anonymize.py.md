# src/tcc_phishing/anonymize.py

Mascara identificadores e normaliza textos para comparação.

[Código/arquivo original](../../../src/tcc_phishing/anonymize.py) · [Todos os módulos](../../AllModules.md) · [Convenções](../../CONVENCOES.md)

## Papel e workflow

anonymize_text substitui URL, e-mail, CPF, telefone, IP e identificadores longos por marcadores; depois troca valores conhecidos, do mais longo ao mais curto. normalize_for_deduplication anonimiza, remove acentos, uniformiza números e espaços para hashes e similaridade.

## Entradas e saídas

Entrada: texto e nomes/endereços conhecidos. Saída: texto mascarado ou normalizado em memória; nenhum arquivo é gravado.

## Dependências e integração

Usa somente re, unicodedata e Iterable da biblioteca padrão. É chamado pela preparação, importador de legítimos, CLI e interface. Sinais técnicos devem ser extraídos antes de perder URLs/cabeçalhos na anonimização.

Imports encontrados (incluindo opcionais/locais): `__future__`, `collections.abc`, `re`, `unicodedata`.

## Funções e classes

| Símbolo/assinatura atual | Responsabilidade |
|---|---|
| `_fold(value: str) -> str` | Uniformiza caixa e remove marcas de acento Unicode. |
| `anonymize_text(text: str, known_values: Iterable[str]=()) -> str` | Aplica marcadores de privacidade e substitui valores conhecidos. |
| `normalize_for_deduplication(text: str) -> str` | Gera representação estável para comparar mensagens. |

As assinaturas refletem o código refatorado. Argumentos, retornos e variáveis próprias têm anotações explícitas; Any fica documentado nas fronteiras dinâmicas e nos dados heterogêneos.

## Falhas, limites e reexecução

Regex e nomes conhecidos não cobrem todos os dados pessoais. A revisão humana continua necessária; texto mascarado não está automaticamente autorizado para publicação.

## Uso

Módulo de biblioteca: importe as funções pelas dependências indicadas; não há execução direta necessária.

Consulte o [TODO](../../../TODO.txt) para o estado da execução científica e próximos passos.
