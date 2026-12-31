#!/usr/bin/env python3
"""Valida estrutura, rastreabilidade e tamanho de um brain.

Uso:
    python3 validar_brain.py <pasta-do-brain> [--nivel enxuto|padrao|completo]

Aceita tanto ``CLAUDE.md`` (padrão Claude Code) quanto ``AGENTS.md`` (múltiplos
agentes) como arquivo de entrada na raiz ou em diretório ancestral (sub-brains).
Sai com código 1 se houver erros. Avisos (inclusive os de tamanho e drift) não
alteram o código de saída. Usa apenas a biblioteca padrão.
"""

import argparse
import re
import sys
from pathlib import Path

CHARS_POR_TOKEN: float = 3.6
LIMITE_CAMADA_FIXA_TOKENS: int = 800
LIMITE_REQUISITOS_ATIVOS: int = 25
LIMITE_TAREFAS: int = 30

NUCLEO: dict[str, list[str]] = {
    "enxuto": ["index.md", "principios.md", "spec.md", "tarefas.md", "decisoes.md"],
    "padrao": [
        "index.md",
        "contexto.md",
        "principios.md",
        "spec.md",
        "plano.md",
        "tarefas.md",
        "decisoes.md",
    ],
}
NUCLEO["completo"] = NUCLEO["padrao"]

ARQUIVOS_ENTRADA: tuple[str, ...] = ("CLAUDE.md", "AGENTS.md")
ARQUIVOS_TAREFAS: tuple[str, ...] = ("tarefas.md", "tarefas-concluidas.md")
CHAVE_TABELA: dict[str, str] = {"D": "D", "Q": "Q", "S": "S"}

ID_ANY: re.Pattern[str] = re.compile(r"\b(RNF|RF|T|P|D|Q|S)-(\d{3,})\b")
REQ_HEAD: re.Pattern[str] = re.compile(r"^###\s+((?:RNF|RF)-\d{3,})\b")
TASK_LINE: re.Pattern[str] = re.compile(r"^\s*-\s*\[([ x~\-])\]\s+(T-\d{3,})\b(.*)$")
PRINC_LINE: re.Pattern[str] = re.compile(r"^\s*-\s+(P-\d{3,})\b(.*)$")
TABLE_ID: re.Pattern[str] = re.compile(r"^\|\s*((?:D|Q|S)-\d{3,})\s*\|")
MAPA_ROW: re.Pattern[str] = re.compile(r"^\|\s*((?:RNF|RF)-\d{3,})\s*\|")
HEADING: re.Pattern[str] = re.compile(r"^#{1,3}\s")
SUBBRAIN_REF_RE: re.Pattern[str] = re.compile(r"brain-(?:<[^>]+>|\w[\w-]*)/index\.md")
INLINE_CODE_RE: re.Pattern[str] = re.compile(r"(`+)(?:(?!\1)[^\n])*?\1")
MD_LINK_RE: re.Pattern[str] = re.compile(r"\[[^\]]*\]\(([^)\n]+)\)")
FENCE_RE: re.Pattern[str] = re.compile(r"^\s*(`{3,}|~{3,})")


def tokens(texto: str) -> int:
    """Estima a quantidade de tokens de um texto em português.

    Args:
        texto (str): Conteúdo a medir.

    Returns:
        int: Total aproximado de tokens.
    """
    return round(len(texto) / CHARS_POR_TOKEN)


def detectar_nivel(brain: Path) -> str:
    """Detecta o nível do brain pela estrutura de arquivos.

    Args:
        brain (Path): Pasta do brain.

    Returns:
        str: Um de ``enxuto``, ``padrao`` ou ``completo``.
    """
    if (brain / "funcionalidades").is_dir():
        return "completo"
    if (brain / "plano.md").exists() or (brain / "contexto.md").exists():
        return "padrao"
    return "enxuto"


