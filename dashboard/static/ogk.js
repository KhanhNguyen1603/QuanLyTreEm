// Báo khi bấm nút mà server không trả lời được, để không ai tưởng là đã xong.
(function () {
  const o = () => document.getElementById("bao-loi");
  const bao = (chu) => { o().textContent = chu; o().hidden = false; };
  document.addEventListener("htmx:sendError", () => bao("Mất kết nối với server. Lệnh chưa được gửi, bạn thử lại."));
  document.addEventListener("htmx:responseError", () => bao("Chưa làm được. Bạn tải lại trang rồi thử lần nữa."));
  document.addEventListener("htmx:beforeRequest", () => { o().hidden = true; });
})();
