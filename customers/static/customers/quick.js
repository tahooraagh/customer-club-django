// تبدیل ارقام فارسی به انگلیسی
function toEnglishDigits(str) {
  return str
    .replace(/[۰-۹]/g, d => "۰۱۲۳۴۵۶۷۸۹".indexOf(d))
    .replace(/[٠-٩]/g, d => "٠١٢٣٤٥٦٧٨٩".indexOf(d));
}

// جداکننده‌ی هزارگان: 1500000 -> 1,500,000
function formatNumber(n) {
  return n.toString().replace(/\B(?=(\d{3})+(?!\d))/g, ",");
}

const phoneInput = document.getElementById("phone");
const nameBox = document.getElementById("name-box");
const nameInput = document.getElementById("name");
const amountInput = document.getElementById("amount");
const amountPreview = document.getElementById("amount-preview");
const info = document.getElementById("customer-info");
const resultBox = document.getElementById("result");
const form = document.getElementById("quick-form");

let timer = null;

// ---- جستجوی زنده‌ی مشتری با شماره ----
phoneInput.addEventListener("input", () => {
  phoneInput.value = toEnglishDigits(phoneInput.value);
  clearTimeout(timer);

  const phone = phoneInput.value.trim();
  if (phone.length < 10) {
    info.textContent = "";
    nameBox.classList.add("d-none");
    return;
  }

  // ۳۰۰ میلی‌ثانیه صبر می‌کنیم که با هر حرف درخواست نره
  timer = setTimeout(async () => {
    try {
      const res = await fetch(window.LOOKUP_URL + "?phone=" + encodeURIComponent(phone));
      const data = await res.json();
      if (data.found) {
        info.innerHTML =
          "✅ <strong>" + data.name + "</strong> | امتیاز: " + data.points +
          " | سطح: " + data.level;
        nameBox.classList.add("d-none");
      } else {
        info.textContent = "🆕 مشتری جدیده. نامش رو وارد کن.";
        nameBox.classList.remove("d-none");
        nameInput.focus();
      }
    } catch (e) {
      info.textContent = "خطا در ارتباط با سرور.";
    }
  }, 300);
});

// ---- نمایش مبلغ با جداکننده ----
amountInput.addEventListener("input", () => {
  const clean = toEnglishDigits(amountInput.value).replace(/[^0-9]/g, "");
  amountInput.value = clean ? formatNumber(clean) : "";
  amountPreview.textContent = clean ? formatNumber(clean) + " تومان" : "";
});

// ---- ثبت خرید ----
form.addEventListener("submit", async (event) => {
  event.preventDefault();

  const body = new FormData(form);
  body.set("amount", toEnglishDigits(amountInput.value).replace(/[^0-9]/g, ""));
  body.set("phone", phoneInput.value.trim());

  try {
    const res = await fetch(window.PURCHASE_URL, { method: "POST", body: body });
    const data = await res.json();

    resultBox.classList.remove("d-none", "alert-success", "alert-danger");
    if (data.ok) {
      resultBox.classList.add("alert-success");
      resultBox.textContent =
        "خرید ثبت شد. " + data.name + " | امتیاز: " + data.points +
        " | سطح: " + data.level + (data.created ? " (مشتری جدید)" : "");
      form.reset();
      info.textContent = "";
      amountPreview.textContent = "";
      nameBox.classList.add("d-none");
      phoneInput.focus();
    } else {
      resultBox.classList.add("alert-danger");
      resultBox.textContent = data.error || "خطا در ثبت.";
    }
  } catch (e) {
    resultBox.classList.remove("d-none");
    resultBox.classList.add("alert-danger");
    resultBox.textContent = "خطا در ارتباط با سرور.";
  }
});
