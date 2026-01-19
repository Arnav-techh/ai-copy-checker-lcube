const pdfInput = document.getElementById("pdfUpload");
const fileName = document.getElementById("fileName");
const btn = document.getElementById("checkBtn");
const status = document.getElementById("status");

// Result card (same mock-card)
const resultCard = document.querySelector(".mock-card");

// 🔒 HIDE RESULT ON PAGE LOAD
resultCard.style.display = "none";

/* ================= FILE NAME ================= */

pdfInput.addEventListener("change", () => {
  if (pdfInput.files.length) {
    fileName.textContent = pdfInput.files[0].name;
  }
});

/* ================= MAIN FLOW ================= */

btn.onclick = async () => {
  if (!pdfInput.files.length) {
    alert("Please upload a PDF");
    return;
  }

  status.textContent = "Extracting text from PDF...";

  try {
    const pdfFile = pdfInput.files[0];
    const text = await extractTextFromPDF(pdfFile);

    if (!text || text.trim().length < 50) {
      alert("No readable text found. Please upload a clear copy.");
      status.textContent = "";
      return;
    }

    status.textContent = "Evaluating answer sheet...";

    const res = await fetch("http://127.0.0.1:5000/evaluate", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ student_text: text })
    });

    if (!res.ok) {
      throw new Error("Evaluation failed");
    }

    const data = await res.json();

    renderResult(data);

    status.textContent = "Evaluation completed";

  } catch (err) {
    console.error(err);
    status.textContent = "Evaluation failed. Please try later.";
    alert("AI service busy. Please retry after some time.");
  }
};

/* ================= PDF + OCR ================= */

async function extractTextFromPDF(file) {
  const pdfjsLib = window["pdfjs-dist/build/pdf"];
  pdfjsLib.GlobalWorkerOptions.workerSrc =
    "https://cdnjs.cloudflare.com/ajax/libs/pdf.js/3.11.174/pdf.worker.min.js";

  const arrayBuffer = await file.arrayBuffer();
  const pdf = await pdfjsLib.getDocument({ data: arrayBuffer }).promise;

  let fullText = "";

  for (let i = 1; i <= pdf.numPages; i++) {
    const page = await pdf.getPage(i);
    const content = await page.getTextContent();

    if (content.items.length > 0) {
      fullText += content.items.map(i => i.str).join(" ") + "\n";
    } else {
      const viewport = page.getViewport({ scale: 2 });
      const canvas = document.createElement("canvas");
      const ctx = canvas.getContext("2d");

      canvas.height = viewport.height;
      canvas.width = viewport.width;

      await page.render({ canvasContext: ctx, viewport }).promise;

      const { data } = await Tesseract.recognize(canvas, "eng");
      fullText += data.text + "\n";
    }
  }

  return fullText;
}

/* ================= RESULT UI ================= */

function renderResult(data) {
  // 👀 SHOW RESULT ONLY AFTER EVALUATION
  resultCard.style.display = "block";

  let total = data.marks ?? 0;

  // 6 questions table (UI only)
  resultCard.innerHTML = `
    <h4>Answer Sheet Analysis</h4>

    ${[1,2,3,4,5,6].map(q => `
      <div class="row">
        <span>Question ${q}</span>
        <span>— / 5</span>
      </div>
    `).join("")}

    <div class="total">
      <span>Total Score</span>
      <strong>${total} / 30</strong>
    </div>
  `;
}
