const fetchForm = document.getElementById('fetch-form');
const urlInput = document.getElementById('url-input');
const fetchBtn = document.getElementById('fetch-btn');
const statusBanner = document.getElementById('status-banner');
const videoCard = document.getElementById('video-card');

const videoThumb = document.getElementById('video-thumb');
const videoTitle = document.getElementById('video-title');
const videoChannel = document.getElementById('video-channel');
const videoDuration = document.getElementById('video-duration');
const formatSelect = document.getElementById('format-select');
const downloadBtn = document.getElementById('download-btn');

let currentUrl = '';

function showStatus(message, isError = false) {
  statusBanner.textContent = message;
  statusBanner.classList.toggle('error', isError);
  statusBanner.classList.remove('hidden');
}

function hideStatus() {
  statusBanner.classList.add('hidden');
}

function setLoading(isLoading) {
  fetchBtn.disabled = isLoading;
  fetchBtn.textContent = isLoading ? 'Fetching...' : 'Fetch';
}

fetchForm.addEventListener('submit', async (e) => {
  e.preventDefault();
  const url = urlInput.value.trim();
  if (!url) return;

  hideStatus();
  videoCard.classList.add('hidden');
  setLoading(true);

  try {
    const response = await fetch('/api/info', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ url }),
    });

    const data = await response.json();
    if (!response.ok) {
      throw new Error(data.error || 'Failed to fetch video metadata.');
    }

    currentUrl = url;
    renderVideoCard(data);
  } catch (err) {
    showStatus(err.message, true);
  } finally {
    setLoading(false);
  }
});

function renderVideoCard(data) {
  videoThumb.src = data.thumbnail;
  videoTitle.textContent = data.title;
  videoChannel.textContent = data.channel || 'Unknown Channel';
  videoDuration.textContent = data.duration || '0:00';

  formatSelect.innerHTML = '';
  data.formats.forEach((fmt) => {
    const option = document.createElement('option');
    option.value = fmt.format_id;
    option.textContent = fmt.label;
    formatSelect.appendChild(option);
  });

  videoCard.classList.remove('hidden');
}

downloadBtn.addEventListener('click', () => {
  if (!currentUrl || !formatSelect.value) return;

  const params = new URLSearchParams({
    url: currentUrl,
    format_id: formatSelect.value,
  });

  // Trigger browser file download via Flask streaming/file endpoint
  window.location.href = `/api/download?${params.toString()}`;
});
