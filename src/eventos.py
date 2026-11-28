"""Dados das situações de escolha do jogo (usadas em src/jogo.py)."""

# Cada situação é um dicionário:
#   texto   -> a situação mostrada ao jogador
#   opcoes  -> as três opções (0 = sem IA, 1 = IA e conferir, 2 = IA sem conferir)
#   ia_erra -> True se a IA erra nessa situação
#   x_rel   -> posição do ponto de escolha na tela (0.0 a 1.0 da largura)
ESCOLHAS = [
    {
        "texto": "Trabalho de cálculo para amanhã. O que fazer?",
        "opcoes": [
            "Resolver sozinho",
            "Usar a IA e conferir a resposta",
            "Copiar a resposta da IA",
        ],
        "ia_erra": True,
        "x_rel": 0.6,
    },
    {
        "texto": "Preciso de fontes para um seminário. E agora?",
        "opcoes": [
            "Pesquisar em livros e artigos",
            "Pedir fontes à IA e conferir cada uma",
            "Usar as fontes da IA sem conferir",
        ],
        "ia_erra": True,
        "x_rel": 0.8,
    },
    {
        "texto": "Resumo de um capítulo para a prova.",
        "opcoes": [
            "Ler e resumir com minhas palavras",
            "Pedir resumo à IA e comparar com o livro",
            "Decorar o resumo da IA",
        ],
        "ia_erra": False,
        "x_rel": 0.4,
    },
    {
        "texto": "Uma foto de enchente viralizou no grupo da turma.",
        "opcoes": [
            "Procurar a fonte antes de compartilhar",
            "Perguntar à IA e confirmar em sites confiáveis",
            "Compartilhar porque a IA disse que é real",
        ],
        "ia_erra": True,
        "x_rel": 0.5,
    },
    {
        "texto": "A IA indicou só vagas de estágio de um tipo.",
        "opcoes": [
            "Pesquisar outras vagas por conta própria",
            "Usar a lista da IA e comparar com outras vagas",
            "Me candidatar só às vagas da IA",
        ],
        "ia_erra": True,
        "x_rel": 0.7,
    },
    {
        "texto": "Um app de estudos com IA pede acesso aos seus contatos.",
        "opcoes": [
            "Recusar e estudar de outro jeito",
            "Ler a política e liberar só o necessário",
            "Aceitar tudo sem ler",
        ],
        "ia_erra": True,
        "x_rel": 0.3,
    },
    {
        "texto": "A IA escreveu a introdução do seu TCC, com citações.",
        "opcoes": [
            "Escrever a introdução sozinho",
            "Usar o texto como rascunho e conferir cada citação",
            "Colar o texto da IA no TCC",
        ],
        "ia_erra": True,
        "x_rel": 0.6,
    },
]