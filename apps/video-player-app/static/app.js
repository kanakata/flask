const videoPlayer = document.getElementById('video-player');
const videoTitle = document.getElementById('video-title');
const videoMeta = document.getElementById('video-meta');
const videoList = document.getElementById('video-list');

const uploadForm = document.getElementById('upload-form');
const videoFileInput = document.getElementById('video-file');
const uploadBtn = document.getElementById('upload-btn');
const uploadProgressWrap = document.getElementById('upload-progress-wrap');
const uploadProgressBar = document.getElementById('upload-progress-bar');
const uploadStatus = document.getElementById('upload-status');

let currentFilename = null;

function setUploadStatus(msg, type = '') {
  uploadStatus.textContent = msg;
  uploadStatus.classList.remove('error', 'success');
  if (type) {
    uploadStatus.classList.add(type);
  }
}

async function loadPlaylist(selectFilename = null) {
  try {
    const res = await fetch('/api/videos');
    const videos = await res.json();

    videoList.innerHTML = '';

    if (videos.length === 0) {
      videoList.innerHTML =
        '<li class="video-item">No videos found in /videos folder.</li>';
      return;
    }

    let targetToPlay = null;

    videos.forEach((video, index) => {
      const li = document.createElement('li');
      li.className = 'video-item';
      li.dataset.filename = video.filename;

      li.innerHTML = `
                <div class="video-item-title">${video.title}</div>
                <div class="video-item-size">${video.size_mb} MB</div>
            `;

      li.addEventListener('click', () => playVideo(video));
      videoList.appendChild(li);

      if (selectFilename && video.filename === selectFilename) {
        targetToPlay = video;
      } else if (!currentFilename && index === 0) {
        targetToPlay = video;
      }
    });

    if (targetToPlay) {
      playVideo(targetToPlay, Boolean(selectFilename));
    } else if (currentFilename) {
      highlightActiveItem(currentFilename);
    }
  } catch (err) {
    videoList.innerHTML = '<li class="video-item">Failed to load videos.</li>';
  }
}

function highlightActiveItem(filename) {
  document.querySelectorAll('.video-item').forEach((item) => {
    item.classList.toggle('active', item.dataset.filename === filename);
  });
}

function playVideo(video, autoplay = true) {
  currentFilename = video.filename;
  videoPlayer.src = `/stream/${encodeURIComponent(video.filename)}`;
  videoTitle.textContent = video.title;
  videoMeta.textContent = `${video.size_mb} MB • ${video.filename}`;
  highlightActiveItem(video.filename);

  if (autoplay) {
    videoPlayer.play().catch(() => {});
  }
}

uploadForm.addEventListener('submit', (e) => {
  e.preventDefault();
  const file = videoFileInput.files[0];
  if (!file) return;

  const formData = new FormData();
  formData.append('video', file);

  uploadBtn.disabled = true;
  uploadProgressWrap.classList.remove('hidden');
  uploadProgressBar.style.width = '0%';
  setUploadStatus('Uploading... 0%');

  const xhr = new XMLHttpRequest();
  xhr.open('POST', '/api/upload');

  xhr.upload.onprogress = (event) => {
    if (event.lengthComputable) {
      const pct = Math.round((event.loaded / event.total) * 100);
      uploadProgressBar.style.width = `${pct}%`;
      setUploadStatus(`Uploading... ${pct}%`);
    }
  };

  xhr.onload = async () => {
    uploadBtn.disabled = false;
    let payload = {};
    try {
      payload = JSON.parse(xhr.responseText || '{}');
    } catch (_) {}

    if (xhr.status >= 200 && xhr.status < 300) {
      setUploadStatus(`Uploaded "${payload.video.filename}"`, 'success');
      videoFileInput.value = '';
      await loadPlaylist(payload.video.filename);
    } else {
      setUploadStatus(payload.error || 'Upload failed.', 'error');
    }
  };

  xhr.onerror = () => {
    uploadBtn.disabled = false;
    setUploadStatus('Network error during upload.', 'error');
  };

  xhr.send(formData);
});

loadPlaylist();
