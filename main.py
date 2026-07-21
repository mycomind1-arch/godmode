from fastapi import FastAPI, UploadFile, File, Form, HTTPException
from fastapi.responses import HTMLResponse, FileResponse
from fastapi.staticfiles import StaticFiles
from pathlib import Path
import shutil
from reportlab.lib.pagesizes import letter
from reportlab.pdfgen import canvas
from PIL import Image
import io

app = FastAPI(title="Godmode Picture Book Builder")

# Create directories
Path("uploads").mkdir(exist_ok=True)
Path("output").mkdir(exist_ok=True)

@app.get("/", response_class=HTMLResponse)
async def home():
    return """
    <!DOCTYPE html>
    <html>
    <head>
        <title>Godmode Picture Book</title>
        <script src="https://cdn.tailwindcss.com"></script>
        <style>
            .drop-zone { transition: all 0.3s; }
            .drop-zone.dragover { background-color: #4f46e5; color: white; transform: scale(1.02); }
        </style>
    </head>
    <body class="bg-zinc-950 text-white">
        <div class="max-w-4xl mx-auto p-8">
            <h1 class="text-6xl font-bold text-center mb-4 bg-gradient-to-r from-purple-400 to-pink-400 bg-clip-text text-transparent">GODMODE PICTURE BOOK</h1>
            <p class="text-center text-xl text-zinc-400 mb-12">Drag. Drop. Become legend.</p>
            
            <div id="dropzone" class="drop-zone border-4 border-dashed border-zinc-700 rounded-3xl p-16 text-center cursor-pointer min-h-[400px] flex items-center justify-center">
                <div>
                    <div class="text-6xl mb-4">📸</div>
                    <p class="text-2xl mb-2">Drop groups of pictures here</p>
                    <p class="text-zinc-500">or click to select</p>
                </div>
            </div>
            
            <input type="file" id="fileInput" multiple accept="image/*" class="hidden">
            
            <div id="preview" class="mt-8 grid grid-cols-2 md:grid-cols-3 gap-4"></div>
            
            <button onclick="generatePDF()" class="mt-8 w-full bg-gradient-to-r from-purple-600 to-pink-600 hover:from-purple-500 hover:to-pink-500 py-6 rounded-2xl text-2xl font-bold transition-all">
                ✨ GENERATE PICTURE BOOK PDF ✨
            </button>
        </div>

        <script>
            let files = [];
            const dropzone = document.getElementById('dropzone');
            const fileInput = document.getElementById('fileInput');
            const preview = document.getElementById('preview');

            dropzone.addEventListener('click', () => fileInput.click());
            fileInput.addEventListener('change', handleFiles);

            dropzone.addEventListener('dragover', (e) => {
                e.preventDefault();
                dropzone.classList.add('dragover');
            });

            dropzone.addEventListener('dragleave', () => dropzone.classList.remove('dragover'));

            dropzone.addEventListener('drop', (e) => {
                e.preventDefault();
                dropzone.classList.remove('dragover');
                handleFiles(e.dataTransfer);
            });

            function handleFiles(source) {
                const fileList = source.files || source;
                for (let file of fileList) {
                    if (file.type.startsWith('image/')) {
                        files.push(file);
                        const reader = new FileReader();
                        reader.onload = (e) => {
                            const div = document.createElement('div');
                            div.className = 'bg-zinc-900 rounded-2xl overflow-hidden';
                            div.innerHTML = `<img src="${e.target.result}" class="w-full h-48 object-cover">`;
                            preview.appendChild(div);
                        };
                        reader.readAsDataURL(file);
                    }
                }
            }

            async function generatePDF() {
                if (files.length === 0) return alert("Drop some pictures first, mortal");
                
                const formData = new FormData();
                files.forEach((file, i) => formData.append('files', file));
                
                const res = await fetch('/generate', { method: 'POST', body: formData });
                const blob = await res.blob();
                const url = URL.createObjectURL(blob);
                const a = document.createElement('a');
                a.href = url;
                a.download = 'godmode-picture-book.pdf';
                a.click();
            }
        </script>
    </body>
    </html>
    """

@app.post("/generate")
async def generate_pdf(files: list[UploadFile] = File(...)):
    if not files:
        raise HTTPException(400, "No images uploaded")
    
    pdf_path = Path("output/godmode_book.pdf")
    
    c = canvas.Canvas(str(pdf_path), pagesize=letter)
    width, height = letter
    
    for i, uploaded_file in enumerate(files):
        # Save image temporarily
        img_data = await uploaded_file.read()
        img = Image.open(io.BytesIO(img_data))
        
        # Scale to fit page
        img_width, img_height = img.size
        aspect = img_width / img_height
        
        if aspect > 1:
            new_width = width * 0.9
            new_height = new_width / aspect
        else:
            new_height = height * 0.8
            new_width = new_height * aspect
        
        x = (width - new_width) / 2
        y = (height - new_height) / 2
        
        # Draw image
        img_path = f"uploads/temp_{i}.jpg"
        img.save(img_path)
        c.drawImage(img_path, x, y, width=new_width, height=new_height, preserveAspectRatio=True)
        
        # Add page number / title
        c.setFont("Helvetica-Bold", 12)
        c.drawCentredString(width/2, 30, f"Page {i+1} - Godmode Creation")
        
        c.showPage()
    
    c.save()
    
    return FileResponse(pdf_path, media_type='application/pdf', filename='godmode_picture_book.pdf')

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)