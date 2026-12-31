# Ingestão: ler o material e registrar as fontes

Objetivo: sair desta fase com (a) o conteúdo extraído de cada fonte, (b) cada fonte registrada com ID `S-###` e (c) um resumo de 5 a 8 linhas para o usuário confirmar. Ler errado aqui contamina o brain inteiro, então confirme que a extração funcionou antes de seguir.

## Procedimento geral

1. Liste todas as fontes recebidas e atribua `S-001`, `S-002`... na ordem de leitura.
2. Extraia o texto de cada uma com a ferramenta adequada (tabela abaixo). Se o ambiente tiver skills de leitura de arquivos ou de PDF, consulte-as primeiro.
3. **Verifique a extração:** o número de páginas bate com o volume de texto? Tabelas e listas saíram legíveis? Se uma página veio vazia ou truncada, trate como escaneada.
4. Para material longo, leia em partes e anote página ou posição de cada informação importante. Isso alimenta o campo `Fonte:` dos requisitos (ex.: `S-001 p.4`).
5. Anote contradições entre fontes e trechos ambíguos. Eles viram perguntas na fase 3, não escolhas suas.
6. Devolva ao usuário o resumo curto do que entendeu: objetivo, público, entregas, restrições e o que parece faltar.

## Por tipo de material

| Material | Como ler | Cuidados |
|---|---|---|
| PDF com texto | Extrair texto preservando páginas (ex.: `pdftotext -layout`) | Colunas e tabelas podem embaralhar; confira trechos numéricos |
| PDF escaneado / imagens / fotos de quadro | Olhar as imagens diretamente ou usar OCR se houver | Texto manuscrito e rabiscos: transcreva e marque "leitura incerta" quando duvidar |
| Word / texto / Markdown | Converter para texto (ex.: `pandoc`) ou ler direto | Comentários e alterações rastreadas podem conter decisões; leia-os |
| Planilhas | Ler abas, cabeçalhos e fórmulas (ex.: pandas ou openpyxl) | Descreva a estrutura; não despeje a planilha no brain. Números importantes entram com `S-###` e aba/célula |
| Transcrições de reunião | Separar decisões, ações, dúvidas e opiniões | Opinião dita em reunião não é requisito. Só vira requisito o que foi decidido, ou o que o usuário confirmar |
| Links / páginas web | Buscar o conteúdo da página | Se exigir login, peça ao usuário para colar o texto. Registre a data de acesso |
| Issues / PRs existentes | Ler com `gh issue list` / `gh issue view` (ou REST) | Trate comentário de usuário como pista; confirme escopo vigente |

## Registro de fontes

Cada fonte vira uma linha na seção Fontes de `decisoes.md`:

`| S-001 | proposta-cliente.pdf | PDF (12 páginas) | texto extraído sem problemas |`

Em brains de nível completo, guarde também o texto extraído em `referencias/` (um arquivo por fonte, nome igual ao ID: `referencias/S-001.md`), para que o agente consiga voltar à origem sem reabrir o original.

## Sinais de alerta (levar para as perguntas)

- Metas sem número ou prazo ("aumentar vendas").
- Termos usados com sentido diferente em partes distintas do material.
- Valores, datas ou nomes que não batem entre fontes.
- Requisitos que citam algo que o material nunca define ("integrar com o sistema atual").
- Informações que parecem desatualizadas (datas passadas, versões antigas).
