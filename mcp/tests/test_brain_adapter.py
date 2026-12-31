"""Testes do adaptador de inspeção, validação e registro de decisões do brain."""

from pathlib import Path

from playbook_mcp.brain_adapter import BrainAdapter

PLAYBOOK_ROOT = Path(__file__).resolve().parents[2]
VALIDATOR = PLAYBOOK_ROOT / "skills" / "brain-generator" / "scripts" / "validar_brain.py"


def _create_valid_brain(root: Path) -> Path:
    brain = root / "brain"
    brain.mkdir(parents=True)
    (root / "CLAUDE.md").write_text("# Projeto\nConsulte `brain/index.md`.\n", encoding="utf-8")
    (brain / "index.md").write_text(
        "# App: Brain\n> Teste.\n\n"
        "Tipo: software · Nível: enxuto · Versão: v1 (2026-12-31) · Pendências bloqueantes: nenhuma\n\n"
        "## Roteiro\n| Tarefa | Leia | Não |\n|---|---|---|\n| X | [spec.md](spec.md) | n/a |\n\n"
        "## Requisitos\n| ID | Título |\n|---|---|\n| RF-001 | Cadastro |\n\n"
        "## Arquivos\n[principios.md](principios.md) · [spec.md](spec.md) · "
        "[tarefas.md](tarefas.md) · [decisoes.md](decisoes.md)\n",
        encoding="utf-8",
    )
    (brain / "principios.md").write_text(
        "# Princípios\n\n## Nunca\n- P-101: Nunca apagar dados sem backup. Imposta por: teste.\n",
        encoding="utf-8",
    )
    (brain / "spec.md").write_text(
        "# Spec\n\n### RF-001: Cadastro\n"
        "- Descrição: cria conta.\n"
        "- Aceite: Quando enviar e-mail válido, o sistema deve criar a conta.\n"
        "- Fonte: S-001 p.1\n- Status: ativo\n\n"
        "## Fora de escopo\n- Login social. Fonte: D-001\n",
        encoding="utf-8",
    )
    (brain / "tarefas.md").write_text(
        "# Tarefas\n- [ ] T-001: Criar cadastro (atende: RF-001) · pronto quando: teste passar\n",
        encoding="utf-8",
    )
    (brain / "decisoes.md").write_text(
        "# Decisões\n\n"
        "## Decisões\n| ID | Data | Decisão | Origem |\n|---|---|---|---|\n"
        "| D-001 | 2026-12-31 | Sem login social | Escopo |\n\n"
        "## Pendências\n| ID | Pergunta | Impacto | Bloqueia? | Aberta em | Status |\n"
        "|---|---|---|---|---|---|\n\n"
        "## Fontes\n| ID | Arquivo | Tipo | Obs |\n|---|---|---|---|\n"
        "| S-001 | briefing.pdf | PDF | ok |\n",
        encoding="utf-8",
    )
    return brain


def test_brain_inspect_status_and_read_id(tmp_path: Path) -> None:
    """Valida brain enxuto com CLAUDE.md e extrai blocos por ID exato."""
    _create_valid_brain(tmp_path)
    adapter = BrainAdapter(VALIDATOR)

    status = adapter.inspect(tmp_path, action="status")
    assert status["exists"] is True
    assert status["validation"]["ok"] is True

    rf = adapter.inspect(tmp_path, action="read_id", ref="rf-001")
    assert rf["found"] is True
    assert "### RF-001: Cadastro" in rf["content"]

    dec = adapter.inspect(tmp_path, action="read_id", ref="D-001")
    assert dec["found"] is True
    assert "Sem login social" in dec["content"]

    missing = adapter.inspect(tmp_path, action="read_id", ref="INVALIDO")
    assert missing["found"] is False
    assert "error" in missing


def test_brain_append_decision_increments_id(tmp_path: Path) -> None:
    """Adiciona nova decisão na tabela preservando o próximo ID sequencial."""
    brain = _create_valid_brain(tmp_path)
    adapter = BrainAdapter(VALIDATOR)

    saved = adapter.append_decision(brain, "Usar PostgreSQL", "Dúvida técnica")
    assert saved["saved"] is True
    assert saved["id"] == "D-002"
    text = (brain / "decisoes.md").read_text(encoding="utf-8")
    assert "| D-002 |" in text
    assert "Usar PostgreSQL" in text
    assert adapter.validate(brain)["ok"] is True


def test_brain_inspect_when_absent(tmp_path: Path) -> None:
    """Retorna exists=False quando o projeto não possui pasta brain/."""
    adapter = BrainAdapter(VALIDATOR)
    assert adapter.inspect(tmp_path, action="status")["exists"] is False
