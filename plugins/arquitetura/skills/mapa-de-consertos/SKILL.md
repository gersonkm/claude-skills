---
name: mapa-de-consertos
description: Conta, por função e por arquivo, quantas obras diferentes precisaram consertar o mesmo pedaço de código, a partir dos arquivos de achados das obras e do histórico do git, e aponta as áreas que passaram do limite. É o detector de "esta área pede refatoração". Use na retrospectiva de cada versão (é barato: um script, sem IA lendo código), quando alguém perguntar onde os consertos se acumulam, ou antes de começar uma obra numa área conhecida por dar trabalho. Pode rodar sem pedir licença; o que fazer com o resultado é decisão de quem usa.
argument-hint: "[--limite N] [--achados 'caminho/achados-*.md']"
---

# Mapa de consertos

Cada obra só enxerga os próprios achados. Quando a mesma área é consertada em obras diferentes, ninguém vê o padrão,
até alguém perguntar. Este mapa faz a pergunta toda vez.

**O sinal que ele mede:** o mesmo pedaço de código (uma função, um arquivo) mexido pelos consertos de várias obras
diferentes. É o sinal mais forte de que uma decisão está espalhada: várias partes decidem a mesma coisa de jeitos
diferentes, e cada conserto acerta uma e desacerta outra.

## O que o projeto precisa ter

- **Um arquivo de achados por obra** (por padrão, `docs/_ORGANIZAR/achados-*.md`), com os commits dos consertos citados
  em qualquer lugar do texto (o hash, de 7 a 40 caracteres). Um projeto que registra os achados noutro lugar passa o
  caminho em `--achados`.
- **O histórico do git** com esses commits.

Sem arquivo de achados, o mapa não tem o que contar. Diga isso a quem usa, em vez de inventar uma contagem por outro
caminho (os commits sozinhos não dizem a que obra cada conserto pertence).

## Como rodar

Na raiz do repositório:

```bash
python3 "${CLAUDE_PLUGIN_ROOT}/skills/mapa-de-consertos/scripts/mapa.py" --limite 3
```

- `--limite N`: quantas obras diferentes fazem uma função "passar do limite" (padrão 3).
- `--ignora 'docs/*,*.md'`: caminhos que não são código. **Tire também as páginas geradas a partir de outro arquivo**,
  senão cada conserto conta duas vezes (o fonte e a página gerada).
- `--json`: a mesma contagem em JSON, para guardar e comparar entre versões.

## Como ler o resultado

- **A função é a que contém o começo de cada trecho mudado** (pelo cabeçalho do diff do git). É uma aproximação boa para
  achar a área, e não uma contagem exata de linhas.
- **Arquivos de prova e de ferramenta também aparecem.** Uma prova consertada em várias obras é sinal de que ela depende
  da estrutura interna do código (recorta funções pelo nome, por exemplo), e isso também pede refatoração: a da prova.
- **O número é de obras, não de commits.** Dez commits na mesma obra contam uma vez.

## O que fazer com o resultado

1. Mostre a quem usa as áreas que passaram do limite, agrupadas pelo que o código faz (por exemplo, "as funções que
   abrem, gravam e salvam o projeto"), e não só a lista de nomes.
2. Para cada área, proponha o destino, sem decidir sozinho:
   - **uma obra vai mexer nela em breve:** a revisão de arquitetura (`/arquitetura:revisa <área>`) antes de construir;
   - **ela trava obras da fila:** uma obra própria de refatoração, que passa na frente;
   - **ninguém vai mexer nela:** anotar no plano do projeto ("refatorar antes da próxima obra que mexer aqui") e não
     refatorar agora. Refatorar uma área parada não traz ganho e quebra provas à toa.
3. Guarde a saída em `--json` junto da retrospectiva da versão, para a próxima comparar.
