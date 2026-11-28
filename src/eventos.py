"""Dados das situações de escolha do jogo (usadas em src/jogo.py)."""

# Cada situação é um dicionário:
#   texto   -> a situação mostrada ao jogador
#   opcoes  -> as três opções (0 = sem IA, 1 = IA e conferir, 2 = IA sem conferir)
#   ia_erra -> True se a IA erra nessa situação
#   x_rel   -> posição do ponto de escolha na tela (0.0 a 1.0 da largura)
ESCOLHAS = [
    {
        "texto": "A lista de exercícios de cálculo vence amanhã e você travou numa integral.",
        "opcoes": [
            "Revisar as anotações e tentar resolver sozinho",
            "Pedir o passo a passo à IA e refazer conferindo",
            "Copiar a resposta final da IA e entregar",
        ],
        "ia_erra": True,
        "x_rel": 0.6,
    },
    {
        "texto": "Você precisa de referências confiáveis para um trabalho em grupo.",
        "opcoes": [
            "Buscar artigos e livros direto nas bases da faculdade",
            "Pedir indicações à IA e checar cada autor e link",
            "Colocar as referências que a IA sugeriu sem checar",
        ],
        "ia_erra": True,
        "x_rel": 0.8,
    },
    {
        "texto": "A prova de amanhã cobre um capítulo longo e o tempo está curto.",
        "opcoes": [
            "Ler o capítulo e anotar os pontos principais",
            "Gerar um resumo na IA e comparar com o material",
            "Decorar o resumo da IA sem abrir o texto",
        ],
        "ia_erra": False,
        "x_rel": 0.4,
    },
    {
        "texto": "Circulou no grupo da turma um post com suposta imagem real.",
        "opcoes": [
            "Verificar em veículos jornalísticos antes de repassar",
            "Consultar a IA e confirmar em fontes oficiais",
            "Encaminhar logo porque a IA disse que procede",
        ],
        "ia_erra": True,
        "x_rel": 0.5,
    },
    {
        "texto": "A IA só listou vagas de estágio em uma única área que você mal explorou.",
        "opcoes": [
            "Procurar vagas variadas por conta própria",
            "Usar a sugestão da IA e ampliar a busca em outras áreas",
            "Enviar currículo apenas para o que a IA indicou",
        ],
        "ia_erra": True,
        "x_rel": 0.7,
    },
    {
        "texto": "Um assistente de estudos pede permissão total aos seus arquivos e contatos.",
        "opcoes": [
            "Negar a permissão e estudar por outros meios",
            "Revisar as permissões e liberar só o estritamente necessário",
            "Clicar em aceitar tudo para usar rápido",
        ],
        "ia_erra": True,
        "x_rel": 0.3,
    },
    {
        "texto": "O prazo do TCC está apertado e a IA gerou um parágrafo com citações prontas.",
        "opcoes": [
            "Redigir o texto com a sua própria análise",
            "Usar como apoio e conferir cada citação no original",
            "Colar o texto pronto da IA direto no TCC",
        ],
        "ia_erra": True,
        "x_rel": 0.6,
    },
]