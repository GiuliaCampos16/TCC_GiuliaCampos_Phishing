# configs/default.yaml

Define fontes e parâmetros do corpus científico principal.

[Código/arquivo original](../../configs/default.yaml) · [Todos os módulos](../AllModules.md) · [Convenções](../CONVENCOES.md)

## Papel e workflow

prepare.load_config carrega o YAML; iter_source usa cada mapeamento de fonte. A RNP e os legítimos privados são main; Phishing Pot e Ubuntu-BR são external. Configuração: seed=42, português com confiança mínima 0.80, máximo 1000/classe, meta mínima 300, similaridade 0.90 e split 70/15/15.

## Entradas e saídas

Entradas referenciadas: data/raw/rnp/rnp.csv, data/private/legitimos/legitimos.csv, data/raw/phishing_pot/email e data/raw/ubuntu-br. Saída configurada: data/processed/corpus.csv. Campos *_column mapeiam colunas CSV; label fixa classe, role fixa papel e license registra metadado.

## Dependências e integração

Consumido por prepare.py via CLI; usa PyYAML instalado com o pacote. Caminhos são relativos à pasta onde o comando é executado, não à pasta configs.

## Estrutura

Este arquivo não define uma API de funções Python. Seus campos, células ou etapas são descritos no workflow e nas entradas/saídas acima.

## Falhas, limites e reexecução

Fontes ausentes geram aviso e não impedem execução se main ainda tiver ambas as classes. A meta de 300 apenas avisa; não representa garantia. O campo license não verifica termos. O corpus atual tem 597 linhas e não inclui external; não repetir prepare para testar documentação.

## Como executar

Execute a partir da raiz do projeto, em ambiente com o pacote instalado. Consulte os pré-requisitos acima antes de rodar operações que gravam arquivos. Exemplos com dados reais são instruções futuras, não comprovação de execução.

```powershell
python -m tcc_phishing prepare --config configs/default.yaml
```

Consulte o [TODO](../../TODO.txt) para o estado da execução científica e próximos passos.