def ler(caminho: Path) -> str:
    """Lê um arquivo UTF-8 inteiro.

    Args:
        caminho (Path): Caminho do arquivo.

    Returns:
        str: Conteúdo do arquivo.
    """
    return caminho.read_text(encoding="utf-8")


def blocos_requisito(texto: str) -> dict[str, list[str]]:
    """Extrai blocos de requisitos ``### RF-###`` e ``### RNF-###``.

    Args:
        texto (str): Conteúdo de ``spec.md``.

    Returns:
        dict[str, list[str]]: Mapa de ID para as linhas do bloco.
    """
    blocos: dict[str, list[str]] = {}
    atual: str | None = None
    linhas: list[str] = []
    for linha in texto.splitlines():
        encontrado = REQ_HEAD.match(linha)
        if encontrado:
            if atual is not None:
                blocos[atual] = linhas
            atual = encontrado.group(1)
            linhas = []
        elif HEADING.match(linha) and atual is not None:
            blocos[atual] = linhas
            atual = None
            linhas = []
        elif atual is not None:
            linhas.append(linha)
    if atual is not None:
        blocos[atual] = linhas
    return blocos


def campo(linhas: list[str], nome: str) -> str | None:
    """Lê um campo ``- Nome: valor`` dentro de um bloco de requisito.

    Args:
        linhas (list[str]): Linhas do bloco.
        nome (str): Nome do campo sem dois-pontos.

    Returns:
        str | None: Valor encontrado ou ``None``.
    """
    padrao = re.compile(rf"^\s*-\s*{nome}:\s*(.*)$", re.IGNORECASE)
    for linha in linhas:
        encontrado = padrao.match(linha)
        if encontrado:
            return encontrado.group(1).strip()
    return None


def secao(texto: str, titulo: str) -> list[str] | None:
    """Retorna as linhas de uma seção ``## <titulo>`` até a próxima ``##``.

    Args:
        texto (str): Conteúdo Markdown.
        titulo (str): Expressão regular do título da seção.

    Returns:
        list[str] | None: Linhas da seção ou ``None`` se ausente.
    """
    linhas: list[str] = []
    dentro = False
    achou = False
    inicio = re.compile(rf"^##\s+{titulo}\b")
    for linha in texto.splitlines():
        if inicio.match(linha):
            dentro = True
            achou = True
            continue
        if dentro and re.match(r"^##\s", linha):
            break
        if dentro:
            linhas.append(linha)
    return linhas if achou else None


def extrair_versao(texto_index: str) -> int | None:
    """Extrai o número ``N`` de ``vN`` no cabeçalho de ``index.md``.

    Args:
        texto_index (str): Conteúdo de ``index.md``.

    Returns:
        int | None: Número da versão ou ``None``.
    """
    for linha in texto_index.splitlines():
        if re.match(r"^##\s", linha):
            break
        encontrado = re.search(r"\bv(\d+)\b", linha, re.IGNORECASE)
        if encontrado:
            return int(encontrado.group(1))
    return None


def encontrar_entradas(brain: Path) -> tuple[list[Path], bool]:
    """Procura ``CLAUDE.md`` e/ou ``AGENTS.md`` a partir do pai do brain.

    Sobe até encontrar um arquivo de entrada ou a raiz do repositório (``.git``),
    permitindo sub-brains em monorepos.

    Args:
        brain (Path): Pasta do brain.

    Returns:
        tuple[list[Path], bool]: Arquivos encontrados e flag indicando sub-brain.
    """
    base = brain if brain.is_absolute() else brain.resolve()
    atual = base.parent
    encontrados: list[Path] = []
    while True:
        candidatos = [atual / nome for nome in ARQUIVOS_ENTRADA if (atual / nome).exists()]
        if candidatos:
            encontrados = candidatos
            break
        if (atual / ".git").exists():
            break
        pai = atual.parent
        if pai == atual:
            break
        atual = pai
    eh_subbrain = (base.name != "brain") or (
        bool(encontrados) and encontrados[0].parent != base.parent
    )
    return encontrados, eh_subbrain


