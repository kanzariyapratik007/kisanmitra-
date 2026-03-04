// CSRF Token helper
function getCookie(name) {
  let cookieValue = null;
  if (document.cookie && document.cookie !== "") {
    const cookies = document.cookie.split(";");
    for (let i = 0; i < cookies.length; i++) {
      const cookie = cookies[i].trim();
      if (cookie.substring(0, name.length + 1) === name + "=") {
        cookieValue = decodeURIComponent(cookie.substring(name.length + 1));
        break;
      }
    }
  }
  return cookieValue;
}

// AJAX setup
$.ajaxSetup({
  headers: {
    "X-CSRFToken": getCookie("csrftoken"),
  },
});

// Show alert message
function showAlert(message, type = "info") {
  const alertDiv = $(`
        <div class="alert alert-${type} alert-dismissible fade show" role="alert">
            <i class="fas fa-${
              type === "success"
                ? "check-circle"
                : type === "danger"
                  ? "exclamation-circle"
                  : type === "warning"
                    ? "exclamation-triangle"
                    : "info-circle"
            } me-2"></i>
            ${message}
            <button type="button" class="btn-close" data-bs-dismiss="alert"></button>
        </div>
    `);

  $(".main-content").prepend(alertDiv);

  setTimeout(() => {
    alertDiv.fadeOut(500, function () {
      $(this).remove();
    });
  }, 5000);
}

// Format currency
function formatCurrency(amount) {
  if (amount === null || amount === undefined || isNaN(amount)) {
    return "₹0.00";
  }
  return (
    "₹" +
    parseFloat(amount)
      .toFixed(2)
      .replace(/\d(?=(\d{3})+\.)/g, "$&,")
  );
}

// Format date
function formatDate(dateString) {
  if (!dateString) return "-";
  try {
    const date = new Date(dateString);
    if (isNaN(date.getTime())) return "-";

    return date.toLocaleDateString("en-IN", {
      day: "numeric",
      month: "short",
      year: "numeric",
      hour: "2-digit",
      minute: "2-digit",
    });
  } catch (e) {
    return "-";
  }
}

// Format number with commas
function formatNumber(num) {
  if (num === null || num === undefined || isNaN(num)) return "0";
  return parseFloat(num).toLocaleString("en-IN");
}

// Confirm action
function confirmAction(message, callback) {
  if (confirm(message)) {
    callback();
  }
}

// Load market prices via AJAX
function loadMarketPrices(commodityId, apmcId) {
  $("#prices-loading").show();
  $("#prices-table tbody").html(
    '<tr><td colspan="5" class="text-center"><div class="spinner"></div> Loading...</td></tr>',
  );

  $.ajax({
    url: "/enam/api/commodity-prices/",
    method: "GET",
    data: {
      commodity_id: commodityId,
      apmc_id: apmcId,
    },
    success: function (data) {
      $("#prices-loading").hide();
      if (data && data.length > 0) {
        updatePricesTable(data);
      } else {
        $("#prices-table tbody").html(
          '<tr><td colspan="5" class="text-center text-muted">કોઈ ભાવ ઉપલબ્ધ નથી</td></tr>',
        );
      }
    },
    error: function (xhr, status, error) {
      $("#prices-loading").hide();
      console.error("Error loading prices:", error);
      showAlert("Failed to load market prices", "danger");
      $("#prices-table tbody").html(
        '<tr><td colspan="5" class="text-center text-danger">ડેટા લોડ કરવામાં ભૂલ</td></tr>',
      );
    },
  });
}

// Update prices table
function updatePricesTable(data) {
  const tbody = $("#prices-table tbody");
  tbody.empty();

  data.forEach((price, index) => {
    tbody.append(`
            <tr class="${index % 2 === 0 ? "table-light" : ""}">
                <td><strong>${price.commodity || "-"}</strong></td>
                <td class="text-danger">${formatCurrency(price.min_price)}</td>
                <td class="text-success">${formatCurrency(price.max_price)}</td>
                <td class="text-primary fw-bold">${formatCurrency(price.modal_price)}</td>
                <td>${price.date || "-"}</td>
            </tr>
        `);
  });
}

// Copy to clipboard
function copyToClipboard(text) {
  navigator.clipboard
    .writeText(text)
    .then(() => {
      showAlert("કોપી થઈ ગયું: " + text, "success");
    })
    .catch((err) => {
      showAlert("કોપી કરવામાં ભૂલ", "danger");
    });
}

// Print page
function printPage() {
  window.print();
}

// Go back
function goBack() {
  window.history.back();
}

// Scroll to top
function scrollToTop() {
  window.scrollTo({ top: 0, behavior: "smooth" });
}

// Show/hide scroll to top button based on scroll position
$(window).scroll(function () {
  if ($(this).scrollTop() > 300) {
    $("#scroll-to-top").fadeIn();
  } else {
    $("#scroll-to-top").fadeOut();
  }
});

// Document ready
$(document).ready(function () {
  console.log("KisanMitra JS loaded successfully!");

  // Initialize tooltips
  try {
    var tooltipTriggerList = [].slice.call(
      document.querySelectorAll('[data-bs-toggle="tooltip"]'),
    );
    var tooltipList = tooltipTriggerList.map(function (tooltipTriggerEl) {
      return new bootstrap.Tooltip(tooltipTriggerEl);
    });
  } catch (e) {
    console.warn("Tooltips initialization failed:", e);
  }

  // Auto-hide alerts after 5 seconds
  setTimeout(function () {
    $(".alert").fadeOut(500, function () {
      $(this).remove();
    });
  }, 5000);

  // Confirm delete actions
  $(".confirm-delete").click(function (e) {
    if (!confirm("શું તમે ખરેખર આ આઇટમ ડિલીટ કરવા માંગો છો?")) {
      e.preventDefault();
    }
  });

  // Confirm logout
  $(".confirm-logout").click(function (e) {
    if (!confirm("શું તમે લોગઆઉટ કરવા માંગો છો?")) {
      e.preventDefault();
    }
  });

  // Add scroll to top button if not exists
  if ($("#scroll-to-top").length === 0) {
    $("body").append(
      '<button id="scroll-to-top" class="btn btn-success rounded-circle position-fixed bottom-0 end-0 m-4" style="display: none; width: 50px; height: 50px;"><i class="fas fa-arrow-up"></i></button>',
    );
    $("#scroll-to-top").click(scrollToTop);
  }

  // Add loading spinner CSS
  const style = document.createElement("style");
  style.textContent = `
        .spinner {
            border: 4px solid rgba(0,0,0,0.1);
            border-left-color: #28a745;
            border-radius: 50%;
            width: 30px;
            height: 30px;
            animation: spin 1s linear infinite;
            display: inline-block;
            margin-right: 10px;
        }
        @keyframes spin {
            to { transform: rotate(360deg); }
        }
    `;
  document.head.appendChild(style);
});

// Handle AJAX errors globally
$(document).ajaxError(function (event, jqxhr, settings, thrownError) {
  if (jqxhr.status === 403) {
    showAlert(
      "તમારી સત્ર સમાપ્ત થઈ ગઈ છે. કૃપા કરીને ફરી લોગિન કરો.",
      "warning",
    );
    setTimeout(() => {
      window.location.href = "/accounts/login/";
    }, 2000);
  } else if (jqxhr.status === 404) {
    showAlert("રિક્વેસ્ટ કરેલો ડેટા મળ્યો નથી.", "warning");
  } else if (jqxhr.status === 500) {
    showAlert("સર્વરમાં ભૂલ થઈ છે. થોડી વાર પછી ફરી પ્રયાસ કરો.", "danger");
  }
});
