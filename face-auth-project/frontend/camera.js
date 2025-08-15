let videoElement;
let canvasElement;
let context;

export function initCamera(videoId = "video") {
  videoElement = document.getElementById(videoId);
  canvasElement = document.createElement("canvas");
  context = canvasElement.getContext("2d");

  navigator.mediaDevices.getUserMedia({ video: true })
    .then(stream => {
      videoElement.srcObject = stream;
    })
    .catch(err => {
      console.error("Camera access error:", err);
      alert("Please allow camera access.");
    });
}

export function captureImageBlob() {
  canvasElement.width = videoElement.videoWidth;
  canvasElement.height = videoElement.videoHeight;
  context.drawImage(videoElement, 0, 0);
  return new Promise(resolve => {
    canvasElement.toBlob(blob => resolve(blob), "image/jpeg", 0.9);
  });
}