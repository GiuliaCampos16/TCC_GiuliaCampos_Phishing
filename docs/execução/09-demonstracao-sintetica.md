# 09 — Demonstração sem dados pessoais

[Índice](README.md) · Anterior: [08 — Dados](08-recriar-e-baixar-dados.md) · Próximo: [10 — Logs](10-logs-e-problemas.md)

**Objetivo:** ver o pipeline funcionar com 36 EMLs artificiais, sem depender de acesso ao corpus privado. Pré-requisito: ambiente básico do guia 01; para a interface, extra `app`. Resultados dessa base validam o software, não a hipótese do TCC.

## 1. Usar o modelo demo já existente

Na máquina conferida há `artifacts/demo-nb.joblib` e `data/demo/corpus.csv`. Para uma classificação imediata:

```powershell
$Python = ".\.venv\Scripts\python.exe"
Test-Path artifacts/demo-nb.joblib
& $Python -m tcc_phishing predict --model artifacts/demo-nb.joblib --text "Confirme sua senha imediatamente"
```

Se o arquivo não existir na sua cópia, siga a criação isolada abaixo. `predict` só exibe a classificação; não calcula métricas. Os antigos relatórios `reports/generated/demo-*` podem ter sido produzidos por outra versão do código e não representam os dados reais.

## 2. Gerar outra demo em destinos próprios

Os comandos padrão `create_demo_data.py` e `prepare --config configs/demo.yaml` usam a demo global. Aqui usaremos caminhos separados para mantê-la intacta:

```powershell
$Execucao = "execucao-01"
$RawDemo = "data/demo/$Execucao/raw"
$ConfigDemo = "data/interim/$Execucao/demo.yaml"
$CorpusDemo = "data/demo/$Execucao/corpus.csv"
$ModelosDemo = "artifacts/execucoes/$Execucao/demonstracao"
$ResultadosDemo = "reports/generated/execucoes/$Execucao/demonstracao"
$OutputEncoding = [System.Text.UTF8Encoding]::new($false)
$env:PYTHONIOENCODING = "utf-8"

& $Python scripts/create_demo_data.py --output $RawDemo
```

O script cria 18 legítimos e 18 phishing, com cabeçalhos e sinais artificiais. As URLs usam o domínio reservado `example.invalid`. Ele grava arquivos de mesmo nome sobre saídas anteriores desse destino; não limpa automaticamente EMLs extras que você tenha colocado ali.

## 3. Copiar a configuração demo

```powershell
@'
import sys
from pathlib import Path
from typing import Any
import yaml

execution: str = sys.argv[1]
config: dict[str, Any] = yaml.safe_load(Path("configs/demo.yaml").read_text(encoding="utf-8"))
source: dict[str, Any]

for source in config["sources"]:
    if source["label"] == 1:
        source["path"] = f"data/demo/{execution}/raw/phishing"
    else:
        source["path"] = f"data/demo/{execution}/raw/legitimate"

config["output"] = f"data/demo/{execution}/corpus.csv"
output: Path = Path(f"data/interim/{execution}/demo.yaml")
output.parent.mkdir(parents=True, exist_ok=True)
output.write_text(yaml.safe_dump(config, allow_unicode=True, sort_keys=False), encoding="utf-8")
print(output)
'@ | & $Python - $Execucao

& $Python -m tcc_phishing prepare --config $ConfigDemo --output $CorpusDemo
```

Espere 36 mensagens: 24 em treino, 6 em validação e 6 em teste, nas mensagens/configuração fornecidas. Contagens diferentes exigem conferir arquivos extras, ambiente, mensagens e filtros. O YAML demo usa parâmetros de idioma/similaridade próprios para demonstração; não os transfira silenciosamente ao estudo real.

## 4. Treinar, avaliar e predizer

```powershell
& $Python -m tcc_phishing train --data $CorpusDemo --model nb --output "$ModelosDemo/nb.joblib" --seed 42
& $Python -m tcc_phishing evaluate --data $CorpusDemo --model "$ModelosDemo/nb.joblib" --split test --output "$ResultadosDemo/test/nb" --bootstrap 100 --seed 42
& $Python -m tcc_phishing predict --model "$ModelosDemo/nb.joblib" --text "Confirme sua senha imediatamente"

Get-Content "$ResultadosDemo/test/nb/metrics.json" -Raw -Encoding UTF8
```

O NB ajusta 30 mensagens (`train+validation`) e avalia 6. Observe modelo/metadados, métricas, predições, erros e matriz. Não há valor numérico de desempenho garantido aqui e seis exemplos não sustentam conclusões sobre generalização.

Para usar essa nova demo na interface:

```powershell
& $Python -m streamlit run streamlit_app.py
```

Selecione `artifacts/execucoes/execucao-01/demonstracao/nb.joblib` no campo lateral. A demo global antiga usa `artifacts/demo-nb.joblib`; escolha um caminho coerente com o modelo que você realmente treinou.

**Saída esperada:** outro corpus/modelo/relatório, todos em pastas de demonstração. Para exercitar técnico/híbrido com metadados artificiais, use esse `$CorpusDemo` no guia 07 e um identificador de experimento próprio. Nunca agregue `demonstracao/` na tabela de `principal/test`.

Reexecutar na mesma rodada substitui EMLs, configuração, corpus, modelo e relatórios. Para preservar uma tentativa, use outro identificador. Ao terminar a demo, volte ao índice e redefina `$Corpus` para a base real antes de executar os modelos principais.

Implementação: [gerador](../scripts/create_demo_data.py.md), [configuração demo](../configs/demo.yaml.md), [modelos](../src/tcc_phishing/models.py.md), [avaliação](../src/tcc_phishing/evaluation.py.md).
