const searchInput = document.getElementById("search-input");
const tableBox = document.getElementById("customers-table");
let searchTimer = null;

if (searchInput && tableBox) {
  searchInput.addEventListener("input", () => {
    clearTimeout(searchTimer);

    // ۳۰۰ میلی‌ثانیه بعد از آخرین حرف جستجو می‌کنیم
    searchTimer = setTimeout(async () => {
      const form = searchInput.closest("form");
      const params = new URLSearchParams(new FormData(form));

      try {
        const res = await fetch("?" + params.toString());
        const html = await res.text();
        const doc = new DOMParser().parseFromString(html, "text/html");
        const newTable = doc.getElementById("customers-table");
        if (newTable) {
          tableBox.innerHTML = newTable.innerHTML;
        }
      } catch (e) {
        // اگه خطایی بود، کاربر می‌تونه دکمه‌ی «اعمال» رو بزنه
      }
    }, 300);
  });
}
