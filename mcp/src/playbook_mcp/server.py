"""Definição do servidor MCPServer unificado do playbook."""

from typing import Any

from mcp.server.mcpserver import MCPServer

from playbook_mcp.config import RuntimeConfig
from playbook_mcp.router import UnifiedRouter


def create_server(
    config: RuntimeConfig | None = None,
    router: UnifiedRouter | None = None,
) -> MCPServer:
    """Cria e registra as 8 ferramentas orientadas à linguagem natural.

    Args:
        config (RuntimeConfig | None): Configuração opcional.
        router (UnifiedRouter | None): Roteador injetável para testes.

    Returns:
        MCPServer: Instância pronta para rodar em ``stdio`` ou HTTP.
    """
    engine = router or UnifiedRouter(config=config)
    mcp = MCPServer("playbook")

    @mcp.tool()
    def context_brief(
        project_path: str,
        query: str = "",
        file_paths: list[str] | None = None,
    ) -> dict[str, Any]:
        """Reúne contexto antes de planejar ou editar: git, brain, memória e regras.

        Use quando o usuário disser "entenda este projeto", "o que preciso saber
        antes de mexer nisso?" ou iniciar uma tarefa nova.
        """
        return engine.context_brief(project_path=project_path, query=query, file_paths=file_paths)

    @mcp.tool()
    def playbook_consult(
        query: str = "",
        file_paths: list[str] | None = None,
        skill_name: str = "",
    ) -> dict[str, Any]:
        """Encontra regras (por arquivo/assunto) e skills do playbook.

        Use para pedidos como "qual padrão vale aqui?", "como abro PR?",
        "me ajuda a revisar ou detalhar issue".
        """
        return engine.playbook_consult(query=query, file_paths=file_paths, skill_name=skill_name)

    @mcp.tool()
    def brain_inspect(
        project_path: str,
        action: str = "status",
        ref: str = "",
        level: str = "",
    ) -> dict[str, Any]:
        """Lê ou valida a spec SDD em ``brain/`` (sem carregar arquivos inteiros).

        Ações: ``status``, ``index``, ``read_id`` (ex.: ``RF-001``, ``D-002``),
        ``tasks`` e ``validate``. Use quando o usuário perguntar sobre requisitos,
        escopo, pendências ou saúde do brain.
        """
        return engine.brain_inspect(project_path=project_path, action=action, ref=ref, level=level)

    @mcp.tool()
    def memory_search(
        project_path: str,
        query: str,
        session_id: str = "",
        limit: int = 8,
    ) -> dict[str, Any]:
        """Busca unificada em decisões do brain, memória viva e sessões antigas.

        Use para "como a gente resolveu X?", "por que decidimos isso?" ou
        "lembra da conversa sobre Y?".
        """
        return engine.memory_search(
            project_path=project_path,
            query=query,
            session_id=session_id,
            limit=limit,
        )

    @mcp.tool()
    def memory_save(
        project_path: str,
        category: str,
        title: str,
        content: str,
        approved: bool = False,
        target_path: str = "",
        tags: list[str] | None = None,
        source: str = "",
    ) -> dict[str, Any]:
        """Propõe ou grava uma regra, decisão, gotcha ou nota no lugar único certo.

        Categorias: ``global_rule`` (redireciona para /playbook:aprender),
        ``brain_decision`` (grava ``D-###`` em ``brain/decisoes.md``),
        ``rule``, ``decision``, ``gotcha``, ``procedure`` e ``note``.
        Sempre comece com ``approved=False`` para mostrar a proposta ao usuário.
        """
        return engine.memory_save(
            project_path=project_path,
            category=category,
            title=title,
            content=content,
            approved=approved,
            target_path=target_path,
            tags=tags,
            source=source,
        )

    @mcp.tool()
    def handoff(
        project_path: str,
        action: str = "status",
        summary: str = "",
        next_steps: list[str] | None = None,
        open_questions: list[str] | None = None,
        files_touched: list[str] | None = None,
        target_agent: str = "",
        handoff_id: str = "",
        approved: bool = False,
        write_portable_mirror: bool = True,
    ) -> dict[str, Any]:
        """Consulta, passa ou retoma trabalho entre agentes (git + espelho portátil).

        Ações: ``status``, ``list``, ``begin`` e ``accept``. Use para "passa isso
        pro agy", "retoma de onde parou" ou "tem handoff aberto?".
        Escrita exige ``approved=True`` após confirmação do usuário.
        """
        return engine.handoff_action(
            project_path=project_path,
            action=action,
            summary=summary,
            next_steps=next_steps,
            open_questions=open_questions,
            files_touched=files_touched,
            target_agent=target_agent,
            handoff_id=handoff_id,
            approved=approved,
            write_portable_mirror=write_portable_mirror,
        )

    @mcp.tool()
    def learn_review(project_path: str) -> dict[str, Any]:
        """Junta drift do brain e achados da memória para revisão (read-only).

        Use quando o usuário perguntar "o que dá pra virar regra?" ou
        "revisa o que aprendemos nesse projeto".
        """
        return engine.learn_review(project_path=project_path)

    @mcp.tool()
    def stack_status(project_path: str) -> dict[str, Any]:
        """Mostra quais camadas (playbook, brain e memória) estão ativas no projeto."""
        return engine.stack_status(project_path=project_path)

    return mcp
