// Phone photos are 3 to 8 MB, slow to send on a weak connection. Make them smaller first (about 0.4 MB,
// the measurements stay the same), and try again if the connection drops.
(() => {
  const LONGEST = 2000; // px
  const WAITS = [1, 2, 4, 8, 15]; // seconds before each new try
  const send = window.fetch;
  const wait = (seconds) => new Promise((done) => setTimeout(done, seconds * 1000));

  async function smaller(file) {
    try {
      const photo = await createImageBitmap(file); // also turns it the right way up
      const f = LONGEST / Math.max(photo.width, photo.height);
      if (f >= 1) return file;
      const canvas = document.createElement("canvas");
      canvas.width = Math.round(photo.width * f);
      canvas.height = Math.round(photo.height * f);
      const draw = canvas.getContext("2d");
      draw.imageSmoothingQuality = "high";
      draw.drawImage(photo, 0, 0, canvas.width, canvas.height);
      const blob = await new Promise((done) => canvas.toBlob(done, "image/jpeg", 0.88));
      if (!blob || blob.size >= file.size) return file;
      return new File([blob], "photo.jpg", { type: "image/jpeg" });
    } catch {
      return file; // a kind of photo this browser can't open, send it as it is
    }
  }

  // Windows doesn't know what an iPhone photo (.heic) is, so the page would refuse it
  const type = Object.getOwnPropertyDescriptor(Blob.prototype, "type").get;
  Object.defineProperty(File.prototype, "type", {
    configurable: true,
    get() {
      return /\.hei[cf]$/i.test(this.name) ? "image/heic" : type.call(this);
    },
  });
  // and wouldn't list it when choosing a photo. Not on phones: an iPhone makes it a JPG by itself.
  document.addEventListener("click", (e) => {
    if (e.target.type === "file" && e.target.accept === "image/*" && matchMedia("(pointer: fine)").matches)
      e.target.accept = "image/*,.heic,.heif";
  }, true);

  window.fetch = async (url, options) => {
    const isUpload = String(url?.url ?? url).includes("/gradio_api/upload?") && options?.body instanceof FormData;
    if (!isUpload) return send(url, options);
    const body = new FormData();
    for (const file of options.body.getAll("files")) body.append("files", await smaller(file));
    for (const seconds of WAITS) {
      try {
        const answer = await send(url, { ...options, body });
        if (answer.status < 500) return answer;
      } catch (e) {
        if (e.name === "AbortError") throw e;
      }
      await wait(seconds);
    }
    return send(url, { ...options, body });
  };
})();