def entrada_referencia_brain(
    texto_entrada: str, brain: Path, entrada: Path, eh_subbrain: bool
) -> bool:
    """Verifica se um arquivo de entrada aponta para o ``index.md`` do brain.

    Args:
        texto_entrada (str): Conteúdo de ``CLAUDE.md`` ou ``AGENTS.md``.
        brain (Path): Pasta do brain.
        entrada (Path): Caminho do arquivo de entrada.
        eh_subbrain (bool): Indica se o brain é um sub-brain.

    Returns:
        bool: ``True`` quando há referência direta ou padrão de sub-brain.
    """
    alvo_curto = f"{brain.name}/index.md"
    if alvo_curto in texto_entrada:
        return True
    if not eh_subbrain:
        return False
    try:
        rel_posix = (
            (brain.resolve() / "index.md")
            .relative_to(entrada.resolve().parent)
            .as_posix()
        )
        if rel_posix in texto_entrada:
            return True
    except ValueError:
        pass
    return bool(SUBBRAIN_REF_RE.search(texto_entrada))


def _extrair_destino_link(raw: str) -> str:
    target = raw.strip()
    if target.startswith("<") and ">" in target:
        return target[1 : target.index(">")].strip()
    return target.split()[0] if target else ""


def checar_links_relativos(
    arquivos: list[Path], textos: dict[Path, str], brain: Path
) -> list[str]:
    """Verifica links Markdown relativos dentro do brain.

    Args:
        arquivos (list[Path]): Lista de arquivos Markdown do brain.
        textos (dict[Path, str]): Mapa de arquivo para conteúdo.
        brain (Path): Pasta raiz do brain.

    Returns:
        list[str]: Avisos ``[drift]`` para links quebrados.
    """
    avisos: list[str] = []
    for arquivo in arquivos:
        rel = arquivo.relative_to(brain).as_posix()
        fence_char: str | None = None
        fence_len = 0
        for numero, linha in enumerate(textos[arquivo].splitlines(), 1):
            m_fence = FENCE_RE.match(linha)
            if m_fence:
                seq = m_fence.group(1)
                if fence_char is None:
                    fence_char = seq[0]
                    fence_len = len(seq)
                    continue
                if seq[0] == fence_char and len(seq) >= fence_len and linha.strip() == seq:
                    fence_char = None
                    fence_len = 0
                    continue
            if fence_char is not None:
                continue

            sem_code = INLINE_CODE_RE.sub("", linha)
            for match in MD_LINK_RE.finditer(sem_code):
                target = _extrair_destino_link(match.group(1))
                if not target:
                    continue
                lower = target.lower()
                if lower.startswith(("http://", "https://", "mailto:")) or target.startswith("#"):
                    continue
                caminho = target.split("#", 1)[0].split("?", 1)[0].strip()
                if not caminho:
                    continue
                try:
                    existe = (arquivo.parent / caminho).resolve().exists()
                except OSError:
                    existe = False
                if not existe:
                    avisos.append(f"[drift] {rel}:{numero}: link relativo quebrado '{target}'")
    return avisos


