from scripts.prepare_legitimate_mailbox import strip_quoted_history


def test_strips_quoted_reply_history():
    text = "Olá, segue a resposta.\n\nEm 1 de outubro, Fulano escreveu:\n> mensagem anterior"

    assert strip_quoted_history(text) == "Olá, segue a resposta."


def test_keeps_regular_message_lines():
    text = "Bom dia,\npreciso confirmar a reunião de amanhã."

    assert strip_quoted_history(text) == text
