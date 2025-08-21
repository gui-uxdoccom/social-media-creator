// Shared UI logic for MAD Social Media Agent

// Social Media Image Dimensions - must match backend config
const SOCIAL_MEDIA_DIMENSIONS = {
  instagram: {
    post: [1080, 1080, 'Square format - most versatile for feed'],
    story: [1080, 1776, 'Vertical 9:16 - full screen mobile (Leonardo optimized)'],
    reel: [1080, 1776, 'Vertical 9:16 - engagement friendly (Leonardo)'],
    carousel: [1080, 1350, 'Portrait 4:5 - multiple images'],
    video: [1080, 1776, 'Vertical 9:16 - native video (Leonardo)']
  },
  facebook: {
    post: [1080, 1080, 'Square format - works best in feed'],
    story: [1080, 1776, 'Vertical 9:16 - mobile full screen (Leonardo)'],
    reel: [1080, 1776, 'Vertical 9:16 - engagement friendly (Leonardo)'],
    carousel: [1080, 566, 'Landscape 1.91:1 - multi images'],
    video: [1280, 720, 'Landscape 16:9 - standard video']
  },
  tiktok: {
    post: [1080, 1776, 'Vertical 9:16 - native TikTok (Leonardo)'],
    story: [1080, 1776, 'Vertical 9:16 - same as posts'],
    reel: [1080, 1776, 'Vertical 9:16 - all video content'],
    carousel: [1080, 1776, 'Vertical 9:16 - slides (coming soon)'],
    video: [1080, 1776, 'Vertical 9:16 - native video']
  },
  twitter: {
    post: [1280, 720, 'Landscape 16:9 - best engagement'],
    story: [1080, 1776, 'Vertical 9:16 - story-like content'],
    reel: [720, 1280, 'Vertical 9:16 - video content'],
    carousel: [1280, 720, 'Landscape 16:9 - multiple images'],
    video: [1280, 720, 'Landscape 16:9 - standard video']
  }
};

function updateImageDimensions() {
  const channelSelect = document.getElementById('channel');
  const postTypeSelect = document.getElementById('post_type');
  const dimensionInfo = document.getElementById('dimensionInfo');
  if (!channelSelect || !postTypeSelect || !dimensionInfo) return;

  const channel = channelSelect.value;
  const postType = postTypeSelect.value;
  if (SOCIAL_MEDIA_DIMENSIONS[channel] && SOCIAL_MEDIA_DIMENSIONS[channel][postType]) {
    const [w, h, desc] = SOCIAL_MEDIA_DIMENSIONS[channel][postType];
    dimensionInfo.innerHTML = `📏 Image will be generated at <strong>${w} × ${h}px</strong> - ${desc}`;
    dimensionInfo.className = 'text-info';
  } else {
    dimensionInfo.innerHTML = '📏 Using default dimensions (1080 × 1080px)';
    dimensionInfo.className = 'text-muted';
  }

  // Disable not-yet-implemented options
  const options = postTypeSelect.querySelectorAll('option');
  options.forEach((option) => {
    if (option.value === 'carousel' || option.value === 'video') {
      option.disabled = true;
      option.textContent = option.textContent
        .replace('🎠 Carousel', '🎠 Carousel (Coming Soon)')
        .replace('🎥 Video', '🎥 Video (Coming Soon)');
    }
  });

  if (postType === 'carousel' || postType === 'video') {
    postTypeSelect.value = 'post';
    updateImageDimensions();
  }
}

// Progress UI
const progressSteps = [
  { percent: 10, message: 'Connecting to AI services...', delay: 500 },
  { percent: 25, message: 'Generating caption content...', delay: 2000 },
  { percent: 40, message: 'Creating compelling headline...', delay: 1500 },
  { percent: 55, message: 'Adding hashtags and CTA...', delay: 1000 },
  { percent: 70, message: 'Generating image with Leonardo.Ai...', delay: 3000 },
  { percent: 85, message: 'Processing and optimizing...', delay: 2000 },
  { percent: 95, message: 'Finalizing your post...', delay: 2000 },
  { percent: 100, message: 'Complete! Preparing results...', delay: 500 }
];

