// 1) تأیید قبل از حذف: هر فرم یا لینکی که data-confirm داره
document.addEventListener("click", (event) => {
  const el = event.target.closest("[data-confirm]");
  if (el && !confirm(el.dataset.confirm)) {
    event.preventDefault();
  }
});

// 2) محو شدن خودکار پیام‌ها بعد از ۴ ثانیه
document.querySelectorAll(".alert.auto-hide").forEach((alert) => {
  setTimeout(() => {
    alert.style.transition = "opacity 0.5s";
    alert.style.opacity = "0";
    setTimeout(() => alert.remove(), 500);
  }, 4000);
});

// 3) جداکننده‌ی هزارگان: عنصرهایی که کلاس money دارن
document.querySelectorAll(".money").forEach((el) => {
  const n = el.textContent.trim().replace(/[^0-9]/g, "");
  if (n) {
    el.textContent = n.replace(/\B(?=(\d{3})+(?!\d))/g, ",");
  }
});
