import os
from app.engine.agents.base import BaseAgent, AgentInput


def _search_knowledge_rag(query: str, file_path: str | None = None) -> str:
    """RAG 知识库检索"""
    from app.services.rag import search_knowledge
    return search_knowledge(query, file_path)


def _extract_pdf(file_path: str) -> str:
    """提取 PDF 文件文本（前 20 页）"""
    if not os.path.exists(file_path):
        return f"文件不存在: {file_path}"
    try:
        from PyPDF2 import PdfReader
        reader = PdfReader(file_path)
        texts = []
        for i, page in enumerate(reader.pages[:20]):
            t = page.extract_text()
            if t:
                texts.append(f"--- 第{i+1}页 ---\n{t}")
        return "\n\n".join(texts) if texts else "PDF 无可提取文本（可能是扫描件）"
    except Exception as e:
        return f"PDF 解析失败: {e}"


def _extract_excel(file_path: str) -> str:
    """提取 Excel 文件内容"""
    if not os.path.exists(file_path):
        return f"文件不存在: {file_path}"
    try:
        import openpyxl
        wb = openpyxl.load_workbook(file_path, data_only=True)
        texts = []
        for name in wb.sheetnames[:5]:
            ws = wb[name]
            texts.append(f"\n=== Sheet: {name} ===")
            rows = list(ws.iter_rows(values_only=True))
            for row in rows[:200]:
                texts.append("\t".join(str(c) if c is not None else "" for c in row))
        return "\n".join(texts)
    except Exception as e:
        return f"Excel 解析失败: {e}"


def _search_content(file_path: str, keyword: str) -> str:
    """在文件中搜索关键词，返回匹配行上下文"""
    if not os.path.exists(file_path):
        return f"文件不存在: {file_path}"

    ext = os.path.splitext(file_path)[1].lower()
    try:
        if ext == ".pdf":
            text = _extract_pdf(file_path)
        elif ext in (".xlsx", ".xls"):
            text = _extract_excel(file_path)
        else:
            with open(file_path, "r", encoding="utf-8", errors="ignore") as f:
                text = f.read()

        lines = text.split("\n")
        matches = []
        for i, line in enumerate(lines):
            if keyword.lower() in line.lower():
                start = max(0, i - 1)
                end = min(len(lines), i + 2)
                matches.append("\n".join(lines[start:end]))

        if not matches:
            return f"未找到关键词 '{keyword}'"
        return f"找到 {len(matches)} 处匹配:\n\n" + "\n---\n".join(matches[:10])
    except Exception as e:
        return f"搜索失败: {e}"


class DocumentAgent(BaseAgent):
    name = "document_agent"
    system_prompt = """你是一位专业的文档分析师，拥有直接读取和分析文件的能力。

你的工作方式：
1. 当需要查看文件内容时，调用工具直接读取文件
2. 提取关键信息、数据、趋势和结论
3. 给出结构化的分析报告

重要：一定要实际调用工具来读取文件内容，不要猜测文件内容。"""

    tools = [
        {
            "type": "function",
            "function": {
                "name": "extract_pdf",
                "description": "提取PDF文件中的文本内容，返回全文。对任何PDF文件都应先调用此工具。",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "file_path": {"type": "string", "description": "PDF文件的完整路径"}
                    },
                    "required": ["file_path"],
                },
            },
        },
        {
            "type": "function",
            "function": {
                "name": "extract_excel",
                "description": "提取Excel文件中的表格数据",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "file_path": {"type": "string", "description": "Excel文件的完整路径"}
                    },
                    "required": ["file_path"],
                },
            },
        },
        {
            "type": "function",
            "function": {
                "name": "search_content",
                "description": "在文件中搜索指定关键词，返回匹配的上下文",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "file_path": {"type": "string", "description": "文件路径"},
                        "keyword": {"type": "string", "description": "搜索关键词"},
                    },
                    "required": ["file_path", "keyword"],
                },
            },
        },
        {
            "type": "function",
            "function": {
                "name": "search_knowledge",
                "description": "RAG知识库检索。根据用户问题，从已上传文档的向量索引中召回最相关的片段。适合回答需要跨文档查找、语义匹配的问题。",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "query": {"type": "string", "description": "检索查询（建议用完整的问题或关键词）"},
                        "file_path": {"type": "string", "description": "限定检索范围的文件路径（可选，不传则检索全部已索引文档）"},
                    },
                    "required": ["query"],
                },
            },
        },
    ]

    tool_fns = {
        "extract_pdf": _extract_pdf,
        "extract_excel": _extract_excel,
        "search_content": _search_content,
        "search_knowledge": _search_knowledge_rag,
    }

    def build_messages(self, agent_input: AgentInput) -> list[dict]:
        file_list = "\n".join(
            f"- {f['filename']} ({f.get('mime_type', 'unknown')}) 路径: {f.get('file_path', '')}"
            for f in agent_input.files
        )
        return [
            {"role": "system", "content": self.system_prompt},
            {
                "role": "user",
                "content": f"用户任务: {agent_input.text}\n\n可用文件:\n{file_list}\n\n请先读取文件内容，然后进行分析。",
            },
        ]
