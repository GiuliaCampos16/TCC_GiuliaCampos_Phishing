# tests/test_features.py

Confere sinais técnicos em mensagem sintética com divergências e HTML suspeito.

[Código/arquivo original](../../tests/test_features.py) · [Todos os módulos](../AllModules.md) · [Convenções](../CONVENCOES.md)

## Papel e workflow

ParsedEmail artificial alimenta extract_technical_features e compara os sinais esperados, sem rede.

## Entradas e saídas

Entradas: exemplos artificiais definidos no teste e fixtures pytest quando utilizadas. Saídas: asserts e, quando necessário, arquivos em tmp_path; não altera dados reais.

## Dependências e integração

pytest e módulo features.py; dependências adicionais constam nos imports abaixo. Executar da raiz com o pacote instalado e extra dev.

Dependências internas detalhadas:

- [src/tcc_phishing/email_parser.py](../src/tcc_phishing/email_parser.py.md)
- [src/tcc_phishing/features.py](../src/tcc_phishing/features.py.md)
- [tests/test_email_parser.py](test_email_parser.py.md)

Imports encontrados (incluindo opcionais/locais): `__future__`, `tcc_phishing.email_parser`, `tcc_phishing.features`.

## Funções e classes

| Símbolo/assinatura atual | Responsabilidade |
|---|---|
| `test_extracts_offline_technical_signals() -> None` | Confere URLs/IP, formulário, senha, script, âncora, remetente e SPF sem rede. |

As assinaturas refletem o código refatorado. Argumentos, retornos e variáveis próprias têm anotações explícitas; Any fica documentado nas fronteiras dinâmicas e nos dados heterogêneos.

## Falhas, limites e reexecução

Falha de contrato gera assertion/error do pytest. Aprovação comprova apenas os cenários testados, não valida rótulos reais nem resultados científicos.

## Como executar

Execute a partir da raiz do projeto, em ambiente com o pacote instalado. Consulte os pré-requisitos acima antes de rodar operações que gravam arquivos. Exemplos com dados reais são instruções futuras, não comprovação de execução.

```powershell
python -m pytest tests/test_features.py
```

Consulte o [TODO](../../TODO.txt) para o estado da execução científica e próximos passos.
