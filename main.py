from fastapi import FastAPI, File, UploadFile, Header, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
import pandas as pd
from io import StringIO
import io

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.post("/upload")
async def upload_file(
    file: UploadFile = File(...),
    x_upload_token_3056: str = Header(None),
    request: Request = None  # For Vercel proxy fix if needed
):
    # Auth check
    if x_upload_token_3056 != "o16hrb3objnq5ic8":
        raise HTTPException(status_code=401, detail="Unauthorized")

    # File type check
    allowed_types = {".csv": "text/csv", ".json": "application/json", ".txt": "text/plain"}
    ext = "." + file.filename.split(".")[-1].lower()
    if ext not in allowed_types:
        raise HTTPException(status_code=400, detail="Bad Request: Invalid file type")

    # Size check (91KB = 93184 bytes)
    contents = await file.read()
    if len(contents) > 93184:
        raise HTTPException(status_code=413, detail="Payload Too Large")

    # Only process CSV
    if ext != ".csv":
        raise HTTPException(status_code=400, detail="Only CSV processing supported")

    # Parse CSV
    try:
        df = pd.read_csv(io.BytesIO(contents))
    except:
        raise HTTPException(status_code=400, detail="Invalid CSV")

    if df.empty:
        raise HTTPException(status_code=400, detail="Empty file")

    # Compute stats
    rows = len(df)
    columns = df.columns.tolist()
    total_value = df['value'].sum()
    category_counts = df['category'].value_counts().to_dict()

    return {
        "email": "22f2000984@ds.study.iitm.ac.in",
        "filename": file.filename,
        "rows": rows,
        "columns": columns,
        "totalValue": round(total_value, 1),
        "categoryCounts": category_counts
    }
    #