function wireProgressHandlers() {
  const mainForm = document.getElementById('mainForm');
  const regenerateForm = document.getElementById('regenerateForm');
  const generateBtn = document.getElementById('generateBtn');
  const regenerateBtn = document.getElementById('regenerateBtn');
  const progressContainer = document.getElementById('progressContainer');
  const progressBar = document.getElementById('progressBar');
  const progressText = document.getElementById('progressText');
  const progressStatus = document.getElementById('progressStatus');
  const previewSection = document.querySelector('.card.shadow-sm.mb-3');
  const actionButtons = document.querySelector('.text-center.mb-5');

  let currentStep = 0;

  function updateProgress() {
    if (!progressBar || !progressText || !progressStatus) return;
    if (currentStep < progressSteps.length) {
      const step = progressSteps[currentStep];
      progressBar.style.width = step.percent + '%';
      progressBar.setAttribute('aria-valuenow', step.percent);
      progressText.textContent = step.percent + '%';
      progressStatus.innerHTML = '<small>' + step.message + '</small>';
      currentStep++;
      setTimeout(updateProgress, step.delay);
    }
  }

  function startProgress(isRegenerate = false) {
    if (isRegenerate && previewSection) {
      previewSection.style.opacity = '0.3';
      previewSection.style.transition = 'opacity 0.3s ease';
      if (actionButtons) actionButtons.style.display = 'none';
    }
    if (progressContainer) progressContainer.style.display = 'block';
    if (isRegenerate && regenerateBtn) {
      regenerateBtn.disabled = true;
      regenerateBtn.innerHTML = '⏳ Re-generating...';
    } else if (generateBtn) {
      generateBtn.disabled = true;
      generateBtn.innerHTML = '⏳ Generating...';
    }
    currentStep = 0;
    if (progressBar) progressBar.style.width = '0%';
    if (progressText) progressText.textContent = '0%';
    updateProgress();
    if (progressContainer) progressContainer.scrollIntoView({ behavior: 'smooth' });
  }

  function resetProgress() {
    if (progressContainer) progressContainer.style.display = 'none';
    if (generateBtn) {
      generateBtn.disabled = false;
      generateBtn.innerHTML = '🚀 Generate Post';
    }
    if (regenerateBtn) {
      regenerateBtn.disabled = false;
      regenerateBtn.innerHTML = '🔁 Re-generate';
    }
    currentStep = 0;
    if (progressBar) progressBar.style.width = '0%';
    if (progressText) progressText.textContent = '0%';
    if (progressStatus) progressStatus.innerHTML = '<small>Initializing...</small>';
    if (previewSection) previewSection.style.display = '';
    if (actionButtons) actionButtons.style.display = '';
  }

  if (mainForm) mainForm.addEventListener('submit', () => startProgress(false));
  if (regenerateForm) regenerateForm.addEventListener('submit', () => startProgress(true));
  if (document.querySelector('.card img')) resetProgress();
}

// Global helpers for actions used in templates
function confirmDeleteFromMain(postId, postTitle) {
  const confirmed = confirm(`Are you sure you want to delete the post "${postTitle}"?\n\nThis action cannot be undone.`);
  if (confirmed) {
    const form = document.getElementById('deleteForm');
    if (!form) return;
    form.action = `/delete-post/${postId}`;
    form.submit();
  }
}

function confirmDelete(postId, postTitle) {
  const confirmed = confirm(`Are you sure you want to delete the post "${postTitle}"?\n\nThis action cannot be undone.`);
  if (confirmed) {
    const form = document.getElementById('deleteForm');
    if (!form) return;
    form.action = `/delete-post/${postId}`;
    form.submit();
  }
}

function confirmSendEmail(postId, postTitle) {
  const confirmed = confirm(`Send email notification for the post "${postTitle}"?`);
  if (confirmed) {
    const form = document.getElementById('emailForm');
    if (!form) return;
    form.action = `/send-email/${postId}`;
    form.submit();
  }
}

// Expose to window for inline handlers
window.updateImageDimensions = updateImageDimensions;
window.confirmDeleteFromMain = confirmDeleteFromMain;
window.confirmDelete = confirmDelete;
window.confirmSendEmail = confirmSendEmail;

document.addEventListener('DOMContentLoaded', () => {
  try { updateImageDimensions(); } catch (e) {}
  wireProgressHandlers();
  // Delegated handlers for action buttons
  document.body.addEventListener('click', (e) => {
    const delBtn = e.target.closest('.js-delete-post');
    if (delBtn) {
      e.preventDefault();
      const id = delBtn.getAttribute('data-id');
      const title = delBtn.getAttribute('data-title') || '';
      confirmDelete(Number(id), title);
      return;
    }
    const emailBtn = e.target.closest('.js-send-email');
    if (emailBtn) {
      e.preventDefault();
      const id = emailBtn.getAttribute('data-id');
      const title = emailBtn.getAttribute('data-title') || '';
      confirmSendEmail(Number(id), title);
      return;
    }
  });
});
