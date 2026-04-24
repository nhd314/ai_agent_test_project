import os
from docx import Document as DocxDocument
from typing import List, Optional
import re

class WordService:
    """Word文档文本提取服务"""

    def __init__(self):
        pass

    def extract_text(self, file_path: str, max_chars: int = 500) -> List[str]:
        """
        从Word文档提取文本并分块

        Args:
            file_path: Word文件路径
            max_chars: 每块最大字符数

        Returns:
            文本块列表
        """
        chunks = []

        try:
            # 检查文件是否存在
            if not os.path.exists(file_path):
                raise FileNotFoundError(f"Word文件不存在: {file_path}")

            doc = DocxDocument(file_path)

            # 提取所有文本内容
            full_text = []
            sections_info = []

            # 1. 提取段落文本
            for i, paragraph in enumerate(doc.paragraphs):
                if paragraph.text.strip():
                    full_text.append(paragraph.text)
                    sections_info.append({
                        'type': 'paragraph',
                        'index': i,
                        'text': paragraph.text[:100] + '...' if len(paragraph.text) > 100 else paragraph.text
                    })

            # 2. 提取表格文本
            for i, table in enumerate(doc.tables):
                table_text = []
                for row_idx, row in enumerate(table.rows):
                    row_text = []
                    for cell in row.cells:
                        if cell.text.strip():
                            row_text.append(cell.text.strip())
                    if row_text:
                        table_text.append(" | ".join(row_text))

                if table_text:
                    full_text.append(f"\n表格 {i+1}:\n" + "\n".join(table_text))
                    sections_info.append({
                        'type': 'table',
                        'index': i,
                        'text': f"表格 {i+1} 包含 {len(table_text)} 行"
                    })

            # 3. 提取标题（样式为标题的段落）
            for paragraph in doc.paragraphs:
                if self._is_heading(paragraph):
                    full_text.insert(0, f"\n{paragraph.text}\n")
                    sections_info.insert(0, {
                        'type': 'heading',
                        'text': paragraph.text
                    })

            if not full_text:
                chunks.append("Word文档中没有找到文本内容")
                return chunks

            # 合并所有文本
            combined_text = '\n\n'.join(full_text)

            # 智能分块
            chunks = self._smart_chunk(combined_text, max_chars, sections_info)

        except Exception as e:
            chunks = [f"处理Word文档时发生错误: {str(e)}"]

        return chunks[:100]  # 限制最大块数

    def _is_heading(self, paragraph) -> bool:
        """判断段落是否为标题"""
        style_name = paragraph.style.name.lower()
        return 'heading' in style_name or '标题' in style_name or 'title' in style_name

    def _smart_chunk(self, text: str, max_chars: int, sections_info: List[dict]) -> List[str]:
        """智能分块策略，考虑文档结构"""
        chunks = []

        # 按段落分割文本
        paragraphs = text.split('\n\n')

        current_chunk = ""
        current_section_type = None

        for para in paragraphs:
            if not para.strip():
                continue

            # 判断段落类型
            para_type = self._get_paragraph_type(para, sections_info)

            # 如果遇到新类型的段落开始，可以结束当前块
            if current_section_type and current_section_type != para_type and current_chunk:
                chunks.append(current_chunk.strip())
                current_chunk = ""
                current_section_type = para_type

            # 处理块大小
            if len(current_chunk) + len(para) + 2 <= max_chars:
                if current_chunk:
                    current_chunk += "\n\n"
                current_chunk += para
            else:
                # 当前块已满，保存并开始新块
                if current_chunk:
                    chunks.append(current_chunk.strip())

                # 如果段落本身超过限制，强制分割
                if len(para) > max_chars:
                    sub_chunks = self._split_long_text(para, max_chars)
                    chunks.extend(sub_chunks)
                    current_chunk = ""
                    current_section_type = None
                else:
                    current_chunk = para
                    current_section_type = para_type

        # 添加最后一个块
        if current_chunk:
            chunks.append(current_chunk.strip())

        # 清理空块
        return [chunk for chunk in chunks if chunk.strip()]

    def _get_paragraph_type(self, text: str, sections_info: List[dict]) -> str:
        """获取段落类型"""
        for section in sections_info:
            if text.startswith(section['text']):
                return section['type']
        return 'normal'

    def _split_long_text(self, text: str, max_chars: int) -> List[str]:
        """分割长文本"""
        chunks = []

        # 尝试按句子分割
        sentences = re.split(r'[。！？；\n]', text)

        current = ""
        for sentence in sentences:
            sentence = sentence.strip()
            if not sentence:
                continue

            if len(current) + len(sentence) + 1 <= max_chars:
                if current:
                    current += " "
                current += sentence
            else:
                if current:
                    chunks.append(current)
                current = sentence

                # 如果句子本身很长，按字符分割
                if len(sentence) > max_chars:
                    for i in range(0, len(sentence), max_chars):
                        chunk = sentence[i:i+max_chars].strip()
                        if chunk:
                            chunks.append(chunk)
                    current = ""

        if current:
            chunks.append(current)

        return chunks

# 全局实例
word_service = None

def get_word_service() -> WordService:
    """获取Word服务单例"""
    global word_service
    if word_service is None:
        word_service = WordService()
    return word_service