---
name: revisa
description: Revisão de arquitetura de uma área do código. Uma IA com contexto limpo percorre a área procurando onde a mesma decisão está espalhada, onde um pedaço só repassa para outro e onde os defeitos ficam fora do alcance das provas; o resultado é uma página com as candidatas a refatorar, cada uma com o antes e o depois, e a escolhida segue para uma discussão de decisão. Use quando o mapa de consertos apontar a área e uma obra estiver para começar nela, quando a mesma causa voltar várias vezes numa obra, ou quando a pessoa pedir. É pesada: proponha e espere o OK antes de rodar.
argument-hint: "<área, módulo ou problema>"
---

# Revisão de arquitetura

**Área:** $ARGUMENTS

As IAs sabem as práticas de engenharia, mas não param para aplicá-las sem que alguém peça: resolvem o pedido da vez, e
"conserta este caso" vira um conserto para este caso. Esta revisão é o momento marcado para olhar a área inteira com uma
lente só: onde a complexidade está espalhada, e onde ela deveria estar concentrada.

## O vocabulário (use estes termos, e explique-os na primeira vez para quem lê)

- **Localidade:** uma mudança, um defeito e a prova dele ficam num lugar só. "Isto mudou o projeto?" decidido em três
  lugares é falta de localidade: cada conserto acerta um e desacerta outro.
- **Módulo fundo:** muito comportamento atrás de uma entrada pequena. **Módulo raso:** a entrada é quase tão complicada
  quanto o que está dentro; só repassa.
- **A entrada:** tudo o que quem usa o módulo precisa saber para usá-lo certo (a assinatura, mas também a ordem das
  chamadas, os erros, o que ele não faz). As provas devem passar pela mesma entrada que o código usa.
- **O teste da exclusão:** imagine apagar o pedaço. Se a complexidade some, ele só repassava. Se ela se espalha por quem o
  usa, ele valia o que custava.

## O caminho

### 1. Onde olhar

- Se a pessoa disse a área, é ela. Se não disse, rode o mapa de consertos (`/arquitetura:mapa-de-consertos`) e comece
  pelas áreas que passaram do limite.
- Leia o que o projeto já decidiu sobre a área (os documentos de decisão, o `CLAUDE.md`, a documentação viva): a revisão
  não reabre decisão registrada, a menos que o atrito seja forte o bastante para isso, e nesse caso diz explicitamente
  "contraria a decisão X, e vale reabrir porque...".
- Leia os arquivos de achados das obras que mexeram na área: os mecanismos que os revisores anotaram são a melhor pista.

### 2. Percorrer com contexto limpo

Mande um subagente (ou outra IA, se o projeto usa uma para leituras independentes) percorrer a área **sem a sua hipótese**:
passe a área, os arquivos de achados e as decisões, e não o que você acha que está errado. Peça que ele anote onde dói:

- onde entender um conceito exige pular entre muitos pedaços;
- onde a mesma decisão é tomada em mais de um lugar, de jeitos diferentes (e se os achados das obras nascem dessa
  diferença);
- onde um pedaço é raso (o teste da exclusão);
- onde uma função foi tirada só para ser testada, mas os defeitos ficam em quem a chama;
- onde as provas dependem da estrutura interna (recortam o código pelo nome) ou tiram a resposta certa da própria saída;
- o que a área não tem como provar pela entrada que ela tem hoje.

### 3. A página com as candidatas

Escreva uma página HTML num diretório temporário (fora do repositório), abra-a para a pessoa e diga o caminho. Para cada
candidata, um cartão com:

- **Onde:** os arquivos e as funções.
- **O problema:** o que dá errado hoje, com um caso real (de preferência um achado de obra, com o número).
- **A mudança:** em linguagem simples, o que passaria a morar num lugar só, e o que sairia.
- **O ganho:** em localidade (o que passa a se consertar num lugar só) e nas provas (o que passa a ser provado pela
  entrada).
- **Antes e depois:** um desenho lado a lado.
- **A força da recomendação:** forte, vale explorar, ou especulativa.

No fim, a candidata que você atacaria primeiro, e por quê. **Não desenhe a entrada nova ainda.** Pergunte qual candidata
a pessoa quer explorar.

### 4. A escolhida vira decisão

Com a candidata escolhida, siga para uma discussão de decisão (`/decisoes:discute`, se o plugin estiver instalado; senão,
a discussão do jeito que o projeto registra decisões): o alcance, o que muda para quem usa, a ordem com as outras obras e
o que conta como pronto. Se a pessoa recusar uma candidata por um motivo que valeria para a próxima revisão, ofereça
registrá-lo, para a revisão seguinte não sugerir a mesma coisa.

## O modelo e o raciocínio

- **A revisão do sistema inteiro usa o melhor modelo disponível e o raciocínio máximo**, no subagente e na outra IA, se
  houver. Ela acontece raramente e define semanas de trabalho: um erro de direção custa muito mais que a diferença de preço.
- **A revisão de uma área só usa o modelo e o raciocínio padrão.**
- **O desenho que sai da candidata escolhida** (a entrada nova do módulo, a regra única) também merece o melhor modelo e o
  raciocínio máximo: é ali que um desenho fraco vira rodadas de conserto sem fim.
- **Dois revisores independentes**, de modelos diferentes e sem ver um ao outro, quando a área vai virar uma obra grande: o
  que os dois acham pesa mais, e o que só um acha mostra o ponto cego do outro. Cada revisor lê a sua própria cópia do
  código, para uma sonda de um não mudar o que o outro lê.

## Proporção

- Uma revisão por área, não pelo código inteiro: o mapa diz onde vale.
- A refatoração que sai daqui só é feita quando uma obra vai mexer na área ou quando a área trava a fila. Área parada
  fica anotada, e não refatorada.
- Refatorar não é recuar no escopo: a candidata que tira uma garantia que o projeto combinou vai à pessoa, com os dois
  lados.
