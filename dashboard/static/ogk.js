// Báo khi bấm nút mà server không trả lời được, để không ai tưởng là đã xong.
(function () {
  document.addEventListener("DOMContentLoaded", () => { // ngày đang xem có thể nằm ngoài màn hình điện thoại
    const chon = document.querySelector(".vien-ngay [aria-current]");
    if (chon) chon.parentElement.scrollLeft = chon.offsetLeft - (innerWidth - chon.offsetWidth) / 2;
  });
  const o = () => document.getElementById("bao-loi");
  const bao = (chu) => { o().textContent = chu; o().hidden = false; };
  const tuCapNhat = (e) => e.detail.requestConfig && e.detail.requestConfig.verb === "get"; // trang của bé tự lấy số mới
  document.addEventListener("htmx:sendError", (e) => bao(tuCapNhat(e)
    ? "Đang mất kết nối, số trên trang có thể đã cũ." : "Mất kết nối với server. Lệnh chưa được gửi, bạn thử lại."));
  document.addEventListener("htmx:responseError", () => bao("Chưa làm được. Bạn tải lại trang rồi thử lần nữa."));
  document.addEventListener("htmx:beforeRequest", () => { o().hidden = true; });
})();
