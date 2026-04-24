from fastapi import APIRouter, HTTPException, Depends
from typing import List, Dict, Any
import os
from pydantic import BaseModel
from app.services.knowledge_service import get_knowledge_service
from app.core.dependencies import get_current_user

router = APIRouter()

class RecallTestRequest(BaseModel):
    query: str
    top_k: int = 5

@router.get("/documents/{doc_id}")
async def get_document_detail(
    doc_id: str,
    current_user = Depends(get_current_user)
):
    """获取文档详情"""
    service = get_knowledge_service()
    doc_detail = await service.get_document_detail(doc_id)

    if not doc_detail:
        raise HTTPException(status_code=404, detail="Document not found")

    return doc_detail

@router.get("/documents/{doc_id}/detail")
async def get_document_full_detail(
    doc_id: str,
    current_user = Depends(get_current_user)
):
    """获取文档完整详情（包含所有分段）"""
    service = get_knowledge_service()
    doc_detail = await service.get_document_detail(doc_id)

    if not doc_detail:
        raise HTTPException(status_code=404, detail="Document not found")

    return doc_detail

@router.get("/documents/{doc_id}/download")
async def download_document(
    doc_id: str,
    current_user = Depends(get_current_user)
):
    """下载文档文件"""
    service = get_knowledge_service()
    doc_detail = await service.get_document_detail(doc_id)

    if not doc_detail:
        raise HTTPException(status_code=404, detail="Document not found")

    file_path = doc_detail.metadata.get("file_path")
    if not file_path or not os.path.exists(file_path):
        raise HTTPException(status_code=404, detail="File not found")

    from fastapi.responses import FileResponse
    return FileResponse(
        path=file_path,
        filename=doc_detail.filename,
        media_type='application/octet-stream'
    )

@router.post("/documents/{doc_id}/test-recall")
async def test_document_recall(
    doc_id: str,
    request: RecallTestRequest,
    current_user = Depends(get_current_user)
):
    """测试文档召回效果"""
    service = get_knowledge_service()

    try:
        result = await service.test_recall(doc_id, request.query, request.top_k)
        return result
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))

@router.get("/documents/{doc_id}/test-recall")
async def get_recall_test_form(doc_id: str, current_user = Depends(get_current_user)):
    """获取召回测试表单（用于前端渲染）"""
    return {
        "document_id": doc_id,
        "form": {
            "query": "",
            "top_k": 5
        }
    }