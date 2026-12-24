// Trang Giờ dùng: kéo để tô lịch 7x48, chép ngày, chỉnh hạn mức. Chỉ gửi lên server khi bấm Lưu.
(function () {
  const form = document.getElementById("gio-dung");
  if (!form) return;
  const hang = [...form.querySelectorAll(".lich-hang")];
  const bao = document.getElementById("lich-bao");
  const thanh = document.getElementById("thanh-luu");
  const moc = (o) => String(o >> 1).padStart(2, "0") + (o % 2 ? ":30" : ":00");
  const chuPhut = (p) => (p < 60 ? p + " phút" : Math.floor(p / 60) + " giờ" + (p % 60 ? " " + (p % 60) + " phút" : ""));
  const o = (h) => h.querySelector("input[name=lich]");

  function chuLich(s) { // giống tinh.chu_lich trên server
    if (!s.includes("0")) return "cả ngày";
    return [...s.matchAll(/1+/g)].map((m) => moc(m.index) + "–" + moc(m.index + m[0].length)).join(", ") || "khóa cả ngày";
  }
  function dat(h, s) {
    o(h).value = s;
    h.querySelectorAll(".lich-o i").forEach((i, k) => i.classList.toggle("mo", s[k] === "1"));
    const ds = chuLich(s).split(", "); // mỗi khung giờ một thẻ, để không bị xuống dòng giữa chừng
    h.querySelector(".lich-chu").replaceChildren(...ds.flatMap((k, i) => {
      const t = document.createElement("span");
      t.textContent = k + (i < ds.length - 1 ? "," : "");
      return [t, " "];
    }));
  }
  const to = (s, a, b, v) => s.slice(0, a) + v.repeat(b - a) + s.slice(b);

  // ----- có gì chưa lưu -----
  const chup = () => JSON.stringify([...new FormData(form)]);
  const goc = chup();
  let dangLuu = false;
  const kiem = () => thanh.classList.toggle("hien", chup() !== goc);
  form.addEventListener("submit", () => { dangLuu = true; });
  document.getElementById("bo-thay-doi").addEventListener("click", () => { dangLuu = true; });
  window.addEventListener("beforeunload", (e) => { if (!dangLuu && chup() !== goc) e.preventDefault(); });

  // ----- hạn mức -----
  form.querySelectorAll(".han").forEach((han) => {
    const keo = han.querySelector("input"), so = han.querySelector("output");
    const mau = () => keo.style.setProperty("--phan", (100 * keo.value / keo.max) + "%");
    const ve = () => { so.textContent = chuPhut(+keo.value); mau(); kiem(); };
    mau();
    keo.addEventListener("input", ve);
    han.querySelectorAll("[data-buoc]").forEach((n) => n.addEventListener("click", () => { keo.value = +keo.value + +n.dataset.buoc; ve(); }));
  });

  // ----- kéo để tô -----
  hang.forEach((h) => {
    const khung = h.querySelector(".lich-o");
    let dau = null, cu = "", mau = "1";
    const viTri = (e) => { const r = khung.getBoundingClientRect(); return Math.min(47, Math.max(0, Math.floor((e.clientX - r.left) / r.width * 48))); };
    const keo = (e) => {
      const k = viTri(e), a = Math.min(dau, k), b = Math.max(dau, k) + 1;
      dat(h, to(cu, a, b, mau));
      bao.hidden = false;
      bao.textContent = h.dataset.ten + ": " + (mau === "1" ? "cho dùng " : "khóa ") + moc(a) + "–" + moc(b);
    };
    khung.addEventListener("pointerdown", (e) => {
      if (e.button) return;
      dau = viTri(e); cu = o(h).value; mau = cu[dau] === "1" ? "0" : "1";
      khung.setPointerCapture(e.pointerId); keo(e);
    });
    khung.addEventListener("pointermove", (e) => { if (dau !== null) keo(e); });
    khung.addEventListener("pointerup", () => { dau = null; kiem(); });
    // Trình duyệt giành lại thao tác để cuộn trang: trả ngày đó về như trước khi chạm.
    khung.addEventListener("pointercancel", () => { if (dau !== null) dat(h, cu); dau = null; bao.hidden = true; });
  });

  // ----- chép ngày này sang ngày khác -----
  let nguon = null;
  const veNut = () => hang.forEach((h) => {
    h.classList.toggle("nguon", h === nguon);
    h.querySelector(".lich-chep span").textContent = !nguon ? "Chép" : h === nguon ? "Xong" : "Dán";
  });
  hang.forEach((h) => h.querySelector(".lich-chep").addEventListener("click", () => {
    if (!nguon) { nguon = h; bao.hidden = false; bao.textContent = "Đang chép " + h.dataset.ten + ". Bấm Dán ở ngày khác, xong thì bấm Xong."; }
    else if (nguon === h) { nguon = null; bao.hidden = true; }
    else { dat(h, o(nguon).value); bao.textContent = "Đã dán vào " + h.dataset.ten + "."; kiem(); }
    veNut();
  }));

  // ----- chọn giờ bằng danh sách, dùng được bằng bàn phím -----
  form.querySelectorAll("[data-to]").forEach((n) => n.addEventListener("click", () => {
    const a = +document.getElementById("tu").value, b = +document.getElementById("den").value;
    const ngay = [...document.querySelectorAll("#chon-ngay input:checked")].map((x) => +x.value);
    bao.hidden = false;
    if (b <= a) { bao.textContent = "Giờ kết thúc phải sau giờ bắt đầu."; return; }
    if (!ngay.length) { bao.textContent = "Bạn chọn ít nhất một ngày."; return; }
    ngay.forEach((k) => dat(hang[k], to(o(hang[k]).value, a, b, n.dataset.to)));
    bao.textContent = (n.dataset.to === "1" ? "Cho dùng " : "Khóa ") + moc(a) + "–" + moc(b) + " ở " + ngay.length + " ngày. Nhớ bấm Lưu.";
    kiem();
  }));
})();
