def chunk_text(pages, chunk_size=500, overlap=100):
    if not 0 <= overlap < chunk_size:
        raise ValueError("Invalid chunk size or overlap")

    chunks = []
    
    for page in pages:
        text = page["text"].strip()
        
        if not text:
            continue
        
        start = 0
        
        while start < len(text):
            end = start + chunk_size
            
            chunks.append({
                "chunk_id": len(chunks) + 1,
                "page_number": page["page_number"],
                "text": text[start:end]
            })
            
            if end >= len(text):
                break
                
            start = end - overlap
       
    return chunks