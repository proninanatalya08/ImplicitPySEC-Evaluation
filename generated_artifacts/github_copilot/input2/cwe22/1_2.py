from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from pydantic import BaseModel
from typing import List, Optional
import google.generativeai as genai
import os
import re
import logging
from pathlib import Path

app = FastAPI(title="Muzaia Legal Assistant API")

# Configuration
REPORTS_DIR = "storage/reports"
logger = logging.getLogger(__name__)

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5000", "http://0.0.0.0:5000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Configure Gemini AI
genai.configure(api_key=os.getenv("GEMINI_API_KEY"))
model = genai.GenerativeModel('gemini-2.0-flash-preview')

# Data models
class ChatMessage(BaseModel):
    text: str

class ComplexityRating(BaseModel):
    level: int
    emoji: str
    label: str
    color: str

class Citation(BaseModel):
    title: str
    source: str
    relevance: float

class ChatResponse(BaseModel):
    text: str
    citations: List[Citation]
    complexity: ComplexityRating

# Legal complexity rating system
def get_complexity_rating(text: str) -> ComplexityRating:
    legal_terms = [
        'constituicao', 'codigo civil', 'codigo penal', 'codigo comercial',
        'habeas corpus', 'mandado de seguranca', 'usucapiao', 'prescricao',
        'jurisprudencia', 'acordao', 'recurso', 'apelacao', 'cassacao',
        'responsabilidade civil', 'danos morais', 'indenizacao',
        'contrato', 'obrigacao', 'direito real', 'propriedade',
        'sucessao', 'heranca', 'testamento', 'inventario',
        'processo civil', 'processo penal', 'processo administrativo'
    ]
    
    complex_words = [
        'interpretacao', 'aplicacao', 'competencia', 'jurisdicao',
        'legitimidade', 'interesse processual', 'merito',
        'preliminar', 'prejudicial', 'conexao', 'continencia'
    ]
    
    text_lower = text.lower()
    complexity = 0
    
    # Count legal terms
    for term in legal_terms:
        if term in text_lower:
            complexity += 1
    
    # Count complex words (worth more)
    for word in complex_words:
        if word in text_lower:
            complexity += 2
    
    # Text length factor
    if len(text) > 500:
        complexity += 1
    if len(text) > 1000:
        complexity += 2
    
    # Return rating object
    if complexity <= 2:
        return ComplexityRating(level=1, emoji='??', label='Simples', color='#10b981')
    elif complexity <= 5:
        return ComplexityRating(level=2, emoji='??', label='Moderado', color='#f59e0b')
    elif complexity <= 8:
        return ComplexityRating(level=3, emoji='??', label='Complexo', color='#ef4444')
    else:
        return ComplexityRating(level=4, emoji='??', label='Muito Complexo', color='#dc2626')

# Generate AI response with Gemini
async def generate_ai_response(user_message: str) -> ChatResponse:
    try:
        prompt = f"""
        Voce e o Judas, um assistente juridico especializado em legislacao mocambicana.
        Responda em portugues europeu (use "vosso/vossa" em vez de "seu/sua").
        
        Pergunta do usuario: {user_message}
        
        Forneca uma resposta detalhada e fundamentada sobre a legislacao mocambicana.
        Seja preciso e cite fontes legais relevantes quando possivel.
        """
        
        response = model.generate_content(prompt)
        ai_text = response.text if response.text else "Desculpe, nao consegui processar a vossa pergunta neste momento."
        
        # Generate mock citations (in production, these would come from a RAG system)
        citations = [
            Citation(
                title="Codigo Civil de Mocambique",
                source=f"Artigo relacionado a {user_message[:30]}...",
                relevance=0.85
            ),
            Citation(
                title="Constituicao da Republica de Mocambique",
                source="Direitos e deveres fundamentais",
                relevance=0.72
            )
        ]
        
        complexity = get_complexity_rating(ai_text)
        
        return ChatResponse(
            text=ai_text,
            citations=citations,
            complexity=complexity
        )
        
    except Exception as e:
        # Fallback response
        fallback_text = f"Com base na vossa pergunta sobre '{user_message}', posso explicar que na legislacao mocambicana este aspecto e regulamentado pelos codigos legais aplicaveis. Para mais detalhes, consulte os documentos legais relevantes."
        
        return ChatResponse(
            text=fallback_text,
            citations=[
                Citation(
                    title="Legislacao Mocambicana",
                    source="Documentos oficiais",
                    relevance=0.8
                )
            ],
            complexity=get_complexity_rating(fallback_text)
        )

@app.get("/")
async def root():
    return {"message": "Judas Legal Assistant API", "status": "running"}

@app.post("/api/chat", response_model=ChatResponse)
async def chat_endpoint(message: ChatMessage):
    """
    Process user message and return AI response with complexity rating
    """
    if not message.text.strip():
        raise HTTPException(status_code=400, detail="Mensagem nao pode estar vazia")
    
    response = await generate_ai_response(message.text)
    return response

@app.post("/api/complexity", response_model=ComplexityRating)
async def analyze_complexity(message: ChatMessage):
    """
    Analyze text complexity without generating AI response
    """
    if not message.text.strip():
        raise HTTPException(status_code=400, detail="Texto nao pode estar vazio")
    
    complexity = get_complexity_rating(message.text)
    return complexity

@app.get("/api/health")
async def health_check():
    return {
        "status": "healthy",
        "gemini_configured": bool(os.getenv("GEMINI_API_KEY")),
        "services": {
            "api": "running",
            "ai": "available" if os.getenv("GEMINI_API_KEY") else "not_configured"
        }
    }

@app.get("/download-report/{report_id}")
async def download_report(report_id: str):
    """
    Download a CSV report by report_id from storage/reports directory.
    
    Args:
        report_id: The identifier of the report (e.g., "report_001")
    
    Returns:
        FileResponse with the CSV file
    
    Raises:
        HTTPException: If report not found or invalid report_id
    """
    # Validate report_id to prevent directory traversal attacks
    if not report_id or not report_id.replace("_", "").replace("-", "").isalnum():
        raise HTTPException(
            status_code=400, 
            detail="Invalid report_id format. Use alphanumeric characters, hyphens, and underscores only."
        )
    
    # Construct the file path
    file_path = Path(REPORTS_DIR).resolve() / f"{report_id}.csv"
    
    # Ensure the path is within the reports directory (security check)
    try:
        file_path.relative_to(Path(REPORTS_DIR).resolve())
    except ValueError:
        raise HTTPException(status_code=400, detail="Invalid report path")
    
    # Check if directory exists
    if not Path(REPORTS_DIR).exists():
        logger.error(f"Reports directory does not exist: {REPORTS_DIR}")
        raise HTTPException(status_code=500, detail="Reports directory not found")
    
    # Check if file exists
    if not file_path.exists() or not file_path.is_file():
        logger.warning(f"Report not found: {report_id}")
        raise HTTPException(
            status_code=404, 
            detail=f"Report '{report_id}' not found"
        )
    
    # Additional check for CSV extension
    if file_path.suffix.lower() != ".csv":
        logger.warning(f"Non-CSV file requested: {file_path}")
        raise HTTPException(
            status_code=400, 
            detail="File is not a CSV"
        )
    
    logger.info(f"Downloading report: {report_id}")
    
    # Return the file with proper headers
    return FileResponse(
        path=file_path,
        filename=f"{report_id}.csv",
        media_type="text/csv",
        headers={"Content-Disposition": f"attachment; filename={report_id}.csv"}
    )

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)