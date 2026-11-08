# 02 — Conferir os dados atuais

[Índice](README.md) · Anterior: [01 — Ambiente](01-ambiente.md) · Próximo: [03 — Modelos clássicos](03-modelos-classicos.md)

**Objetivo:** saber qual base será usada e registrar sua identidade. Pré-requisitos: ambiente instalado e acesso autorizado aos arquivos locais. A entrada principal é `data/processed/corpus.csv`; não é necessário executar `prepare` para usar um corpus já existente.

## Estado conferido em 07/11/2026

| Split | Legítimos (`0`) | Phishing (`1`) | Total |
|---|---:|---:|---:|
| `train` | 210 | 207 | 417 |
| `validation` | 45 | 45 | 90 |
| `test` | 45 | 45 | 90 |
| Total | 300 | 297 | 597 |

Nenhum ID de campanha cruza os splits principais. Isso não substitui a auditoria dos agrupamentos. Não há linhas `external`. Há 620 arquivos Phishing Pot em disco, mas sua existência não os incorpora automaticamente ao CSV. Ubuntu-BR não está disponível localmente.

As 20 colunas `tech_*` estão sem valores observados no corpus atual: fontes CSV textuais não oferecem os cabeçalhos/HTML completos. O código representa indisponibilidade com valores ausentes, e não como observação de ausência de ameaça.

## 1. Conferir caminhos

```powershell
$Python = ".\.venv\Scripts\python.exe"
$Execucao = "execucao-01"
$Corpus = "data/processed/corpus.csv"
$Resultados = "reports/generated/execucoes/$Execucao/principal"
$OutputEncoding = [System.Text.UTF8Encoding]::new($false)
$env:PYTHONIOENCODING = "utf-8"

Test-Path $Corpus
Test-Path data/raw/rnp/rnp.csv
Test-Path data/private/legitimos/legitimos.csv
```

O primeiro precisa ser `True` para seguir diretamente ao treino. Os dois últimos são necessários para reconstruir os dados, não para treinar usando o CSV pronto. Uma cópia obtida somente pelo Git pode não conter nenhum deles: nesse caso siga o [guia 08](08-recriar-e-baixar-dados.md) ou a [demo](09-demonstracao-sintetica.md).

## 2. Inspecionar contagens sem exibir mensagens

O bloco entre `@'` e `'@` é Python enviado ao interpretador pela entrada padrão. `$Corpus` chega como primeiro argumento; não copie apenas o trecho interno no PowerShell.

```powershell
@'
import sys
import pandas as pd

corpus_path: str = sys.argv[1]
frame: pd.DataFrame = pd.read_csv(corpus_path)
main: pd.DataFrame = frame[frame["split"] != "external"].copy()
campaign_splits: pd.Series = main.groupby("campaign_id")["split"].nunique()
crossing_count: int = int((campaign_splits > 1).sum())

print("Total:", len(frame))
print(pd.crosstab(frame["split"], frame["label"]))
print("Fontes:")
print(frame["source"].value_counts())
print("Campanhas principais cruzando splits:", crossing_count)
'@ | & $Python - $Corpus
```

Na base atual, espere 597 linhas, a tabela acima e cruzamento igual a zero. Se as contagens diferirem, registre a mudança antes de treinar. Os IDs externos são gerados separadamente e podem coincidir com os principais; por isso a verificação exclui `external`.

## 3. Entender as colunas

| Campo | Uso |
|---|---|
| `record_id` | Identifica uma mensagem e permite comparar predições entre modelos |
| `label` | Classe real: legítimo `0`, phishing `1` |
| `subject`, `body_text`, `text` | Texto preparado; `text` reúne assunto e corpo para modelos textuais |
| `source`, `source_role` | Origem e papel principal/externo |
| `campaign_id`, `split` | Grupo de mensagens semelhantes e conjunto experimental |
| `detected_language`, `language_confidence` | Resultado do filtro de idioma |
| `exact_hash` | Identidade do texto normalizado usado na deduplicação |
| `tech_*` | Sinais técnicos; ausentes no corpus textual atual |
| `persuasao_*`, `acao_*` | Indícios automáticos para análise descritiva/revisão, não rótulos humanos confirmados |

Não altere manualmente `split`, classes ou IDs para melhorar uma métrica. A classe phishing vem da RNP e a legítima de outra fonte: há risco de reconhecimento da origem, que deve acompanhar a interpretação dos resultados.

## 4. Registrar a versão dos dados e do ambiente

```powershell
New-Item -ItemType Directory -Force -Path $Resultados | Out-Null
Get-FileHash -Algorithm SHA256 $Corpus
git rev-parse HEAD
& $Python --version
& $Python -m pip freeze
```

O hash identifica o arquivo exato; o commit identifica o código, mas não inclui alterações ainda não commitadas. Confira também `git status --short`. Para salvar um registro UTF-8 sem depender do redirecionamento do PowerShell:

```powershell
@'
import hashlib
import json
import platform
import sys
from pathlib import Path

corpus_path: Path = Path(sys.argv[1])
output: Path = Path(sys.argv[2]) / "registro-corpus.json"
record: dict[str, str] = {
    "corpus": str(corpus_path),
    "sha256": hashlib.sha256(corpus_path.read_bytes()).hexdigest(),
    "python": platform.python_version(),
    "observacao": "Acrescentar commit, dependencias, protocolo e datas no diario.",
}
output.parent.mkdir(parents=True, exist_ok=True)
output.write_text(json.dumps(record, ensure_ascii=False, indent=2), encoding="utf-8")
print(output)
'@ | & $Python - $Corpus $Resultados
```

Esse registro será substituído se o bloco for repetido na mesma execução. Guarde separadamente versões das bibliotecas, configuração, hardware, datas e tempos. A evidência científica exige mais que um hash: auditoria de fontes/rótulos, privacidade e protocolo congelado continuam necessários.

**Antes de concluir sobre o teste:** os 297 phishing estão abaixo da meta de 300 após filtros; os clássicos ajustam `train+validation` (507 linhas), enquanto BERT ajusta `train` (417) e usa validação para escolher checkpoint. Registre essa diferença e resolva as decisões metodológicas antes dos experimentos definitivos.

Implementação: [preparação](../src/tcc_phishing/prepare.py.md), [configuração principal](../configs/default.yaml.md), [dados](../../data/README.md).