def analisar_pendencias(
    texto_decisoes: str, versao_atual: int | None
) -> tuple[list[str], list[str]]:
    """Analisa a tabela ``## Pendências`` em ``decisoes.md``.

    Args:
        texto_decisoes (str): Conteúdo de ``decisoes.md``.
        versao_atual (int | None): Versão atual lida do ``index.md``.

    Returns:
        tuple[list[str], list[str]]: IDs bloqueantes e IDs abertos de versão anterior.
    """
    linhas = secao(texto_decisoes, r"Pend[êe]ncias")
    if not linhas:
        return [], []

    bloqueantes: list[str] = []
    antigas_abertas: list[str] = []
    idx_bloqueia: int | None = None
    idx_aberta_em: int | None = None
    idx_status: int | None = None
    header_lido = False

    for linha in linhas:
        stripped = linha.strip()
        if not stripped.startswith("|"):
            continue
        cols = [c.strip().lower() for c in stripped.strip("|").split("|")]
        if all(re.fullmatch(r"[-:\s]*", c) for c in cols):
            continue
        if not header_lido and not TABLE_ID.match(linha):
            header_lido = True
            for indice, header in enumerate(cols):
                if "bloqueia" in header and idx_bloqueia is None:
                    idx_bloqueia = indice
                elif "aberta em" in header and idx_aberta_em is None:
                    idx_aberta_em = indice
                elif "status" in header and idx_status is None:
                    idx_status = indice
            continue

        match = TABLE_ID.match(linha)
        if not match or not match.group(1).startswith("Q"):
            continue
        iid = match.group(1)

        bloqueia = (
            cols[idx_bloqueia]
            if idx_bloqueia is not None and idx_bloqueia < len(cols)
            else (cols[3] if len(cols) >= 5 else "")
        )
        status = (
            cols[idx_status]
            if idx_status is not None and idx_status < len(cols)
            else (cols[4] if len(cols) >= 5 else "")
        )
        aberta = status.startswith("aberta")
        if bloqueia == "sim" and aberta:
            bloqueantes.append(iid)

        if (
            aberta
            and versao_atual is not None
            and idx_aberta_em is not None
            and idx_aberta_em < len(cols)
        ):
            match_v = re.search(r"\bv(\d+)\b", cols[idx_aberta_em], re.IGNORECASE)
            if match_v and int(match_v.group(1)) < versao_atual:
                antigas_abertas.append(iid)

    return bloqueantes, antigas_abertas


