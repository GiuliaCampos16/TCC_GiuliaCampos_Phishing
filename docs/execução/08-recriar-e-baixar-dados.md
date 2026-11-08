# 08 — Recriar, coletar ou baixar dados

[Índice](README.md) · Anterior: [07 — Exploratório](07-modelos-exploratorios.md) · Próximo: [09 — Demo](09-demonstracao-sintetica.md)

**Objetivo:** preparar outra versão do corpus sem substituir a coleção atual. Este capítulo é opcional para quem já tem `data/processed/corpus.csv`. Pré-requisitos: ambiente básico/extra `data`, acesso às fontes e revisão de permissões, rótulos e privacidade. Downloads usam rede; os comandos não foram executados para escrever esta documentação.

## Escolher o caminho

| Necessidade | O que executar |
|---|---|
| Preparar novamente apenas RNP/legítimos atuais | Contexto e seção 4, modo `principal-atual` |
| Manter fontes principais e acrescentar fontes externas novas | Contexto, seção 3 e seção 4, modo `atuais-com-externas` |
| Refazer também as fontes principais | Seções 1, 2, 3 opcionais e seção 4, modo `novas-com-externas` |

Não repita `scan` na planilha já revisada nem `finalize` na base existente apenas para treinar. Os destinos alternativos abaixo separam a nova coleta. Modifique o identificador se já tiver feito outra tentativa nesse local.

```powershell
$Python = ".\.venv\Scripts\python.exe"
$Execucao = "execucao-01"
$Coleta = "data/raw/$Execucao"
$Privados = "data/private/legitimos-$Execucao"
$Config = "data/interim/$Execucao/default.yaml"
$NovoCorpus = "data/processed/corpus-$Execucao.csv"
$OutputEncoding = [System.Text.UTF8Encoding]::new($false)
$env:PYTHONIOENCODING = "utf-8"
```

Os dados brutos/privados/intermediários estão em diretórios ignorados pelo Git. O novo CSV fica **diretamente** em `data/processed/`: o padrão atual ignora `data/processed/*.csv`, não qualquer subpasta arbitrária. `.gitignore` não impede sincronização OneDrive nem autoriza publicar os dados.

## 1. Nova coleta RNP e planilha

Só execute para uma nova coleta deliberada:

```powershell
& $Python scripts/collect_rnp_catalog.py --target 300 --output "$Coleta/rnp" --delay 0.35 --max-pages 100
```

O coletor visita páginas do domínio do catálogo, extrai transcrições textuais, remove aviso padronizado e duplicatas exatas e registra auditoria. Não baixa imagens nem segue os links contidos nas mensagens. `--target` é a quantidade desejada; a busca pode acabar abaixo dela. `--delay` controla espera entre itens e `--max-pages` limita listagens. Confira os metadados, não presuma que toda tentativa produziu 300 itens válidos.

Saídas: `rnp.csv`, `rnp_catalogo_auditoria.csv` e `rnp_catalogo_metadata.json` em `data/raw/execucao-01/rnp/`. Elas substituem arquivos de mesmo nome nessa **nova** pasta se o comando for repetido.

```powershell
& $Python -m pip install -e ".[data]"
& $Python scripts/build_rnp_workbook.py --dataset "$Coleta/rnp/rnp.csv" --audit "$Coleta/rnp/rnp_catalogo_auditoria.csv" --metadata "$Coleta/rnp/rnp_catalogo_metadata.json" --output "$Coleta/rnp/rnp-catalogo.xlsx"
```

O XLSX oferece resumo, mensagens, auditoria e dicionário; o pipeline treina a partir do CSV, não do XLSX. Há uma limitação textual conhecida: o resumo da planilha chama a RNP de fonte externa, enquanto `default.yaml` a usa como principal. Confira o campo `role` da configuração adotada; a planilha não muda esse papel.

## 2. Nova coleção legítima privada

Exporte suas mensagens autorizadas em MBOX usando a ferramenta de origem. O projeto **não** faz login em Gmail, baixa caixa postal ou solicita senha. O MBOX pode permanecer fora do repositório e conter anexos; o parser ignora seu conteúdo sem removê-los do arquivo bruto.

Adapte o marcador de caminho:

```powershell
$Mbox = 'C:\caminho\para\nova-colecao.mbox'
Test-Path $Mbox

& $Python scripts/prepare_legitimate_mailbox.py scan --input $Mbox --output "$Privados/legitimos_candidatos.csv" --reserve 400 --minimum-length 50
```

`--input` aceita um ou mais MBOXs. O scan anonimiza identificadores, remove citações evidentes, filtra idioma/comprimento e duplicatas e reserva candidatos recentes. `--reserve 400` não aprova 400 mensagens; define a reserva para revisão. Os números da coleção antiga (504 lidas, 400 candidatas, 300 selecionadas) não são garantidos para essa exportação.

Abra a planilha privada e revise os textos. Escolha exatamente 300 linhas com `status_preparo=candidato`; preencha `incluir=1` e `revisado_privacidade=1` somente após a revisão correspondente. `categoria` é descritiva. Não marque tudo automaticamente para passar na validação: a revisão da coleção antiga não se transfere a outra exportação.

```powershell
& $Python scripts/prepare_legitimate_mailbox.py finalize --input "$Privados/legitimos_candidatos.csv" --output "$Privados/legitimos.csv" --target 300
```

O finalizador recusa quantidade diferente e duplicatas exatas entre aprovadas. A saída recebe `label=0`. Se repetir `scan` no mesmo destino, perderá marcações manuais; se repetir `finalize`, substituirá o CSV final. Mantenha cópias identificadas da revisão. Os filtros seguintes ainda podem reduzir a quantidade final no corpus.

