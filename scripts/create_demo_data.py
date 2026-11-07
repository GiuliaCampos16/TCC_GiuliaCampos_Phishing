"""Cria e-mails sintéticos inofensivos para testar o software de ponta a ponta.

Essas mensagens não representam uma amostra científica e nunca devem aparecer
nas tabelas de resultados do TCC. Todas as URLs usam o domínio reservado
``example.invalid``.
"""

from __future__ import annotations

from typing import Any

# Any fica restrito a dados heterogêneos e às interfaces dinâmicas de terceiros.


import argparse
from email.message import EmailMessage
from logging import Logger
from pathlib import Path

from tcc_phishing.logging_utils import (
    get_logger,
    run_logged_script,
    warn_before_overwrite,
)

LOGGER: Logger = get_logger("scripts.create_demo_data")


LEGITIMATE: list[tuple[str, str]] = [
    (
        "Reunião do projeto",
        "Nossa reunião será terça-feira às quinze horas na sala do laboratório.",
    ),
    (
        "Material da disciplina",
        "Segue o resumo da aula sobre redes para estudarmos antes da prova.",
    ),
    (
        "Ata semanal",
        "A ata registra as decisões da equipe e os prazos combinados para esta semana.",
    ),
    (
        "Seminário acadêmico",
        "O seminário de pesquisa ocorrerá no auditório e terá entrada gratuita.",
    ),
    (
        "Revisão do artigo",
        "Enviei meus comentários sobre a introdução e a metodologia do artigo.",
    ),
    (
        "Horário de orientação",
        "Podemos conversar sobre o trabalho na quarta-feira depois da aula.",
    ),
    (
        "Bibliografia recomendada",
        "Encontrei três livros de segurança da informação disponíveis na biblioteca.",
    ),
    (
        "Confirmação de inscrição",
        "Sua inscrição no evento da universidade foi registrada corretamente.",
    ),
    (
        "Calendário do laboratório",
        "O laboratório ficará reservado para a turma durante a atividade prática.",
    ),
    (
        "Lista de exercícios",
        "A nova lista possui questões de classificação e processamento de texto.",
    ),
    (
        "Relatório mensal",
        "Os resultados do projeto estão descritos no relatório revisado pela equipe.",
    ),
    (
        "Convite para defesa",
        "A defesa pública acontecerá sexta-feira no campus e todos estão convidados.",
    ),
    (
        "Dúvida sobre o código",
        "Você poderia explicar a função que separa os exemplos de treinamento?",
    ),
    (
        "Empréstimo renovado",
        "A biblioteca confirmou a renovação solicitada no portal institucional.",
    ),
    (
        "Manutenção programada",
        "O sistema acadêmico terá manutenção no domingo conforme aviso oficial.",
    ),
    (
        "Entrega do trabalho",
        "Recebi o arquivo da disciplina e farei a correção durante a próxima semana.",
    ),
    (
        "Grupo de estudos",
        "Vamos discutir métricas de avaliação no encontro do grupo amanhã.",
    ),
    (
        "Pesquisa de opinião",
        "A coordenação convidou os estudantes a responder uma pesquisa voluntária.",
    ),
]

PHISHING: list[tuple[str, str]] = [
    (
        "Conta bloqueada",
        "Urgente: confirme sua senha no endereço https://conta.example.invalid/verificar para evitar bloqueio.",
    ),
    (
        "Pagamento pendente",
        "Existe uma cobrança atrasada. Clique em https://fatura.example.invalid e pague agora.",
    ),
    (
        "Prêmio exclusivo",
        "Você ganhou um prêmio. Informe CPF e dados bancários para receber o benefício.",
    ),
    (
        "Atualização obrigatória",
        "Sua conta expira hoje. Acesse https://login.example.invalid e atualize seus dados.",
    ),
    (
        "Entrega interrompida",
        "Sua encomenda foi retida. Pague a taxa pelo formulário indicado imediatamente.",
    ),
    (
        "Aviso da diretoria",
        "Por ordem da diretoria, responda esta mensagem com o código recebido no celular.",
    ),
    (
        "Falha de segurança",
        "Detectamos acesso suspeito. Confirme usuário e senha para proteger sua conta.",
    ),
    (
        "Reembolso disponível",
        "Solicite o reembolso agora preenchendo seus dados no link https://valor.example.invalid.",
    ),
    (
        "Documento confidencial",
        "Abra o anexo executável para consultar o documento urgente enviado pelo setor.",
    ),
    (
        "Boleto atualizado",
        "O boleto anterior venceu. Utilize apenas o novo pagamento anexado nesta mensagem.",
    ),
    (
        "Recadastramento",
        "Seu cadastro será cancelado se os dados pessoais não forem enviados ainda hoje.",
    ),
    (
        "Convocação judicial",
        "Evite penalidades abrindo imediatamente o arquivo desta suposta intimação.",
    ),
    (
        "Caixa postal cheia",
        "Sua caixa será desativada. Valide a senha em https://correio.example.invalid.",
    ),
    (
        "Transferência recusada",
        "Confirme o token bancário para liberar uma transferência que está bloqueada.",
    ),
    (
        "Benefício aprovado",
        "Seu benefício foi aprovado e exige o envio imediato de CPF e número da conta.",
    ),
    (
        "Suporte técnico",
        "A equipe técnica solicita que você instale o programa anexado para corrigir a falha.",
    ),
    (
        "Nota fiscal",
        "Consulte a nota fiscal no endereço https://arquivo.example.invalid antes que seja removida.",
    ),
    (
        "Alerta final",
        "Última oportunidade: regularize sua conta agora ou perderá o acesso permanentemente.",
    ),
]


def write_eml(path: Path, subject: str, body: str, index: int, phishing: bool) -> None:
    message: EmailMessage[Any, Any] = EmailMessage()
    message["Subject"] = subject
    if phishing:
        message["From"] = "Suporte <aviso@remetente.example>"
    else:
        message["From"] = "Colega <colega@universidade.example>"

    message["To"] = "Estudante <estudante@exemplo.example>"
    message["Message-ID"] = f"<demo-{int(phishing)}-{index}@example.invalid>"
    if phishing:
        message["Authentication-Results"] = (
            "mx.example; spf=fail; dkim=fail; dmarc=fail"
        )
    else:
        message["Authentication-Results"] = (
            "mx.example; spf=pass; dkim=pass; dmarc=pass"
        )

    message.set_content(body)
    warn_before_overwrite(path, LOGGER)
    path.write_bytes(message.as_bytes())


def main() -> None:
    parser: argparse.ArgumentParser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=Path("data/demo/raw"))
    args: argparse.Namespace = parser.parse_args()
    phishing: bool
    examples: list[tuple[str, str]]
    folder: str
    for folder, examples, phishing in (
        ("legitimate", LEGITIMATE, False),
        ("phishing", PHISHING, True),
    ):
        destination: Path = args.output / folder
        destination.mkdir(parents=True, exist_ok=True)
        body: str
        subject: str
        index: int
        for index, (subject, body) in enumerate(examples, start=1):
            write_eml(
                destination / f"message-{index:02d}.eml", subject, body, index, phishing
            )

    LOGGER.info("Geradas %s mensagens sintéticas.", len(LEGITIMATE) + len(PHISHING))
    print(
        f"Criadas {len(LEGITIMATE) + len(PHISHING)} mensagens sintéticas em {args.output}"
    )
    print("Uso exclusivo para demonstração; não incluir nos resultados do TCC.")


if __name__ == "__main__":
    run_logged_script(main, LOGGER)
