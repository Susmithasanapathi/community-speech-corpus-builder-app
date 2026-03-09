// Audio Recording and Playback Script
// This file provides utilities for audio recording and playback

let recorder;
let audioStream;
let recordingStartTime;
let timerInterval;

/**
 * Start recording audio from user's microphone
 */
function startRecording() {
    navigator.mediaDevices.getUserMedia({ audio: true })
    .then(stream => {
        audioStream = stream;
        recorder = new MediaRecorder(stream);
        recordingStartTime = Date.now();
        
        let chunks = [];

        recorder.ondataavailable = e => {
            chunks.push(e.data);
        };

        recorder.onstop = e => {
            let blob = new Blob(chunks, { type: 'audio/wav' });
            let file = new File([blob], "recording.wav", { type: 'audio/wav' });
            let container = new DataTransfer();
            container.items.add(file);
            if (document.getElementById("audioFile")) {
                document.getElementById("audioFile").files = container.files;
            }
            
            // Show playback if element exists
            if (document.getElementById('audioPlayback')) {
                let audioURL = URL.createObjectURL(blob);
                document.getElementById('audioPlayback').src = audioURL;
                document.getElementById('playbackSection').style.display = 'block';
            }
        };

        recorder.start();
        
        // Update button states
        if (document.getElementById('startBtn')) {
            document.getElementById('startBtn').style.display = 'none';
        }
        if (document.getElementById('stopBtn')) {
            document.getElementById('stopBtn').style.display = 'inline-block';
        }
        
        // Start timer if element exists
        if (document.getElementById('timer')) {
            timerInterval = setInterval(updateTimer, 100);
        }
    })
    .catch(err => {
        alert('Microphone access denied. Please allow microphone access and try again.');
        console.error('Microphone access error:', err);
    });
}

/**
 * Stop recording audio
 */
function stopRecording() {
    if (recorder) {
        recorder.stop();
    }
    if (audioStream) {
        audioStream.getTracks()[0].stop();
    }
    if (timerInterval) {
        clearInterval(timerInterval);
    }
    
    // Update button states
    if (document.getElementById('startBtn')) {
        document.getElementById('startBtn').style.display = 'inline-block';
    }
    if (document.getElementById('stopBtn')) {
        document.getElementById('stopBtn').style.display = 'none';
    }
}

/**
 * Update timer display
 */
function updateTimer() {
    let timerDisplay = document.getElementById('timer');
    if (timerDisplay && recordingStartTime) {
        let elapsed = Math.floor((Date.now() - recordingStartTime) / 1000);
        let minutes = Math.floor(elapsed / 60);
        let seconds = elapsed % 60;
        timerDisplay.textContent = minutes + ':' + (seconds < 10 ? '0' : '') + seconds;
    }
}

/**
 * Format seconds to MM:SS format
 */
function formatTime(seconds) {
    let minutes = Math.floor(seconds / 60);
    let secs = seconds % 60;
    return minutes + ':' + (secs < 10 ? '0' : '') + secs;
}