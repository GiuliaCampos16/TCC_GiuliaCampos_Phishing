# configs/demo.yaml

Configura corpus sintético isolado para verificar o software.

[Código/arquivo original](../../configs/demo.yaml) · [Todos os módulos](../AllModules.md) · [Convenções](../CONVENCOES.md)

## Papel e workflow

Após create_demo_data, prepare lê os dois diretórios EML main e executa o mesmo pipeline do estudo. Usa seed=42, confiança de idioma 0.60, máximo 100/classe, mínimo 1, limiar de similaridade 0.995 e split 70/15/15.

## Entradas e saídas

Entradas: data/demo/raw/phishing e data/demo/raw/legitimate. Saída: data/demo/corpus.csv. Esperado na base fornecida: 36 mensagens, 18 por classe, splits 24/6/6.

## Dependências e integração

prepare.py/PyYAML e scripts/create_demo_data.py. Não utiliza RNP, MBOX privado nem fontes externas.

## Estrutura

Este arquivo não define uma API de funções Python. Seus campos, células ou etapas são descritos no workflow e nas entradas/saídas acima.

## Falhas, limites e reexecução

Precisa das duas classes geradas. Alterações nas mensagens/config podem alterar contagens. Reexecutar sobrescreve o CSV demo. Os parâmetros mais permissivos servem à demonstração, não devem substituir os parâmetros científicos sem decisão metodológica.

## Como executar

Execute a partir da raiz do projeto, em ambiente com o pacote instalado. Consulte os pré-requisitos acima antes de rodar operações que gravam arquivos. Exemplos com dados reais são instruções futuras, não comprovação de execução.

```powershell
python scripts/create_demo_data.py
python -m tcc_phishing prepare --config configs/demo.yaml
```

Consulte o [TODO](../../TODO.txt) para o estado da execução científica e próximos passos.
