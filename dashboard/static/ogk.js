// Báo khi bấm nút mà server không trả lời được, để không ai tưởng là đã xong.
(function () {
  document.addEventListener("DOMContentLoaded", () => { // ngày đang xem có thể nằm ngoài màn hình điện thoại
    const chon = document.querySelector(".vien-ngay [aria-current]");
    if (chon) chon.parentElement.scrollLeft = chon.offsetLeft - (innerWidth - chon.offsetWidth) / 2;
  });
  const o = () => document.getElementById("bao-loi");
  const bao = (chu) => { o().textContent = chu; o().hidden = false; };
  const tuCapNhat = (e) => e.detail.requestConfig && e.detail.requestConfig.verb === "get"; // trang tự lấy số mới
  document.addEventListener("htmx:sendError", (e) => bao(tuCapNhat(e)
    ? "Đang mất kết nối, số trên trang có thể đã cũ." : "Mất kết nối với server. Lệnh chưa được gửi, bạn thử lại."));
  document.addEventListener("htmx:responseError", () => bao("Chưa làm được. Bạn tải lại trang rồi thử lần nữa."));
  document.addEventListener("htmx:beforeRequest", () => { o().hidden = true; });
  // Mẹ đang gõ hay chọn dở thì chưa thay danh sách yêu cầu, kẻo mất chữ. Lần cập nhật sau sẽ thay.
  const dangDo = (khung) => khung.contains(document.activeElement)
    || [...khung.querySelectorAll("textarea")].some((x) => x.value)
    || [...khung.querySelectorAll("input[type=radio]")].some((x) => x.checked !== x.defaultChecked);
  document.addEventListener("htmx:beforeSwap", (e) => {
    if (tuCapNhat(e) && e.detail.target.id === "ds-yeu-cau" && dangDo(e.detail.target)) e.detail.shouldSwap = false;
    if (tuCapNhat(e) && e.detail.target.querySelector("[data-tep][data-do]")) e.detail.shouldSwap = false; // đang chọn ảnh hay chụp dở
  });
  // Khung trò chuyện và nhiệm vụ: không có gì mới, hoặc đang nghe giọng nói, thì để yên cho khỏi nháy ảnh và ngắt tiếng.
  document.addEventListener("htmx:oobBeforeSwap", (e) => {
    const cu = e.detail.target, moi = e.detail.fragment.firstElementChild;
    if (["ds-nhan", "ds-nhiem-vu", "ds-da-thuong"].includes(cu.id) && ((moi && moi.innerHTML === cu.innerHTML) || [...cu.querySelectorAll("audio")].some((a) => !a.paused))) e.detail.shouldSwap = false;
  });
})();
