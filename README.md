# Prompt de Formatura

Projeto final da disciplina de Introdução a Algoritmos/Programação, desenvolvido com Python e Pygame.
Tema: **Inteligência Artificial no Cotidiano: Aplicações e Uso Responsável**.

## Integrantes do grupo

* Bernardo Henrique (GitHub: Bernardoh1)

## Descrição do jogo

Jogo 2D visto de cima, inspirado no jogo mobile "A Vida é um Jogo" (escolhas que definem o desfecho), mas passado só na fase da faculdade. O jogador controla uma estudante que anda por uma sala de aula. Pelo cenário há **livros** para coletar e um **robô** que representa a IA. Quando a estudante chega perto do robô, surge uma situação do dia a dia universitário, com três opções de como agir, e o jogador escolhe uma delas.

Algumas respostas da IA parecem corretas, mas estão erradas, inventadas ou incompletas, e o jogador não é avisado. Quem confia cegamente ganha nota rápido, mas aumenta um indicador **escondido** de dependência da IA. Só no final, a tela mostra esse indicador, e ele define o desfecho da personagem.

## Objetivo do jogador

Chegar à formatura com o melhor desempenho possível, equilibrando nota e aprendizado de verdade. O jogador precisa decidir quando confiar na IA e quando conferir o que ela respondeu.

## Regras do jogo

* A partida tem **7 situações** de escolha. Depois de decidir uma, o robô vai para o ponto da próxima.
* A estudante começa com **nota 70**, conhecimento 0 e dependência da IA 0.
* Efeito de cada opção:

| Tipo de opção | Nota | Conhecimento | Dependência da IA |
|---|---|---|---|
| Resolver por conta própria | +5 | +3 | 0 |
| Usar a IA e conferir o resultado | +8 | +3 | 0 |
| Usar a IA sem conferir, e ela **errou** | −10 | 0 | +2 |
| Usar a IA sem conferir, e ela **acertou** | +10 | 0 | +2 |

* A nota fica sempre entre 0 e 100. A dependência da IA **não aparece** durante o jogo.
* **Livros:** 3 livros aparecem no início e 2 novos surgem depois de cada escolha. Cada livro coletado dá +1 de conhecimento e +10 pontos.
* **Pontuação final** = nota + 5 × conhecimento − 3 × dependência (mínimo 0) + pontos dos livros.
* **Desfecho:**
  * **Final bom:** dependência abaixo de 2 e nota de 50 ou mais;
  * **Final intermediário:** dependência de 2 ou 3;
  * **Final ruim:** dependência de 4 ou mais, ou nota abaixo de 50.
* O melhor resultado é salvo como **recorde** em `data/recorde.txt` e aparece na tela durante o jogo.

## Controles

* **Setas:** andar (cima, baixo, esquerda e direita)
* **ENTER:** decidir, quando a estudante estiver perto do robô
* **Teclas 1, 2 e 3:** escolher uma das opções
* **R:** jogar de novo, na tela final
* **ESC:** sair do jogo

## Uso responsável de IA no jogo (integração com o tema)

O tema muda as regras do jogo, e não só o visual:

* **Confiabilidade e análise crítica:** em cada situação existe um marcador (`ia_erra`) que diz se a IA errou. Conferir a resposta evita a penalidade, e copiar sem conferir pode derrubar a nota.
* **Dependência escondida:** usar a IA sem conferir aumenta a dependência, mesmo quando a resposta estava certa. O jogador só descobre as consequências no final.
* **Situações baseadas em casos reais do cotidiano:**

| Situação | Aspecto trabalhado |
|---|---|
| Lista de cálculo para amanhã e uma integral travada | Respostas erradas apresentadas com confiança |
| Referências para um trabalho em grupo | Referências e links inventados pela IA |
| Prova sobre um capítulo longo | Comparar o resumo da IA com o material original |
| Post com suposta imagem real no grupo da turma | Conteúdo falso ou manipulado |
| Vagas de estágio de uma única área | Vieses e limites das recomendações |
| Assistente de estudos que pede acesso total a arquivos e contatos | Privacidade e permissões |
| TCC com citações prontas geradas pela IA | Autoria, plágio e citações inventadas |

