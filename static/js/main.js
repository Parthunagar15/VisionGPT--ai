// // ========================
// // visiongpt — Main JS
// // ========================

document.addEventListener('DOMContentLoaded', () => {
  initNavbar();
  initFlashMessages();
  initFaqKeyboard();

  // Allow Enter key in textarea (Ctrl+Enter to generate)
  const promptInput = document.getElementById('promptInput');
  if (promptInput) {
    promptInput.addEventListener('keydown', (e) => {
      if (e.key === 'Enter' && (e.ctrlKey || e.metaKey)) {
        e.preventDefault();
        generateParallelImages();
      }
    });
  }
});

// ---- NAVBAR ----
function initNavbar() {
  const hamburger = document.getElementById('hamburger');
  const mobileMenu = document.getElementById('mobileMenu');
  const navbar = document.getElementById('navbar');

  if (hamburger && mobileMenu) {
    hamburger.addEventListener('click', () => {
      mobileMenu.classList.toggle('open');
    });
    // Close on outside click
    document.addEventListener('click', (e) => {
      if (!navbar.contains(e.target)) {
        mobileMenu.classList.remove('open');
      }
    });
  }

  // Scroll shadow
  window.addEventListener('scroll', () => {
    if (navbar) {
      navbar.style.background = window.scrollY > 20
        ? 'rgba(10,10,15,0.98)'
        : 'rgba(10,10,15,0.85)';
    }
  });
}

// ---- FLASH MESSAGES ----
function initFlashMessages() {
  const flashes = document.querySelectorAll('.flash');
  flashes.forEach(flash => {
    setTimeout(() => {
      flash.style.opacity = '0';
      flash.style.transition = 'opacity 0.5s ease';
      setTimeout(() => flash.remove(), 500);
    }, 3500);
  });
}

// ---- PARALLEL IMAGE GENERATION ----
async function generateParallelImages() {
  const promptInput = document.getElementById('promptInput');
  const generateBtn = document.getElementById('generateBtn');
  const compareGrid = document.getElementById('compareGrid');
  
  const prompt = promptInput.value.trim();

  if (!prompt) {
    showToast('Please enter a prompt first.', 'error');
    promptInput.focus();
    return;
  }

  // Loading state on main button
  const btnText = generateBtn.querySelector('.btn-text');
  const btnLoading = generateBtn.querySelector('.btn-loading');
  generateBtn.disabled = true;
  btnText.style.display = 'none';
  btnLoading.style.display = 'inline';
  
  // Grid show karo
  compareGrid.style.display = 'grid';

  const models = ['clipdrop', 'dalle3', 'stablediffusion'];

  // Sabhi boxes ko loading state mein reset karo aur download button hide karo
  models.forEach(model => {
    const box = document.getElementById(`result-${model}`);
    if(box) {
        box.querySelector('img').style.display = 'none';
        
        // Hide download button initially
        const actions = box.querySelector('.result-actions');
        if(actions) actions.style.display = 'none';
        
        const placeholder = box.querySelector('.result-placeholder');
        placeholder.style.display = 'flex';
        placeholder.innerHTML = `<div class="spinner"></div><p style="margin-top: 14px; color: var(--text-sub); font-size: 0.85rem;">Generating...</p>`;
    }
  });

  // Ek sath teeno API calls run karo (Parallel execution)
  const fetchPromises = models.map(model => fetchModelImage(prompt, model));

  // Wait for all to finish (chahe pass ho ya fail)
  await Promise.allSettled(fetchPromises);

  // Button wapas normal karo
  generateBtn.disabled = false;
  btnText.style.display = 'inline';
  btnLoading.style.display = 'none';
  showToast('Generation request complete! 🎨', 'success');
}