## 3. Fontes externas opcionais

Antes do download, confira disponibilidade/condições de uso e registre data, período e critério de rótulo. O campo `license` no YAML é metadado, não validação automática de termos.

```powershell
& $Python scripts/download_public_data.py phishing-pot --output $Coleta
& $Python scripts/download_public_data.py ubuntu-br --years 2023 2024 2025 --output $Coleta
```

Phishing Pot é extraído em `$Coleta/phishing_pot/email/`; Ubuntu-BR produz arquivos mensais em `$Coleta/ubuntu-br/`. O primeiro download lê um ZIP em memória; reserve recursos e confira os arquivos se houver interrupção. HTTP 404 mensal nas listas é recuperável e significa arquivo ausente naquele endereço; não inventa dados nem garante cobertura temporal completa.

Existe também uma alternativa implementada, não configurada no protocolo principal:

```powershell
& $Python scripts/download_public_data.py debian-portuguese --years 2023 2024 2025 --output $Coleta
```

Ela grava `$Coleta/debian-user-portuguese/`. Para utilizá-la, você precisaria acrescentar uma fonte explícita à configuração copiada, com `format: auto`, `label: 0` e `role: external`, após justificar rótulos/idioma/período. Não substitua Ubuntu-BR silenciosamente em uma comparação já planejada.

Os 620 EMLs locais antigos não comprovam coleta completa ou mensagens válidas em português. Download, auditoria e inclusão em corpus são etapas diferentes. Mesmo após a inclusão, o código agrupa campanhas principal/externa separadamente; a auditoria de templates **entre** fontes ainda é necessária.

## 4. Criar uma configuração copiada e escolher as fontes

O bloco abaixo lê `configs/default.yaml`, preserva seus parâmetros e grava outra configuração em `data/interim/`. Ele não altera o YAML original. O último argumento seleciona o modo:

- `principal-atual`: somente RNP/legítimos existentes; ignora fontes externas nesta nova preparação.
- `atuais-com-externas`: RNP/legítimos existentes e externos baixados em `$Coleta`.
- `novas-com-externas`: fontes principais das seções 1/2 e externos em `$Coleta`.

Copie o bloco completo e escolha o último argumento conforme as etapas que realmente concluiu:

```powershell
@'
import sys
from pathlib import Path
from typing import Any
import yaml

execution: str = sys.argv[1]
mode: str = sys.argv[2]
if mode not in {"principal-atual", "atuais-com-externas", "novas-com-externas"}:
    raise ValueError("Modo de preparo desconhecido.")

config: dict[str, Any] = yaml.safe_load(Path("configs/default.yaml").read_text(encoding="utf-8"))
selected_sources: list[dict[str, Any]] = []
source: dict[str, Any]

for source in config["sources"]:
    if source["role"] == "external":
        if mode == "principal-atual":
            continue

        if source["name"] == "phishing_pot":
            source["path"] = f"data/raw/{execution}/phishing_pot/email"
        elif source["name"] == "ubuntu_br":
            source["path"] = f"data/raw/{execution}/ubuntu-br"

    elif mode == "novas-com-externas":
        if source["name"] == "rnp_catalogo":
            source["path"] = f"data/raw/{execution}/rnp/rnp.csv"
        elif source["name"] == "legitimos_privados":
            source["path"] = f"data/private/legitimos-{execution}/legitimos.csv"

    selected_sources.append(source)

config["sources"] = selected_sources
config["output"] = f"data/processed/corpus-{execution}.csv"
output: Path = Path(f"data/interim/{execution}/default.yaml")
output.parent.mkdir(parents=True, exist_ok=True)
output.write_text(yaml.safe_dump(config, allow_unicode=True, sort_keys=False), encoding="utf-8")
print(output)
print("Corpus de saída:", config["output"])
'@ | & $Python - $Execucao "principal-atual"
```

Confira o arquivo antes da preparação:

```powershell
Get-Content $Config -Encoding UTF8
& $Python -m tcc_phishing prepare --config $Config --output $NovoCorpus
```

O comando lê fontes, extrai sinais quando disponíveis, anonimiza, filtra, deduplica e separa campanhas. Fontes ausentes geram aviso e podem ser ignoradas; as principais precisam fornecer as duas classes. `minimum_per_class` gera aviso, não bloqueio. Não reduza a meta apenas para esconder o alerta dos 297 phishing atuais.

## 5. Auditar e adotar a nova versão

Volte ao guia 02 usando `$Corpus = $NovoCorpus` para verificar contagens, fontes, grupos/splits e registrar hash/configuração. O número final pode diferir por filtros, fontes novas ou mudanças na coleta. Idioma e templates externos precisam de conferência; a presença de arquivos não garante que sobrevivam aos filtros.

No guia 03 e nos capítulos seguintes, mantenha esse **novo** `$Corpus` e uma rodada identificada para ele. Não avalie um modelo em outro corpus como se fosse o mesmo teste. Guarde a versão antiga, a configuração nova e o motivo de cada alteração. Para conclusões científicas, congele essa escolha antes de consultar o teste.

**Saída esperada:** configuração copiada e `data/processed/corpus-execucao-01.csv`, com fontes e contagens auditáveis; arquivos antigos preservados pelos destinos distintos. Repetir os comandos da própria nova rodada substitui seus arquivos, inclusive seleção manual e relatórios, conforme cada etapa.

Implementação: [coletor RNP](../scripts/collect_rnp_catalog.py.md), [planilha](../scripts/build_rnp_workbook.py.md), [importador](../scripts/prepare_legitimate_mailbox.py.md), [downloads](../scripts/download_public_data.py.md), [preparação](../src/tcc_phishing/prepare.py.md).