A IA do jogo é **simulada** com condicionais, listas e dicionários, sem uso de modelos reais.

## Estrutura do projeto

```
main.py                ponto de entrada do jogo
src/
  config.py            tamanho da tela, FPS e título
  jogo.py              loop principal, desenho, controles e telas
  eventos.py           as 7 situações de escolha (lista de dicionários)
  funcoes.py           regras do jogo: aplicar escolha, calcular final, colisão
  recorde.py           pontuação final e leitura/gravação do recorde
  animacao.py          escolha do quadro de animação da estudante
  texto.py             quebra de mensagens e do painel de escolha em linhas
assets/
  imagens/             estudante (quadros por direção), robô, livro e cenário
  sons/                efeitos sonoros (opcionais)
data/
  recorde.txt          maior pontuação salva
tests/                 testes com pytest
docs/                  proposta e documentação
```

A lógica que não depende do Pygame (regras, pontuação, recorde, animação e quebra de texto) fica em módulos separados para poder ser testada sem abrir a janela do jogo.

## Conceitos da disciplina aplicados

* **Variáveis, condicionais e laços:** estado da partida, regras de escolha, loop principal;
* **Listas, dicionários e tuplas:** situações (`ESCOLHAS`), estado do jogador, livros, cores e posições;
* **Funções e modularização:** código dividido em módulos, com docstrings;
* **Arquivos:** leitura e gravação do recorde em `data/recorde.txt`;
* **Documentação e testes:** este README, `docs/proposta.MD` e testes com `pytest`.

## Como executar o projeto

1. Clonar o repositório

```
git clone https://github.com/Bernardoh1/prompt-de-formatura.git
cd prompt-de-formatura
pip install -r requirements.txt
python main.py
```

## Como executar os testes

```
python -m pytest
```

Os testes cobrem as regras das escolhas e dos finais, a pontuação e o recorde, a escolha dos quadros de animação e a quebra de texto.

## Recursos externos utilizados

* **Pygame**: biblioteca usada para a janela, o desenho e os controles do jogo.
* **Template da disciplina** (ICEI PUC Minas): estrutura inicial de pastas e arquivos, e spritesheet em `assets/imagens/spritesheet.bmp`, que não é mais usado pelo jogo atual.
* **Imagens da estudante, do robô da IA e do livro** (`assets/imagens/`): geradas com o Gemini (Google) a partir de prompts do autor, depois recortadas e com o fundo removido por código.
* **Efeitos sonoros** (`assets/sons/`), do [Freesound](https://freesound.org), todos sob a licença [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/):
  * `complete_level.wav`: "Level complete (Pixel SFX Free)", de heyheytheree. https://freesound.org/people/heyheytheree/sounds/871901/
  * `escolha.wav`: "Select (Dialogue Blips Free)", de heyheytheree. https://freesound.org/people/heyheytheree/sounds/873081/
  * `livro.wav`: "SFX_Pickup_59.wav", de jalastram. https://freesound.org/people/jalastram/sounds/386586/
* **Cenário da sala de aula** (`assets/imagens/`): [informar a origem e a licença].

## Decisões técnicas

* **Visão de cima, com movimento nas 4 direções:** o escopo foi reduzido (uma sala de aula, sem pulo) para dar atenção à mecânica de escolhas e ao tema.
* **Situações em uma lista de dicionários** (`eventos.py`): para acrescentar uma situação nova basta incluir um item, sem mexer no loop do jogo.
* **Dependência escondida até o final:** o jogador sente o risco de confiar na IA sem ver um número que o oriente.
* **Lógica separada do Pygame:** facilita escrever testes sem abrir a janela.
* **Imagens e sons opcionais:** se algum arquivo faltar, o jogo usa uma imagem simples no lugar e continua funcionando.
* **Recorde em arquivo de texto:** um número inteiro simples, fácil de ler e de zerar.

## Limitações e melhorias possíveis

* Só existe uma cena (a sala de aula). A ideia original previa outras, como biblioteca, laboratório e estágio.
* Pulo e plataformas ainda não foram implementados.
* A IA é simulada: os erros dela vêm de um marcador em cada situação.