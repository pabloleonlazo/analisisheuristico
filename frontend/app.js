const API_BASE = window.location.hostname === 'localhost' || window.location.hostname === '127.0.0.1'
  ? 'http://localhost:8000'
  : '/api';

const form = document.getElementById('analysis-form');
const urlInput = document.getElementById('url-input');
const submitBtn = document.getElementById('submit-btn');

const sections = {
  form: document.getElementById('form-section'),
  loading: document.getElementById('loading-section'),
  results: document.getElementById('results-section'),
  error: document.getElementById('error-section'),
};

function show(name) {
  Object.entries(sections).forEach(([key, el]) => {
    el.classList.toggle('hidden', key !== name);
  });
}

// Loading steps animation
const steps = ['step-1', 'step-2', 'step-3', 'step-4'];
let stepInterval = null;

function startLoadingAnimation() {
  let current = 0;
  steps.forEach(id => {
    const el = document.getElementById(id);
    el.classList.remove('active', 'done');
  });
  document.getElementById(steps[0]).classList.add('active');

  stepInterval = setInterval(() => {
    if (current < steps.length - 1) {
      document.getElementById(steps[current]).classList.remove('active');
      document.getElementById(steps[current]).classList.add('done');
      current++;
      document.getElementById(steps[current]).classList.add('active');
    }
  }, 1800);
}

function stopLoadingAnimation() {
  clearInterval(stepInterval);
  steps.forEach(id => {
    document.getElementById(id).classList.add('done');
    document.getElementById(id).classList.remove('active');
  });
}

// Simple markdown-to-HTML renderer
function renderMarkdown(text) {
  let html = text
    // Escape HTML first
    .replace(/&/g, '&amp;')
    .replace(/</g, '&lt;')
    .replace(/>/g, '&gt;')
    // Headers
    .replace(/^### (.+)$/gm, '<h3>$1</h3>')
    .replace(/^## (.+)$/gm, '<h2>$1</h2>')
    .replace(/^# (.+)$/gm, '<h1>$1</h1>')
    // Bold
    .replace(/\*\*(.+?)\*\*/g, '<strong>$1</strong>')
    // Italic
    .replace(/\*(.+?)\*/g, '<em>$1</em>')
    // Code inline
    .replace(/`(.+?)`/g, '<code>$1</code>')
    // Unordered lists
    .replace(/^[-*] (.+)$/gm, '<li>$1</li>')
    // Ordered lists
    .replace(/^\d+\. (.+)$/gm, '<li>$1</li>')
    // Wrap consecutive <li> in <ul>
    .replace(/(<li>.*<\/li>\n?)+/g, match => `<ul>${match}</ul>`)
    // Paragraphs: double newline becomes paragraph
    .replace(/\n\n+/g, '</p><p>')
    // Single newlines
    .replace(/\n/g, '<br/>')
    // Wrap in paragraphs
    .replace(/^(?!<[hul])(.+)/gm, (_, line) => line.trim() ? line : '');

  // Add score colorization: detect "Puntuación: X/10"
  html = html.replace(/(Puntuación[^:]*:\s*)(\d+)\/10/g, (_, prefix, score) => {
    const n = parseInt(score);
    const cls = n >= 7 ? 'score-high' : n >= 5 ? 'score-mid' : 'score-low';
    return `${prefix}<span class="score-badge ${cls}">${score}</span><span style="color:var(--text-dim)">/10</span>`;
  });

  return `<p>${html}</p>`;
}

form.addEventListener('submit', async (e) => {
  e.preventDefault();
  const url = urlInput.value.trim();
  if (!url) return;

  show('loading');
  startLoadingAnimation();
  submitBtn.disabled = true;

  try {
    const response = await fetch(`${API_BASE}/analyze`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ url }),
    });

    const data = await response.json();

    if (!response.ok) {
      throw new Error(data.detail || 'Error desconocido del servidor');
    }

    stopLoadingAnimation();

    document.getElementById('result-url').textContent = data.url;
    document.getElementById('analysis-content').innerHTML = renderMarkdown(data.analysis);

    show('results');
  } catch (err) {
    stopLoadingAnimation();
    document.getElementById('error-message').textContent = err.message || 'No se pudo completar el análisis.';
    show('error');
  } finally {
    submitBtn.disabled = false;
  }
});

document.getElementById('new-analysis-btn').addEventListener('click', () => {
  show('form');
  urlInput.value = '';
  urlInput.focus();
});

document.getElementById('retry-btn').addEventListener('click', () => {
  show('form');
  urlInput.focus();
});

document.getElementById('copy-btn').addEventListener('click', () => {
  const content = document.getElementById('analysis-content').innerText;
  navigator.clipboard.writeText(content).then(() => {
    const btn = document.getElementById('copy-btn');
    btn.textContent = '✅ Copiado';
    setTimeout(() => { btn.textContent = '📋 Copiar'; }, 2000);
  });
});

// Auto-focus URL input on load
urlInput.focus();
