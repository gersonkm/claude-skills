#!/usr/bin/env python3
"""Mapa de consertos: onde o mesmo pedaço de código foi consertado por obras diferentes.

Cada obra tem um arquivo de achados (por padrão, docs/_ORGANIZAR/achados-*.md) que cita os commits dos consertos
(hashes de 7 a 40 caracteres em qualquer lugar do texto). O script lê esses hashes, pergunta ao git que arquivos e
que funções cada commit mexeu (pelo cabeçalho dos trechos do diff, "@@ ... @@ função"), e conta, por arquivo e por
função, quantas obras diferentes precisaram mexer ali.

Uso:
  python3 mapa.py [--achados 'docs/_ORGANIZAR/achados-*.md'] [--limite 3] [--ignora 'docs/*,*.md'] [--json]

--ignora tira os caminhos que não são código (por padrão, docs/ e os .md, .json, .jsonl e .lock); páginas geradas a partir
de outro arquivo também devem sair, senão cada conserto conta duas vezes.

Sai com 0 sempre; a lista das áreas que passaram do limite vem no fim ("Passaram do limite"). Sem nenhum hash
encontrado, diz isso (o arquivo de achados pode citar os consertos de outro jeito).
"""
import argparse, fnmatch, glob, json, os, re, subprocess, sys
from collections import defaultdict

HASH = re.compile(r"(?<![0-9a-f])[0-9a-f]{7,40}(?![0-9a-f])")


def git(*args):
    return subprocess.run(["git", *args], capture_output=True, text=True).stdout


def commit_existe(h):
    return subprocess.run(["git", "cat-file", "-e", f"{h}^{{commit}}"], capture_output=True).returncode == 0


PALAVRAS = {"if", "for", "while", "switch", "catch", "try", "else", "return", "test", "it", "describe", "node", "await",
            "async", "new", "do", "with", "case", "const", "let", "var", "function", "class", "export", "import"}
DEFINICOES = [
    re.compile(r"\bfunction\*?\s+([A-Za-z_$][\w$]*)"),                       # function nome(
    re.compile(r"\b(?:const|let|var)\s+([A-Za-z_$][\w$]*)\s*=\s*(?:async\s*)?(?:function|\(|[A-Za-z_$][\w$]*\s*=>)"),
    re.compile(r"\bdef\s+([A-Za-z_]\w*)"),                                       # Python
    re.compile(r"\bfun\s+(?:[\w.<>]+\.)?([A-Za-z_]\w*)"),                      # Kotlin
    re.compile(r"\bclass\s+([A-Za-z_$][\w$]*)"),
    re.compile(r"^\s*(?:async\s+)?([A-Za-z_$][\w$]*)\s*\([^)]*\)\s*\{"),       # método nome(...) {
]


def nome_da_funcao(contexto):
    """O nome da função do cabeçalho do trecho do diff, ou None quando o cabeçalho não traz uma definição."""
    for r in DEFINICOES:
        m = r.search(contexto)
        if m and m.group(1) not in PALAVRAS:
            return m.group(1)
    return None


def toques(h, ignora):
    """Os arquivos e as funções que o commit mexeu."""
    arquivos, funcoes = set(), set()
    atual = None
    for linha in git("show", "--no-color", "-U0", "--format=", h).splitlines():
        if linha.startswith("+++ b/"):
            atual = linha[6:]
            if any(fnmatch.fnmatch(atual, p) for p in ignora):
                atual = None
            else:
                arquivos.add(atual)
        elif linha.startswith("@@") and atual:
            partes = linha.split("@@")
            contexto = partes[2].strip() if len(partes) > 2 else ""
            nome = nome_da_funcao(contexto)
            if nome:
                funcoes.add(f"{atual} · {nome}")
    return arquivos, funcoes


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--achados", default="docs/_ORGANIZAR/achados-*.md")
    ap.add_argument("--limite", type=int, default=3)
    ap.add_argument("--ignora", default="docs/*,*.md,*.json,*.jsonl,*.lock")
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args()
    ignora = [p for p in a.ignora.split(",") if p]

    obras = {}
    for f in sorted(glob.glob(a.achados)):
        texto = open(f, encoding="utf-8").read()
        hashes = {h for h in HASH.findall(texto) if commit_existe(h)}
        if hashes:
            obras[os.path.basename(f)] = hashes
    if not obras:
        print(f"Nenhum commit citado nos arquivos de achados ({a.achados}). Eles podem citar os consertos de outro jeito.")
        return

    por_arquivo, por_funcao = defaultdict(set), defaultdict(set)
    for obra, hashes in obras.items():
        for h in hashes:
            arquivos, funcoes = toques(h, ignora)
            for x in arquivos:
                por_arquivo[x].add(obra)
            for x in funcoes:
                por_funcao[x].add(obra)

    def tabela(d):
        return sorted(((len(v), k, sorted(v)) for k, v in d.items()), key=lambda t: (-t[0], t[1]))

    funcoes = tabela(por_funcao)
    arquivos = tabela(por_arquivo)
    acima = [t for t in funcoes if t[0] >= a.limite]
    if a.json:
        print(json.dumps({"obras": len(obras), "limite": a.limite,
                          "funcoes": [{"obras": n, "onde": k, "quais": q} for n, k, q in funcoes],
                          "arquivos": [{"obras": n, "onde": k, "quais": q} for n, k, q in arquivos],
                          "acima": [k for _, k, _ in acima]}, ensure_ascii=False, indent=1))
        return
    print(f"# Mapa de consertos\n\n{len(obras)} obras com commits citados nos arquivos de achados.\n")
    print("## Funções mexidas por mais obras\n\n| Obras | Função | Quais |\n|---:|---|---|")
    for n, k, q in funcoes[:25]:
        print(f"| {n} | `{k}` | {', '.join(q)} |")
    print("\n## Arquivos mexidos por mais obras\n\n| Obras | Arquivo |\n|---:|---|")
    for n, k, _ in arquivos[:15]:
        print(f"| {n} | `{k}` |")
    print(f"\n## Passaram do limite ({a.limite} obras)\n")
    print("\n".join(f"- `{k}` ({n} obras)" for n, k, _ in acima) or "Nenhuma.")


if __name__ == "__main__":
    sys.exit(main())
