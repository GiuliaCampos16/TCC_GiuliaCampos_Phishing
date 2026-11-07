"""Rótulos fracos para apoiar a análise linguística manual.

Os padrões não substituem anotação humana e não entram automaticamente no
classificador. Eles servem para selecionar exemplos e produzir estatísticas
descritivas auditáveis.
"""

from __future__ import annotations


import re

PATTERNS: dict[str, tuple[str, ...]] = {
    "persuasao_urgencia": (
        r"\burgente\b",
        r"\bimediat[oa]\b",
        r"\bagora\b",
        r"\bhoje\b",
        r"\bultim[oa]\s+(?:aviso|chance|oportunidade)\b",
        r"\bprazo\b",
    ),
    "persuasao_medo_ameaca": (
        r"\bbloquead[oa]\b",
        r"\bsuspens[ao]\b",
        r"\bcancelad[oa]\b",
        r"\bmulta\b",
        r"\bpreju[ií]zo\b",
        r"\binvas[aã]o\b",
    ),
    "persuasao_autoridade": (
        r"\bbanco\b",
        r"\breceita\s+federal\b",
        r"\bpol[ií]cia\b",
        r"\bminist[eé]rio\b",
        r"\bsuporte\b",
        r"\bseguran[cç]a\b",
    ),
    "persuasao_beneficio": (
        r"\bpr[eê]mio\b",
        r"\bbenef[ií]cio\b",
        r"\bpontos?\b",
        r"\bpromo[cç][aã]o\b",
        r"\bganh(?:ou|ador|e)\b",
        r"\breembolso\b",
    ),
    "acao_clicar": (
        r"\bclique\b",
        r"\bacesse\b",
        r"\bentre\s+no\s+(?:site|link)\b",
        r"<URL>",
    ),
    "acao_abrir_anexo": (r"\banexo\b", r"\bbaixe\b", r"\bdownload\b", r"\barquivo\b"),
    "acao_responder": (
        r"\bresponda\b",
        r"\bretorne\b",
        r"\benvie\s+(?:por|este)\s+e-?mail\b",
    ),
    "acao_pagar": (r"\bpague\b", r"\bpix\b", r"\bboleto\b", r"\btransfer[eê]ncia\b"),
    "acao_fornecer_dados": (
        r"\bsenha\b",
        r"\bc[oó]digo\b",
        r"\bcpf\b",
        r"\bcart[aã]o\b",
        r"\bdados?\s+(?:pessoais|banc[aá]rios)\b",
        r"\bconfirme\s+(?:seus?|os)\s+dados\b",
    ),
}


def detect_patterns(text: str) -> dict[str, int]:
    lowered: str = (text or "").casefold()
    detected: dict[str, int] = {}
    name: str
    expressions: tuple[str, ...]
    pattern: str

    for name, expressions in PATTERNS.items():
        detected[name] = 0
        for pattern in expressions:
            if re.search(pattern, lowered, flags=re.IGNORECASE):
                detected[name] = 1
                break

    return detected
