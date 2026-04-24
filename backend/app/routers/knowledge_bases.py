from fastapi import APIRouter, HTTPException, Depends, UploadFile, File, Form
from typing import List, Optional
from app.models.knowledge_base import KnowledgeBase, Document, KnowledgeBaseCreate
from app.services.knowledge_service import get_knowledge_service
from app.core.dependencies import get_current_user

router = APIRouter()

@router.get("/", response_model=List[KnowledgeBase])
async def get_knowledge_bases(current_user = Depends(get_current_user)):
    """获取所有知识库"""
    service = get_knowledge_service()
    return await service.get_all_knowledge_bases()

@router.get("/{kb_id}", response_model=KnowledgeBase)
async def get_knowledge_base(kb_id: str, current_user = Depends(get_current_user)):
    """获取指定知识库详情"""
    service = get_knowledge_service()
    kb = await service.get_knowledge_base(kb_id)
    if not kb:
        raise HTTPException(status_code=404, detail="Knowledge base not found")
    return kb

@router.post("/", response_model=KnowledgeBase)
async def create_knowledge_base(
    knowledge_base: KnowledgeBaseCreate,
    current_user = Depends(get_current_user)
):
    """创建新的知识库"""
    service = get_knowledge_service()
    return await service.create_knowledge_base(knowledge_base.name, knowledge_base.description)

@router.post("/{kb_id}/documents")
async def upload_documents(
    kb_id: str,
    files: List[UploadFile] = File(...),
    current_user = Depends(get_current_user)
):
    """上传文档到知识库"""
    service = get_knowledge_service()
    kb = await service.get_knowledge_base(kb_id)
    if not kb:
        raise HTTPException(status_code=404, detail="Knowledge base not found")

    results = []
    for file in files:
        try:
            result = await service.process_document(kb_id, file)
            results.append(result)
        except Exception as e:
            results.append({
                "filename": file.filename,
                "error": str(e)
            })

    return {"message": f"Processed {len(results)} documents", "results": results}

@router.get("/{kb_id}/documents", response_model=List[Document])
async def get_documents(kb_id: str, current_user = Depends(get_current_user)):
    """获取知识库中的所有文档"""
    service = get_knowledge_service()
    return await service.get_documents(kb_id)

@router.delete("/{kb_id}/documents/{doc_id}")
async def delete_document(kb_id: str, doc_id: str, current_user = Depends(get_current_user)):
    """删除文档"""
    service = get_knowledge_service()
    success = await service.delete_document(kb_id, doc_id)
    if not success:
        raise HTTPException(status_code=404, detail="Document not found")
    return {"message": "Document deleted successfully"}

@router.delete("/{kb_id}")
async def delete_knowledge_base(kb_id: str, current_user = Depends(get_current_user)):
    """删除知识库"""
    service = get_knowledge_service()
    success = await service.delete_knowledge_base(kb_id)
    if not success:
        raise HTTPException(status_code=404, detail="Knowledge base not found")
    return {"message": "Knowledge base deleted successfully"}

@router.post("/search")
async def search_knowledge_base(
    query: str,
    knowledge_base_ids: List[str],
    top_k: int = 5,
    current_user = Depends(get_current_user)
):
    """搜索知识库"""
    service = get_knowledge_service()
    return await service.search_knowledge_bases(query, knowledge_base_ids, top_k)