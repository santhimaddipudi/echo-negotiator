const micBtn = document.getElementById('mic-btn');
const statusEl = document.getElementById('status');
const transcriptEl = document.getElementById('transcript');

const WS_URL = `ws://${location.host}/ws/voice`;
const SAMPLE_RATE = 16000;
const CHUNK_MS = 30;
const CHUNK_SAMPLES = (SAMPLE_RATE * CHUNK_MS) / 1000; // 480 samples

let ws = null;
let audioCtx = null;
let mediaStream = null;
let processor = null;
let isConnected = false;

// Audio playback queue
let playbackQueue = [];
let isPlaying = false;

micBtn.addEventListener('click', () => {
  if (isConnected) {
    disconnect();
  } else {
    connect();
  }
});

async function connect() {
  try {
    statusEl.textContent = 'Connecting...';
    audioCtx = new AudioContext({ sampleRate: SAMPLE_RATE });
    mediaStream = await navigator.mediaDevices.getUserMedia({ audio: true, video: false });

    ws = new WebSocket(WS_URL);
    ws.binaryType = 'arraybuffer';

    ws.onopen = () => {
      isConnected = true;
      micBtn.classList.add('active');
      statusEl.textContent = 'Connected – speak now';
      startCapture();
    };

    ws.onmessage = (event) => {
      if (event.data instanceof ArrayBuffer) {
        enqueueAudio(event.data);
      }
    };

    ws.onclose = () => disconnect();
    ws.onerror = () => { statusEl.textContent = 'WebSocket error'; disconnect(); };

  } catch (err) {
    statusEl.textContent = `Error: ${err.message}`;
  }
}

function disconnect() {
  isConnected = false;
  micBtn.classList.remove('active');
  statusEl.textContent = 'Disconnected';

  if (processor) { processor.disconnect(); processor = null; }
  if (mediaStream) { mediaStream.getTracks().forEach(t => t.stop()); mediaStream = null; }
  if (audioCtx) { audioCtx.close(); audioCtx = null; }
  if (ws && ws.readyState === WebSocket.OPEN) ws.close();
  ws = null;
}

function startCapture() {
  const source = audioCtx.createMediaStreamSource(mediaStream);
  processor = audioCtx.createScriptProcessor(CHUNK_SAMPLES, 1, 1);

  processor.onaudioprocess = (e) => {
    if (!ws || ws.readyState !== WebSocket.OPEN) return;
    const float32 = e.inputBuffer.getChannelData(0);
    const int16 = float32ToInt16(float32);
    ws.send(int16.buffer);
  };

  source.connect(processor);
  processor.connect(audioCtx.destination);
}

function float32ToInt16(float32) {
  const int16 = new Int16Array(float32.length);
  for (let i = 0; i < float32.length; i++) {
    const clamped = Math.max(-1, Math.min(1, float32[i]));
    int16[i] = clamped < 0 ? clamped * 32768 : clamped * 32767;
  }
  return int16;
}

// --- Playback ---

function enqueueAudio(buffer) {
  playbackQueue.push(buffer);
  if (!isPlaying) playNext();
}

async function playNext() {
  if (playbackQueue.length === 0) { isPlaying = false; return; }
  isPlaying = true;
  const raw = playbackQueue.shift();

  // raw is 16-bit PCM 16kHz mono
  const int16 = new Int16Array(raw);
  const float32 = new Float32Array(int16.length);
  for (let i = 0; i < int16.length; i++) {
    float32[i] = int16[i] / 32768.0;
  }

  const ctx = audioCtx || new AudioContext({ sampleRate: SAMPLE_RATE });
  const audioBuffer = ctx.createBuffer(1, float32.length, SAMPLE_RATE);
  audioBuffer.copyToChannel(float32, 0);

  const source = ctx.createBufferSource();
  source.buffer = audioBuffer;
  source.connect(ctx.destination);
  source.onended = playNext;
  source.start();

  statusEl.textContent = 'Echo speaking...';
}