// Single model API call
async function fetchModelImage(prompt, aiModel) {
  const box = document.getElementById(`result-${aiModel}`);
  if (!box) return;
  
  const placeholder = box.querySelector('.result-placeholder');
  const imgEl = box.querySelector('img');

  try {
    const response = await fetch('/generate/', {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
        'X-CSRFToken': CSRF_TOKEN,
      },
      body: JSON.stringify({ prompt: prompt, ai_model: aiModel }), 
    });

    const data = await response.json();

    if (response.ok && data.success) {
      // Image show karo
      imgEl.src = data.image;
      imgEl.style.display = 'block';
      placeholder.style.display = 'none';
      
      // Download button show karo
      const actions = box.querySelector('.result-actions');
      if(actions) actions.style.display = 'block';

      // Update credit count safely
      const creditInfo = document.getElementById('creditInfo');
      if (creditInfo) {
        creditInfo.innerHTML = `You have <strong>${data.credits_left}</strong> credits left`;
      }
    } else {
      // Model error
      placeholder.innerHTML = `
        <div style="text-align:center; padding: 20px;">
          <div style="font-size: 1.5rem; margin-bottom: 10px;">❌</div>
          <p style="color: #fca5a5; font-size: 0.85rem;">${data.error || 'Generation failed'}</p>
        </div>
      `;
    }
  } catch (err) {
    // Network error
    placeholder.innerHTML = `
      <div style="text-align:center; padding: 20px;">
        <div style="font-size: 1.5rem; margin-bottom: 10px;">❌</div>
        <p style="color: #fca5a5; font-size: 0.85rem;">Network error</p>
      </div>
    `;
  }
}

// ---- DOWNLOAD IMAGE ----
function downloadSpecificImage(imgId, modelName) {
  const img = document.getElementById(imgId);
  if (!img || !img.src) return;

  const a = document.createElement('a');
  a.href = img.src;
  // File name format: visiongpt-ClipDrop-timestamp.png
  a.download = `visiongpt-${modelName}-${Date.now()}.png`; 
  document.body.appendChild(a);
  a.click();
  document.body.removeChild(a);
  showToast(`${modelName} image downloading…`, 'success');
}

// ---- FAQ ----
function toggleFaq(btn) {
  const answer = btn.nextElementSibling;
  const isOpen = answer.classList.contains('open');

  // Close all
  document.querySelectorAll('.faq-a').forEach(a => a.classList.remove('open'));
  document.querySelectorAll('.faq-q').forEach(q => q.classList.remove('open'));

  if (!isOpen) {
    answer.classList.add('open');
    btn.classList.add('open');
  }
}

function initFaqKeyboard() {
  document.querySelectorAll('.faq-q').forEach(btn => {
    btn.addEventListener('keydown', (e) => {
      if (e.key === 'Enter' || e.key === ' ') {
        e.preventDefault();
        toggleFaq(btn);
      }
    });
  });
}

// ---- TOAST ----
function showToast(message, type = 'success') {
  const toast = document.createElement('div');
  toast.className = `flash flash-${type}`;
  toast.textContent = message;
  toast.style.cssText = `
    position: fixed; bottom: 24px; right: 24px; z-index: 999;
    animation: slideDown 0.3s ease; max-width: 300px;
  `;

  const container = document.getElementById('toastContainer') || (() => {
    const div = document.createElement('div');
    div.id = 'toastContainer';
    document.body.appendChild(div);
    return div;
  })();

  container.appendChild(toast);
  setTimeout(() => {
    toast.style.opacity = '0';
    toast.style.transition = 'opacity 0.4s ease';
    setTimeout(() => toast.remove(), 400);
  }, 2800);
}
// ---- DOWNLOAD IMAGE FROM URL (For Dashboard) ----
function downloadImageFromUrl(url, promptText) {
  if (!url) return;

  const a = document.createElement('a');
  a.href = url;
  
  // Prompt text se ek safe file name banate hain (pehle 15 characters)
  let safeName = promptText 
    ? promptText.substring(0, 15).replace(/[^a-z0-9]/gi, '_').toLowerCase() 
    : 'gallery_image';
    
  a.download = `visiongpt-${safeName}-${Date.now()}.png`;
  
  document.body.appendChild(a);
  a.click();
  document.body.removeChild(a);
  
  showToast('Image downloading…', 'success');
}