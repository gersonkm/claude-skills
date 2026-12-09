# arquitetura

Acha onde o código pede refatoração e ajuda a decidir o que fazer.

```
/plugin install arquitetura --marketplace gersonkm/claude-skills
```

As IAs sabem as práticas de engenharia, mas raramente param para aplicá-las sozinhas: resolvem o pedido da vez, e
"conserta este caso" vira um conserto para este caso. Com o tempo, a mesma decisão ("isto mudou o projeto?", "esta peça
bate?") passa a ser tomada em vários lugares, de jeitos diferentes, e cada conserto acerta um lugar e desacerta outro. Este
plugin marca o momento de olhar para isso.

## As skills

- **`/arquitetura:mapa-de-consertos`**: conta, por função e por arquivo, quantas obras diferentes precisaram consertar o
  mesmo pedaço de código, a partir dos arquivos de achados das obras e do histórico do git, e aponta as áreas que passaram
  do limite. É um script, barato: feito para rodar sozinho na retrospectiva de cada versão.
- **`/arquitetura:revisa <área>`**: uma IA com contexto limpo percorre a área apontada e entrega uma página com as
  candidatas a refatorar, cada uma com o problema, a mudança, o ganho e o antes e o depois; a escolhida segue para uma
  discussão de decisão (o plugin `decisoes`, se estiver instalado). É pesada: a IA propõe e espera o OK.

## Quando cada uma entra

- **Detectar, sempre sozinho:** o mapa roda na retrospectiva de cada versão.
- **Revisar, proposto e com o OK de quem usa:** quando uma obra vai começar numa área que o mapa apontou, quando a mesma
  causa volta várias vezes numa obra, ou quando a pessoa pedir.
- **Refatorar, só quando vale:** quando uma obra vai mexer na área ou quando a área trava a fila. Área parada fica anotada
  no plano, e não refatorada.

## O que o projeto precisa ter

Um arquivo de achados por obra (por padrão, `docs/_ORGANIZAR/achados-*.md`), com os commits dos consertos citados no
texto. É a convenção do plugin `decisoes` e de quem registra as rodadas de revisão de cada obra. Sem ele, o mapa não tem o
que contar, e a revisão parte só da área que a pessoa indicar.

## Inspiração

A ideia de uma skill de papel para a arquitetura veio da `improve-codebase-architecture`, de Matt Pocock
(<https://github.com/mattpocock/skills>), e do vocabulário dela (módulo fundo, entrada, localidade, teste da exclusão).
O mapa de consertos e a ligação com os arquivos de achados são próprios.
