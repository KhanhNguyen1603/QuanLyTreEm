// Gửi ảnh, chụp bằng camera, ghi giọng nói. Chỉ mở camera và micro khi người dùng bấm nút, xong là tắt ngay.
// Ảnh được thu nhỏ và đổi sang JPEG ngay trên máy, nên nơi chụp và giờ chụp ghi trong ảnh gốc không bị gửi đi.
(function () {
  const CANH = 1600, GIAY = 60;
  let dangMo = null; // camera hoặc micro đang chạy: {form, dung}
  const co = navigator.mediaDevices && navigator.mediaDevices.getUserMedia;
  if (co) document.documentElement.classList.add("co-cam");

  const o = (form, ten) => form.querySelector(`input[name=${ten}]`);
  const the = (ten, lop, chu) => { const t = document.createElement(ten); if (lop) t.className = lop; if (chu) t.textContent = chu; return t; };
  const nut = (chu, lop, viec) => { const n = the("button", "nut nho " + lop, chu); n.type = "button"; n.addEventListener("click", viec); return n; };
  const bao = (form, chu) => { // báo ngay tại form, khỏi phải kéo lên đầu trang
    form.querySelectorAll(".xem-tep .bao-loi").forEach((x) => x.remove());
    const p = the("p", "bao-loi", chu); p.setAttribute("role", "alert"); form.querySelector(".xem-tep").append(p);
  };
  const datTep = (cho, tep) => { const d = new DataTransfer(); if (tep) d.items.add(tep); cho.files = d.files; };

  function xemLai(form) { // hiện thứ sắp gửi, kèm nút bỏ
    const khung = form.querySelector(".xem-tep"), chu = o(form, "chu");
    khung.querySelectorAll("[src^='blob:']").forEach((x) => URL.revokeObjectURL(x.src));
    khung.replaceChildren();
    let so = 0;
    for (const ten of ["anh", "tieng"]) {
      const cho = o(form, ten), tep = cho && cho.files[0];
      if (!tep) continue;
      so += 1;
      const muc = the("div", "sap-gui"), hien = the(ten === "anh" ? "img" : "audio");
      if (ten === "anh") hien.alt = "Ảnh sắp gửi"; else hien.controls = true;
      hien.src = URL.createObjectURL(tep);
      muc.append(hien, nut(ten === "anh" ? "Bỏ ảnh" : "Bỏ đoạn ghi", "trang", () => { datTep(cho, null); xemLai(form); }));
      khung.append(muc);
    }
    if (chu) chu.required = !so;
    form.toggleAttribute("data-do", so > 0);
  }

  async function datAnh(form, nguon, rong, cao) {
    const ti = Math.min(1, CANH / Math.max(rong, cao)), v = document.createElement("canvas");
    v.width = Math.max(1, Math.round(rong * ti)); v.height = Math.max(1, Math.round(cao * ti));
    const b = v.getContext("2d");
    b.fillStyle = "#fff"; b.fillRect(0, 0, v.width, v.height); // ảnh nền trong suốt thì thành nền trắng
    b.drawImage(nguon, 0, 0, v.width, v.height);
    const khoi = await new Promise((xong) => v.toBlob(xong, "image/jpeg", 0.82));
    datTep(o(form, "anh"), khoi && new File([khoi], "anh.jpg", { type: "image/jpeg" }));
    xemLai(form);
  }

  function dungLai() { if (dangMo) { const d = dangMo; dangMo = null; d.dung(); } }

  async function moThietBi(form, muon, ten) {
    dungLai();
    try { return await navigator.mediaDevices.getUserMedia(muon); } catch (e) {
      bao(form, e.name === "NotAllowedError" ? `Trình duyệt chưa cho dùng ${ten}. Bấm hình ổ khóa cạnh địa chỉ trang để cho phép.` : `Không mở được ${ten} trên máy này.`);
      return null;
    }
  }

  async function chup(form) {
    const luong = await moThietBi(form, { video: { facingMode: "environment", width: { ideal: 1280 } } }, "camera");
    if (!luong) return;
    const khung = form.querySelector(".xem-tep"), muc = the("div", "sap-gui"), phim = the("video");
    phim.muted = true; phim.playsInline = true; phim.autoplay = true; phim.srcObject = luong;
    const dung = () => { luong.getTracks().forEach((t) => t.stop()); muc.remove(); if (!form.querySelector(".sap-gui")) form.removeAttribute("data-do"); };
    dangMo = { form, dung };
    form.setAttribute("data-do", "");
    muc.append(phim, nut("Chụp", "vang", async () => {
      if (phim.readyState < 2) return; // camera chưa kịp có hình
      await datAnh(form, phim, phim.videoWidth, phim.videoHeight);
      dungLai();
    }), nut("Thôi", "trang", dungLai));
    khung.prepend(muc);
    muc.scrollIntoView({ block: "center" }); // khung nằm ngoài màn hình thì Chrome không vẽ, chụp ra ảnh đen
  }

  async function ghiAm(form) {
    if (!window.MediaRecorder) return bao(form, "Trình duyệt này chưa ghi âm được.");
    const luong = await moThietBi(form, { audio: true }, "micro");
    if (!luong) return;
    const may = new MediaRecorder(luong, { audioBitsPerSecond: 48000 }), khuc = [], muc = the("div", "sap-gui dang-ghi"), dem = the("strong", "", "Đang ghi 0:00");
    let giay = 0;
    const nhip = setInterval(() => { giay += 1; dem.textContent = `Đang ghi ${Math.floor(giay / 60)}:${String(giay % 60).padStart(2, "0")}`; if (giay >= GIAY) dungLai(); }, 1000);
    may.addEventListener("dataavailable", (e) => { if (e.data.size) khuc.push(e.data); });
    may.addEventListener("stop", () => {
      clearInterval(nhip); luong.getTracks().forEach((t) => t.stop()); muc.remove();
      if (khuc.length) datTep(o(form, "tieng"), new File(khuc, "giong-noi", { type: may.mimeType }));
      xemLai(form);
    });
    dangMo = { form, dung: () => { if (may.state !== "inactive") may.stop(); } };
    form.setAttribute("data-do", "");
    muc.append(dem, nut("Dừng", "do", dungLai));
    form.querySelector(".xem-tep").prepend(muc);
    muc.scrollIntoView({ block: "nearest" });
    may.start();
  }

  document.addEventListener("click", (e) => {
    const n = e.target.closest("[data-tep] [data-viec]");
    if (n) (n.dataset.viec === "chup" ? chup : ghiAm)(n.closest("form"));
  });
  document.addEventListener("change", async (e) => {
    if (!e.target.matches("[data-tep] input[name=anh]") || !e.target.files[0]) return;
    const form = e.target.closest("form"), tep = e.target.files[0];
    form.setAttribute("data-do", "");
    try {
      const hinh = await createImageBitmap(tep);
      await datAnh(form, hinh, hinh.width, hinh.height);
    } catch (loi) {
      datTep(e.target, null); xemLai(form);
      bao(form, "Không đọc được ảnh này. Bạn chọn ảnh JPG hoặc PNG nhé.");
    }
  });
  document.addEventListener("submit", (e) => {
    const form = e.target;
    if (!form.matches("[data-tep]")) return;
    if (dangMo && dangMo.form === form) { e.preventDefault(); return bao(form, "Bạn bấm Dừng hoặc Chụp xong rồi hãy gửi nhé."); }
    if (form.dataset.dangGui) return e.preventDefault(); // bấm hai lần không gửi hai lần
    form.dataset.dangGui = "1";
  });
  addEventListener("pagehide", dungLai);
  addEventListener("pageshow", () => document.querySelectorAll("[data-dang-gui]").forEach((f) => { delete f.dataset.dangGui; }));
})();
