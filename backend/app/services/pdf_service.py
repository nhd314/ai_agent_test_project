import os
import PyPDF2
import re
from typing import List, Optional

class PDFService:
    """PDF文本提取服务"""

    def __init__(self):
        pass

    def extract_text(self, file_path: str, max_chars: int = 500) -> List[str]:
        """
        从PDF文件提取文本并分块

        Args:
            file_path: PDF文件路径
            max_chars: 每块最大字符数

        Returns:
            文本块列表
        """
        chunks = []

        try:
            # 检查文件是否存在
            if not os.path.exists(file_path):
                raise FileNotFoundError(f"PDF文件不存在: {file_path}")

            with open(file_path, 'rb') as file:
                pdf_reader = PyPDF2.PdfReader(file)

                if not pdf_reader.pages:
                    chunks.append("PDF文档为空")
                    return chunks

                # 提取所有页面的文本
                full_text = []
                for page_num, page in enumerate(pdf_reader.pages):
                    try:
                        text = self._clean_text(page.extract_text())
                        if text.strip():
                            full_text.append(f"第 {page_num + 1} 页:\n{text}")
                    except Exception as e:
                        print(f"提取第 {page_num + 1} 页文本失败: {e}")
                        full_text.append(f"第 {page_num + 1} 页: [无法提取文本]")

                if not full_text:
                    chunks.append("无法从PDF中提取文本")
                    return chunks

                # 合并所有页面文本
                combined_text = '\n\n'.join(full_text)

                # 智能分块
                chunks = self._smart_chunk(combined_text, max_chars)

        except PyPDF2.PdfReadError as e:
            chunks = [f"PDF文件读取错误: {str(e)}"]
        except Exception as e:
            chunks = [f"处理PDF时发生错误: {str(e)}"]

        return chunks[:100]  # 限制最大块数

    def _clean_text(self, text: str) -> str:
        """清理PDF提取的文本"""
        if not text:
            return ""

        # 移除多余的空白字符
        text = re.sub(r'\s+', ' ', text)

        # 移除PDF特有的乱码字符
        text = re.sub(r'[^\x00-\x7F一-鿿　-〿＀-￯]', '', text)

        # 移除页眉页脚（如果包含"第x页"这样的模式）
        text = re.sub(r'第\s*\d+\s*页', '', text)

        return text.strip()

    def _smart_chunk(self, text: str, max_chars: int) -> List[str]:
        """智能分块策略"""
        chunks = []

        # 1. 首先按段落分割
        paragraphs = re.split(r'\n\s*\n', text)

        for para in paragraphs:
            if not para.strip():
                continue

            # 2. 按句子分割长段落
            sentences = re.split(r'[。！？；\n]', para)

            current_chunk = ""

            for sentence in sentences:
                sentence = sentence.strip()
                if not sentence:
                    continue

                # 如果句子加上当前块不超过限制，添加到当前块
                if len(current_chunk) + len(sentence) + 1 <= max_chars:
                    if current_chunk:
                        current_chunk += " "
                    current_chunk += sentence
                else:
                    # 当前块已满，保存并开始新块
                    if current_chunk:
                        chunks.append(current_chunk)

                    # 如果句子本身超过限制，强制分割
                    if len(sentence) > max_chars:
                        # 按字符分割长句子
                        for i in range(0, len(sentence), max_chars):
                            chunk = sentence[i:i+max_chars].strip()
                            if chunk:
                                chunks.append(chunk)
                        current_chunk = ""
                    else:
                        current_chunk = sentence

            # 添加最后一个块
            if current_chunk:
                chunks.append(current_chunk)

        # 3. 最后检查是否有超大的块
        final_chunks = []
        for chunk in chunks:
            if len(chunk) > max_chars * 1.5:
                # 如果块仍然太大，按字符分割
                for i in range(0, len(chunk), max_chars):
                    final_chunks.append(chunk[i:i+max_chars].strip())
            else:
                final_chunks.append(chunk)

        return [chunk for chunk in final_chunks if chunk]

# 全局实例
pdf_service = None

def get_pdf_service() -> PDFService:
    """获取PDF服务单例"""
    global pdf_service
    if pdf_service is None:
        pdf_service = PDFService()
    return pdf_service