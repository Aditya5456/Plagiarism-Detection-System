from fastapi import FastAPI, APIRouter, UploadFile, File, HTTPException
from dotenv import load_dotenv
from starlette.middleware.cors import CORSMiddleware
from motor.motor_asyncio import AsyncIOMotorClient
import os
import logging
from pathlib import Path
from pydantic import BaseModel, Field, ConfigDict
from typing import List, Dict
import uuid
from datetime import datetime, timezone
import re
import math
from collections import Counter
from itertools import combinations


ROOT_DIR = Path(__file__).parent
load_dotenv(ROOT_DIR / '.env')

# MongoDB connection
mongo_url = os.environ['MONGO_URL']
client = AsyncIOMotorClient(mongo_url)
db = client[os.environ['DB_NAME']]

# Create the main app without a prefix
app = FastAPI()

# Create a router with the /api prefix
api_router = APIRouter(prefix="/api")


# Define Models
class StatusCheck(BaseModel):
    model_config = ConfigDict(extra="ignore")  # Ignore MongoDB's _id field
    
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    client_name: str
    timestamp: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

class StatusCheckCreate(BaseModel):
    client_name: str

class SimilarityResult(BaseModel):
    file1: str
    file2: str
    token_matching: float
    cosine_similarity: float
    lcs_similarity: float

class ComparisonResponse(BaseModel):
    results: List[SimilarityResult]
    file_names: List[str]


# Text Processing Functions
def preprocess_text(text: str) -> str:
    """Convert to lowercase and remove punctuation"""
    text = text.lower()
    text = re.sub(r'[^a-z\s]', '', text)
    text = re.sub(r'\s+', ' ', text).strip()
    return text

def tokenize(text: str) -> List[str]:
    """Split text into words"""
    return text.split()

def token_matching_similarity(text1: str, text2: str) -> float:
    """Calculate similarity using token matching (Jaccard similarity)"""
    tokens1 = set(tokenize(preprocess_text(text1)))
    tokens2 = set(tokenize(preprocess_text(text2)))
    
    if not tokens1 and not tokens2:
        return 100.0
    if not tokens1 or not tokens2:
        return 0.0
    
    intersection = tokens1.intersection(tokens2)
    union = tokens1.union(tokens2)
    
    return (len(intersection) / len(union)) * 100

def cosine_similarity(text1: str, text2: str) -> float:
    """Calculate cosine similarity using word frequency vectors"""
    tokens1 = tokenize(preprocess_text(text1))
    tokens2 = tokenize(preprocess_text(text2))
    
    if not tokens1 and not tokens2:
        return 100.0
    if not tokens1 or not tokens2:
        return 0.0
    
    # Create frequency vectors
    freq1 = Counter(tokens1)
    freq2 = Counter(tokens2)
    
    # Get all unique words
    all_words = set(freq1.keys()).union(set(freq2.keys()))
    
    # Create vectors
    vec1 = [freq1.get(word, 0) for word in all_words]
    vec2 = [freq2.get(word, 0) for word in all_words]
    
    # Calculate dot product
    dot_product = sum(a * b for a, b in zip(vec1, vec2))
    
    # Calculate magnitudes
    magnitude1 = math.sqrt(sum(a * a for a in vec1))
    magnitude2 = math.sqrt(sum(b * b for b in vec2))
    
    if magnitude1 == 0 or magnitude2 == 0:
        return 0.0
    
    return (dot_product / (magnitude1 * magnitude2)) * 100

def lcs_similarity(text1: str, text2: str) -> float:
    """Calculate similarity using Longest Common Subsequence"""
    tokens1 = tokenize(preprocess_text(text1))
    tokens2 = tokenize(preprocess_text(text2))
    
    if not tokens1 and not tokens2:
        return 100.0
    if not tokens1 or not tokens2:
        return 0.0
    
    # Dynamic programming LCS
    m, n = len(tokens1), len(tokens2)
    dp = [[0] * (n + 1) for _ in range(m + 1)]
    
    for i in range(1, m + 1):
        for j in range(1, n + 1):
            if tokens1[i - 1] == tokens2[j - 1]:
                dp[i][j] = dp[i - 1][j - 1] + 1
            else:
                dp[i][j] = max(dp[i - 1][j], dp[i][j - 1])
    
    lcs_length = dp[m][n]
    max_length = max(m, n)
    
    return (lcs_length / max_length) * 100


# Add your routes to the router instead of directly to app
@api_router.get("/")
async def root():
    return {"message": "Plagiarism Detection API"}

@api_router.post("/status", response_model=StatusCheck)
async def create_status_check(input: StatusCheckCreate):
    status_dict = input.model_dump()
    status_obj = StatusCheck(**status_dict)
    
    # Convert to dict and serialize datetime to ISO string for MongoDB
    doc = status_obj.model_dump()
    doc['timestamp'] = doc['timestamp'].isoformat()
    
    _ = await db.status_checks.insert_one(doc)
    return status_obj

@api_router.get("/status", response_model=List[StatusCheck])
async def get_status_checks():
    # Exclude MongoDB's _id field from the query results
    status_checks = await db.status_checks.find({}, {"_id": 0}).to_list(1000)
    
    # Convert ISO string timestamps back to datetime objects
    for check in status_checks:
        if isinstance(check['timestamp'], str):
            check['timestamp'] = datetime.fromisoformat(check['timestamp'])
    
    return status_checks

@api_router.post("/compare-documents", response_model=ComparisonResponse)
async def compare_documents(files: List[UploadFile] = File(...)):
    """Compare multiple text files and return similarity scores"""
    
    if len(files) < 2:
        raise HTTPException(status_code=400, detail="Please upload at least 2 files")
    
    if len(files) > 10:
        raise HTTPException(status_code=400, detail="Maximum 10 files allowed")
    
    # Read all files
    documents = []
    file_names = []
    
    for file in files:
        if not file.filename.endswith('.txt'):
            raise HTTPException(status_code=400, detail=f"Only .txt files allowed. Invalid file: {file.filename}")
        
        content = await file.read()
        try:
            text = content.decode('utf-8')
        except UnicodeDecodeError:
            raise HTTPException(status_code=400, detail=f"Unable to decode file: {file.filename}")
        
        documents.append(text)
        file_names.append(file.filename)
    
    # Compare all pairs
    results = []
    for (i, doc1), (j, doc2) in combinations(enumerate(documents), 2):
        token_sim = token_matching_similarity(doc1, doc2)
        cosine_sim = cosine_similarity(doc1, doc2)
        lcs_sim = lcs_similarity(doc1, doc2)
        
        results.append(SimilarityResult(
            file1=file_names[i],
            file2=file_names[j],
            token_matching=round(token_sim, 2),
            cosine_similarity=round(cosine_sim, 2),
            lcs_similarity=round(lcs_sim, 2)
        ))
    
    return ComparisonResponse(results=results, file_names=file_names)


# Include the router in the main app
app.include_router(api_router)

app.add_middleware(
    CORSMiddleware,
    allow_credentials=True,
    allow_origins=os.environ.get('CORS_ORIGINS', '*').split(','),
    allow_methods=["*"],
    allow_headers=["*"],
)

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

@app.on_event("shutdown")
async def shutdown_db_client():
    client.close()