def main() -> int:
    """Executa todas as validações e imprime o relatório.

    Returns:
        int: ``0`` sem erros, ``1`` quando houver erro.
    """
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("brain", help="pasta do brain (ex.: ./brain)")
    parser.add_argument(
        "--nivel",
        choices=["enxuto", "padrao", "padrão", "completo"],
        help="nível do brain (padrão: detectado pela estrutura)",
    )
    args = parser.parse_args()

    brain = Path(args.brain).resolve()
    erros: list[str] = []
    avisos: list[str] = []

    if not brain.is_dir():
        print(f"ERRO: pasta não encontrada: {brain}")
        return 1

    nivel = (args.nivel or detectar_nivel(brain)).replace("padrão", "padrao")

    for nome in NUCLEO[nivel]:
        if not (brain / nome).exists():
            erros.append(f"Arquivo obrigatório ausente para o nível {nivel}: {nome}")

    arquivos = sorted(brain.rglob("*.md"))
    textos: dict[Path, str] = {p: ler(p) for p in arquivos}

    entradas, eh_subbrain = encontrar_entradas(brain)
    textos_entrada: dict[Path, str] = {p: ler(p) for p in entradas}
    entradas_vinculadas = [
        p for p in entradas if entrada_referencia_brain(textos_entrada[p], brain, p, eh_subbrain)
    ]
    entradas_locais = [
        p for p in entradas_vinculadas if not eh_subbrain or p.parent == brain.parent
    ]

    for arquivo, conteudo in textos.items():
        rel = arquivo.relative_to(brain)
        if rel.parts[0] == "referencias":
            continue
        for numero, linha in enumerate(conteudo.splitlines(), 1):
            if "{{" in linha or "[PREENCHER" in linha or re.search(r"\bTODO\b", linha):
                erros.append(f"{rel}:{numero}: placeholder não preenchido")
            if re.search(r"a definir", linha, re.IGNORECASE) and not re.search(r"Q-\d{3,}", linha):
                erros.append(f"{rel}:{numero}: 'a definir' sem pendência Q-### associada")
    for entrada in entradas_locais:
        if "{{" in textos_entrada[entrada]:
            erros.append(f"{entrada.name}: placeholder não preenchido")

    definidos: dict[str, set[str]] = {k: set() for k in ("RF", "RNF", "T", "P", "D", "Q", "S")}
    requisitos: dict[str, list[str]] = {}
    origem_req: dict[str, Path] = {}
    tarefas: dict[str, tuple[set[str], Path, str]] = {}
    estado_tarefas: dict[Path, dict[str, int]] = {}
    pendencias_bloqueantes: list[str] = []
    pendencias_antigas: list[str] = []
    index = brain / "index.md"
    versao_atual = extrair_versao(textos[index]) if index.exists() else None

    for arquivo, conteudo in textos.items():
        rel = arquivo.relative_to(brain)
        if arquivo.name == "spec.md":
            for rid, linhas in blocos_requisito(conteudo).items():
                if rid in requisitos:
                    erros.append(f"{rel}: ID duplicado {rid}")
                requisitos[rid] = linhas
                origem_req[rid] = arquivo
                definidos["RNF" if rid.startswith("RNF") else "RF"].add(rid)
        if arquivo.name in ARQUIVOS_TAREFAS:
            est = estado_tarefas.setdefault(arquivo, {"total": 0, "concluidas": 0})
            for linha in conteudo.splitlines():
                match = TASK_LINE.match(linha)
                if match:
                    marca, tid, resto = match.group(1), match.group(2), match.group(3)
                    if tid in tarefas:
                        erros.append(f"{rel}: ID duplicado {tid}")
                    atende = re.search(r"atende:\s*([^)·\n]*)", resto, re.IGNORECASE)
                    ids = (
                        set(re.findall(r"(?:RNF|RF)-\d{3,}", atende.group(1))) if atende else set()
                    )
                    tarefas[tid] = (ids, rel, marca)
                    definidos["T"].add(tid)
                    est["total"] += 1
                    if marca in ("x", "-"):
                        est["concluidas"] += 1
        if arquivo.name == "principios.md":
            for linha in conteudo.splitlines():
                match = PRINC_LINE.match(linha)
                if match:
                    pid, resto = match.group(1), match.group(2)
                    definidos["P"].add(pid)
                    if "imposta por:" not in resto.lower():
                        erros.append(f"{rel}: {pid} sem 'Imposta por:'")
        if arquivo.name == "decisoes.md":
            for linha in conteudo.splitlines():
                match = TABLE_ID.match(linha)
                if match:
                    iid = match.group(1)
                    chave = CHAVE_TABELA.get(iid[0])
                    if chave is not None:
                        definidos[chave].add(iid)
            bloq, ant = analisar_pendencias(conteudo, versao_atual)
            pendencias_bloqueantes.extend(bloq)
            pendencias_antigas.extend(ant)

    atendidos: set[str] = set()
    for ids, _, marca in tarefas.values():
        if marca != "-":
            atendidos |= ids

    for rid, linhas in requisitos.items():
        aceite = campo(linhas, "Aceite")
        fonte = campo(linhas, "Fonte")
        status = (campo(linhas, "Status") or "ativo").lower()
        if not aceite or len(aceite) < 8:
            erros.append(f"{rid}: falta 'Aceite:' testável")
        if not fonte or not re.search(r"\b(S|D|Q)-\d{3,}", fonte):
            erros.append(f"{rid}: falta 'Fonte:' com S-###, D-### ou Q-###")
        if status.startswith("ativo") and rid not in atendidos:
            erros.append(f"{rid}: nenhuma tarefa o atende (falta 'atende: {rid}' em tarefas.md)")

    if not requisitos:
        erros.append("Nenhum requisito (### RF-### ou ### RNF-###) encontrado em spec.md")

    for tid, (ids, rel, _) in tarefas.items():
        if not ids:
            erros.append(f"{rel}: {tid} sem 'atende:' apontando para um requisito")

    fontes_ref: dict[Path, str] = {
        p: c for p, c in textos.items() if p.relative_to(brain).parts[0] != "referencias"
    }
    for entrada in entradas_locais:
        fontes_ref[entrada] = textos_entrada[entrada]
    for arquivo, conteudo in fontes_ref.items():
        rel_str = (
            arquivo.name
            if arquivo in entradas_locais
            else arquivo.relative_to(brain).as_posix()
        )
        for numero, linha in enumerate(conteudo.splitlines(), 1):
            for pref, num in ID_ANY.findall(linha):
                iid = f"{pref}-{num}"
                if iid not in definidos[pref]:
                    erros.append(f"{rel_str}:{numero}: referência a {iid}, que não está definido")

    principios = brain / "principios.md"
    if principios.exists() and not re.search(r"^##\s+Nunca\b", textos[principios], re.MULTILINE):
        erros.append("principios.md: falta a seção '## Nunca'")
    spec = brain / "spec.md"
    if spec.exists() and not re.search(r"^##\s+Fora de escopo\b", textos[spec], re.MULTILINE):
        erros.append("spec.md: falta a seção '## Fora de escopo'")

    if index.exists():
        texto_index = textos[index]
        for arquivo in arquivos:
            rel_posix = arquivo.relative_to(brain).as_posix()
            if rel_posix == "index.md":
                continue
            if "/" in rel_posix:
                pasta = rel_posix.split("/", 1)[0] + "/"
                if pasta not in texto_index:
                    erros.append(f"index.md: não linka a pasta {pasta}")
            elif rel_posix not in texto_index:
                erros.append(f"index.md: não linka {rel_posix}")

        if secao(texto_index, "Roteiro") is None:
            erros.append(
                "index.md: falta a seção '## Roteiro' "
                "(brain no formato antigo? use o fluxo otimizar)"
            )

        esperado: dict[Path, set[str]] = {}
        for rid, spec_path in origem_req.items():
            idx = brain / "index.md"
            if spec_path.parent != brain and (spec_path.parent / "index.md").exists():
                idx = spec_path.parent / "index.md"
            status = (campo(requisitos[rid], "Status") or "ativo").lower()
            esperado.setdefault(idx, set())
            if status.startswith("ativo"):
                esperado[idx].add(rid)
        for idx, ids_esperados in esperado.items():
            texto_idx = textos[idx]
            sec = secao(texto_idx, "Requisitos")
            nome_idx = idx.relative_to(brain).as_posix()
            if sec is None:
                erros.append(f"{nome_idx}: falta a seção '## Requisitos' (lista de ID e título)")
                continue
            mapeados = {m.group(1) for linha in sec if (m := MAPA_ROW.match(linha))}
            for rid in sorted(ids_esperados - mapeados):
                erros.append(f"{nome_idx}: lista de requisitos não inclui {rid}")
            for rid in sorted(mapeados - set(requisitos)):
                erros.append(f"{nome_idx}: lista de requisitos cita {rid}, que não existe na spec")

    if not entradas:
        if eh_subbrain:
            avisos.append(
                f"CLAUDE.md ou AGENTS.md não encontrado ao lado de {brain.name}/ nem nos diretórios ancestrais"
            )
        else:
            avisos.append("CLAUDE.md ou AGENTS.md não encontrado ao lado da pasta brain/")
    elif not entradas_vinculadas:
        nomes = ", ".join(p.name for p in entradas)
        avisos.append(f"{nomes} existe, mas não aponta para {brain.name}/index.md")

    if pendencias_bloqueantes:
        avisos.append("Pendências bloqueantes abertas: " + ", ".join(pendencias_bloqueantes))
    if pendencias_antigas:
        avisos.append(
            f"[drift] Pendências abertas desde versão anterior (< v{versao_atual}): "
            + ", ".join(pendencias_antigas)
            + ". Ação: fechar como D-### ou confirmar se continua aberta."
        )

    entradas_medidas = entradas_vinculadas if entradas_vinculadas else entradas
    tok_entradas = sum(tokens(textos_entrada[p]) for p in entradas_medidas)
    rotulo_entradas = " + ".join(p.name for p in entradas_medidas) if entradas_medidas else "entrada"
    tok_index = tokens(textos[index]) if index.exists() else 0
    camada_fixa = tok_entradas + tok_index
    if camada_fixa > LIMITE_CAMADA_FIXA_TOKENS:
        avisos.append(
            f"[tamanho] Camada sempre carregada ({rotulo_entradas} + index.md) ~{camada_fixa} tokens, "
            f"acima de {LIMITE_CAMADA_FIXA_TOKENS}. Ação: enxugar o índice (cortar texto ou "
            f"mover a lista de requisitos para a pasta da funcionalidade)."
        )

    for arquivo in arquivos:
        if arquivo.name == "spec.md":
            ativos = [
                rid
                for rid, linhas in requisitos.items()
                if origem_req[rid] == arquivo
                and (campo(linhas, "Status") or "ativo").lower().startswith("ativo")
            ]
            if len(ativos) > LIMITE_REQUISITOS_ATIVOS:
                avisos.append(
                    f"[tamanho] {arquivo.relative_to(brain)} tem {len(ativos)} requisitos ativos "
                    f"(limite {LIMITE_REQUISITOS_ATIVOS}). Ação: dividir por funcionalidade "
                    f"(nível completo)."
                )

    for arquivo, est in estado_tarefas.items():
        if arquivo.name == "tarefas.md":
            if est["concluidas"] > 0:
                avisos.append(
                    f"[drift] {arquivo.relative_to(brain)} tem {est['concluidas']} "
                    f"tarefa(s) concluída(s)/descartada(s) parada(s); "
                    f"arquivar em tarefas-concluidas.md."
                )
            if est["total"] > LIMITE_TAREFAS:
                if est["concluidas"] > 0:
                    acao = (
                        f"arquivar as {est['concluidas']} concluídas/descartadas em "
                        f"tarefas-concluidas.md"
                    )
                else:
                    acao = "dividir as tarefas por funcionalidade ou fase"
                avisos.append(
                    f"[tamanho] {arquivo.relative_to(brain)} tem {est['total']} tarefas "
                    f"(limite {LIMITE_TAREFAS}). Ação: {acao}."
                )

    avisos.extend(checar_links_relativos(arquivos, textos, brain))

    blocos_tok = [tokens("\n".join(linhas)) + 10 for linhas in requisitos.values()]
    media_req = round(sum(blocos_tok) / len(blocos_tok)) if blocos_tok else 0
    tok_tarefas = tokens(textos[brain / "tarefas.md"]) if (brain / "tarefas.md").exists() else 0
    leitura_tipica = camada_fixa + media_req + tok_tarefas

    print(f"Brain: {brain}  |  nível: {nivel}")
    print(
        f"Requisitos: {len(requisitos)}  Tarefas: {len(tarefas)}  "
        f"Princípios: {len(definidos['P'])}  Decisões: {len(definidos['D'])}  "
        f"Pendências: {len(definidos['Q'])}  Fontes: {len(definidos['S'])}"
    )
    print(
        f"Carga estimada (tokens): camada fixa ~{camada_fixa} "
        f"({rotulo_entradas} ~{tok_entradas} + index.md ~{tok_index}) | "
        f"leitura típica por tarefa ~{leitura_tipica} "
        f"(camada fixa + 1 requisito médio ~{media_req} + tarefas.md ~{tok_tarefas})"
    )
    for aviso in avisos:
        print(f"AVISO: {aviso}")
    for erro in erros:
        print(f"ERRO: {erro}")
    if erros:
        print(f"\nFalhou: {len(erros)} erro(s), {len(avisos)} aviso(s).")
        return 1
    print(f"\nOK: sem erros ({len(avisos)} aviso(s)).")
    return 0


if __name__ == "__main__":
    sys.exit(main())
