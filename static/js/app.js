"use strict";

const VALID_CATEGORIES = [
    "Food",
    "Transport",
    "Shopping",
    "Bills",
    "Entertainment",
    "Other",
];

// State
let currentExpenses = [];
let pendingDeleteId = null;
let searchDebounceTimer = null;

// DOM Elements
const notificationBanner = document.getElementById("notification-banner");
const notificationText = document.getElementById("notification-text");
const notificationClose = document.getElementById("notification-close");

const currentMonthLabel = document.getElementById("current-month-label");
const monthlyTotalEl = document.getElementById("monthly-total");
const monthlyCountEl = document.getElementById("monthly-count");
const monthlyPeriodHintEl = document.getElementById("monthly-period-hint");
const categoryBreakdownEl = document.getElementById("category-breakdown");

const expenseForm = document.getElementById("expense-form");
const formHeading = document.getElementById("form-heading");
const expenseIdInput = document.getElementById("expense-id");
const titleInput = document.getElementById("title");
const amountInput = document.getElementById("amount");
const categoryInput = document.getElementById("category");
const dateInput = document.getElementById("date");
const noteInput = document.getElementById("note");
const submitBtn = document.getElementById("submit-btn");
const cancelEditBtn = document.getElementById("cancel-edit-btn");

const filterCategoryInput = document.getElementById("filter-category");
const filterStartDateInput = document.getElementById("filter-start-date");
const filterEndDateInput = document.getElementById("filter-end-date");
const filterTitleInput = document.getElementById("filter-title");
const clearFiltersBtn = document.getElementById("clear-filters-btn");

const loadingIndicator = document.getElementById("loading-indicator");
const emptyStateEl = document.getElementById("empty-state");
const emptyStateTitleEl = document.getElementById("empty-state-title");
const emptyStateSubtitleEl = document.getElementById("empty-state-subtitle");
const tableContainer = document.getElementById("table-container");
const expensesTbody = document.getElementById("expenses-tbody");
const expensesCountBadge = document.getElementById("expenses-count-badge");

const deleteModal = document.getElementById("delete-modal");
const deleteModalMessage = document.getElementById("delete-modal-message");
const confirmDeleteBtn = document.getElementById("confirm-delete-btn");
const cancelDeleteBtn = document.getElementById("cancel-delete-btn");

/**
 * Format a numeric value in Indian Rupees (INR) using Indian numbering.
 */
function formatINR(value) {
    const num = Number(value) || 0;
    return new Intl.NumberFormat("en-IN", {
        style: "currency",
        currency: "INR",
        minimumFractionDigits: 2,
        maximumFractionDigits: 2,
    }).format(num);
}

/**
 * Return today's local date in YYYY-MM-DD format.
 */
function getTodayISO() {
    const now = new Date();
    const year = now.getFullYear();
    const month = String(now.getMonth() + 1).padStart(2, "0");
    const day = String(now.getDate()).padStart(2, "0");
    return `${year}-${month}-${day}`;
}

/**
 * Format YYYY-MM into a human-readable month label (e.g., "December 2026").
 */
function formatMonthName(yearMonth) {
    if (!yearMonth || !yearMonth.includes("-")) {
        return "Current Month";
    }
    const [year, month] = yearMonth.split("-").map(Number);
    const date = new Date(year, month - 1, 1);
    return date.toLocaleDateString("en-IN", { month: "long", year: "numeric" });
}

/**
 * Display a success or error notification banner.
 */
function showNotification(message, type = "success") {
    notificationText.textContent = message;
    notificationBanner.className = `notification ${type}`;
}

function hideNotification() {
    notificationBanner.className = "notification hidden";
    notificationText.textContent = "";
}

/**
 * Wrapper around fetch() that parses JSON and throws friendly errors.
 */
async function apiRequest(url, options = {}) {
    const response = await fetch(url, {
        headers: { "Content-Type": "application/json" },
        ...options,
    });

    let payload = null;
    try {
        payload = await response.json();
    } catch (_err) {
        throw new Error("Server returned an unexpected response");
    }

    if (!response.ok || !payload.success) {
        throw new Error(payload?.message || "Request failed");
    }

    return payload;
}

/**
 * Validate form inputs on the client before sending to Flask.
 */
function validateFormInputs() {
    const title = titleInput.value.trim();
    const amountRaw = amountInput.value.trim();
    const category = categoryInput.value;
    const date = dateInput.value;
    const note = noteInput.value.trim();

    if (!title) {
        return { error: "Title is required." };
    }

    if (!amountRaw) {
        return { error: "Amount is required." };
    }

    const amount = Number(amountRaw);
    if (!Number.isFinite(amount) || amount <= 0) {
        return { error: "Amount must be greater than zero." };
    }

    if (!VALID_CATEGORIES.includes(category)) {
        return { error: "Please select a valid category." };
    }

    if (!date) {
        return { error: "Date is required." };
    }

    return {
        data: { title, amount, category, date, note },
    };
}

/**
 * Check whether any filter is currently active.
 */
function hasActiveFilters() {
    return (
        filterCategoryInput.value !== "All" ||
        Boolean(filterStartDateInput.value) ||
        Boolean(filterEndDateInput.value) ||
        Boolean(filterTitleInput.value.trim())
    );
}

/**
 * Fetch and render the monthly summary cards and category breakdown.
 */
async function loadMonthlySummary() {
    try {
        const result = await apiRequest("/api/summary/monthly");
        const summary = result.data;

        const monthName = formatMonthName(summary.month);
        currentMonthLabel.textContent = monthName;
        monthlyPeriodHintEl.textContent = `Summary for ${monthName}`;
        monthlyTotalEl.textContent = formatINR(summary.total_spending);
        monthlyCountEl.textContent = String(summary.total_expenses);

        renderCategoryBreakdown(summary.category_breakdown, summary.total_spending);
    } catch (error) {
        showNotification(error.message, "error");
    }
}

function renderCategoryBreakdown(breakdown, totalSpending) {
    categoryBreakdownEl.innerHTML = "";
    const total = Number(totalSpending) || 0;

    breakdown.forEach((item) => {
        const percent = total > 0 ? Math.min(100, (item.total / total) * 100) : 0;

        const card = document.createElement("div");
        card.className = "category-stat";

        const topRow = document.createElement("div");
        topRow.className = "category-stat-top";

        const nameSpan = document.createElement("span");
        nameSpan.textContent = item.category;

        const countSpan = document.createElement("span");
        countSpan.className = "muted-text";
        countSpan.textContent = `${item.count} ${item.count === 1 ? "item" : "items"}`;

        topRow.append(nameSpan, countSpan);

        const amountEl = document.createElement("div");
        amountEl.className = "category-stat-amount";
        amountEl.textContent = formatINR(item.total);

        const track = document.createElement("div");
        track.className = "category-bar-track";

        const fill = document.createElement("div");
        fill.className = "category-bar-fill";
        fill.style.width = `${percent.toFixed(1)}%`;

        track.appendChild(fill);
        card.append(topRow, amountEl, track);
        categoryBreakdownEl.appendChild(card);
    });
}

/**
 * Fetch expenses from the backend using current filter values.
 */
async function loadExpenses() {
    const startDate = filterStartDateInput.value;
    const endDate = filterEndDateInput.value;

    if (startDate && endDate && startDate > endDate) {
        showNotification("From date cannot be later than To date.", "error");
        return;
    }

    const params = new URLSearchParams();
    if (filterCategoryInput.value && filterCategoryInput.value !== "All") {
        params.set("category", filterCategoryInput.value);
    }
    if (startDate) {
        params.set("start_date", startDate);
    }
    if (endDate) {
        params.set("end_date", endDate);
    }
    const titleQuery = filterTitleInput.value.trim();
    if (titleQuery) {
        params.set("title", titleQuery);
    }

    const queryString = params.toString();
    const url = queryString ? `/api/expenses?${queryString}` : "/api/expenses";

    loadingIndicator.classList.remove("hidden");
    try {
        const result = await apiRequest(url);
        currentExpenses = result.data || [];
        renderExpensesTable(currentExpenses);
    } catch (error) {
        showNotification(error.message, "error");
    } finally {
        loadingIndicator.classList.add("hidden");
    }
}

function renderExpensesTable(expenses) {
    expensesTbody.innerHTML = "";
    expensesCountBadge.textContent = `${expenses.length} ${expenses.length === 1 ? "item" : "items"}`;

    if (expenses.length === 0) {
        tableContainer.classList.add("hidden");
        emptyStateEl.classList.remove("hidden");

        if (hasActiveFilters()) {
            emptyStateTitleEl.textContent = "No matching expenses found";
            emptyStateSubtitleEl.textContent = "Try adjusting or clearing your filters.";
        } else {
            emptyStateTitleEl.textContent = "No expenses recorded yet";
            emptyStateSubtitleEl.textContent = "Use the form on the left to add your first expense.";
        }
        return;
    }

    emptyStateEl.classList.add("hidden");
    tableContainer.classList.remove("hidden");

    expenses.forEach((expense) => {
        const row = document.createElement("tr");

        const titleCell = document.createElement("td");
        titleCell.textContent = expense.title;

        const amountCell = document.createElement("td");
        amountCell.className = "amount-cell";
        amountCell.textContent = formatINR(expense.amount);

        const categoryCell = document.createElement("td");
        const badge = document.createElement("span");
        badge.className = `category-badge badge-${expense.category.toLowerCase()}`;
        badge.textContent = expense.category;
        categoryCell.appendChild(badge);

        const dateCell = document.createElement("td");
        dateCell.className = "date-cell";
        dateCell.textContent = expense.date;

        const noteCell = document.createElement("td");
        noteCell.className = "note-cell";
        noteCell.textContent = expense.note ? expense.note : "—";

        const actionsCell = document.createElement("td");
        actionsCell.className = "actions-col";

        const actionButtons = document.createElement("div");
        actionButtons.className = "action-buttons";

        const editBtn = document.createElement("button");
        editBtn.type = "button";
        editBtn.className = "btn btn-secondary btn-sm";
        editBtn.textContent = "Edit";
        editBtn.addEventListener("click", () => startEditExpense(expense));

        const deleteBtn = document.createElement("button");
        deleteBtn.type = "button";
        deleteBtn.className = "btn btn-danger btn-sm";
        deleteBtn.textContent = "Delete";
        deleteBtn.addEventListener("click", () => openDeleteModal(expense));

        actionButtons.append(editBtn, deleteBtn);
        actionsCell.appendChild(actionButtons);

        row.append(titleCell, amountCell, categoryCell, dateCell, noteCell, actionsCell);
        expensesTbody.appendChild(row);
    });
}

/**
 * Populate the form to edit an existing expense.
 */
function startEditExpense(expense) {
    expenseIdInput.value = String(expense.id);
    titleInput.value = expense.title;
    amountInput.value = String(expense.amount);
    categoryInput.value = expense.category;
    dateInput.value = expense.date;
    noteInput.value = expense.note || "";

    formHeading.textContent = "Edit Expense";
    submitBtn.textContent = "Update Expense";
    cancelEditBtn.classList.remove("hidden");
    titleInput.focus();
}

/**
 * Reset the form back to Add Expense mode.
 */
function resetForm() {
    expenseForm.reset();
    expenseIdInput.value = "";
    dateInput.value = getTodayISO();
    formHeading.textContent = "Add Expense";
    submitBtn.textContent = "Add Expense";
    cancelEditBtn.classList.add("hidden");
}

/**
 * Handle Add or Update Expense submission.
 */
async function handleFormSubmit(event) {
    event.preventDefault();
    hideNotification();

    const validation = validateFormInputs();
    if (validation.error) {
        showNotification(validation.error, "error");
        return;
    }

    const editingId = expenseIdInput.value.trim();
    const isEditing = Boolean(editingId);
    const url = isEditing ? `/api/expenses/${editingId}` : "/api/expenses";
    const method = isEditing ? "PUT" : "POST";

    submitBtn.disabled = true;
    try {
        const result = await apiRequest(url, {
            method,
            body: JSON.stringify(validation.data),
        });
        showNotification(result.message, "success");
        resetForm();
        await Promise.all([loadExpenses(), loadMonthlySummary()]);
    } catch (error) {
        showNotification(error.message, "error");
    } finally {
        submitBtn.disabled = false;
    }
}

/**
 * Delete modal controls and API call.
 */
function openDeleteModal(expense) {
    pendingDeleteId = expense.id;
    deleteModalMessage.textContent = `Are you sure you want to delete "${expense.title}" (${formatINR(expense.amount)})?`;
    deleteModal.classList.remove("hidden");
}

function closeDeleteModal() {
    pendingDeleteId = null;
    deleteModal.classList.add("hidden");
}

async function confirmDeleteExpense() {
    if (!pendingDeleteId) {
        return;
    }

    const idToDelete = pendingDeleteId;
    confirmDeleteBtn.disabled = true;
    try {
        const result = await apiRequest(`/api/expenses/${idToDelete}`, {
            method: "DELETE",
        });

        if (expenseIdInput.value === String(idToDelete)) {
            resetForm();
        }

        closeDeleteModal();
        showNotification(result.message, "success");
        await Promise.all([loadExpenses(), loadMonthlySummary()]);
    } catch (error) {
        closeDeleteModal();
        showNotification(error.message, "error");
    } finally {
        confirmDeleteBtn.disabled = false;
    }
}

/**
 * Clear all filters and reload expenses.
 */
function clearFilters() {
    filterCategoryInput.value = "All";
    filterStartDateInput.value = "";
    filterEndDateInput.value = "";
    filterTitleInput.value = "";
    hideNotification();
    loadExpenses();
}

/**
 * Initialize event listeners and load initial dashboard data.
 */
function init() {
    dateInput.value = getTodayISO();

    expenseForm.addEventListener("submit", handleFormSubmit);
    cancelEditBtn.addEventListener("click", resetForm);
    notificationClose.addEventListener("click", hideNotification);

    filterCategoryInput.addEventListener("change", loadExpenses);
    filterStartDateInput.addEventListener("change", loadExpenses);
    filterEndDateInput.addEventListener("change", loadExpenses);
    filterTitleInput.addEventListener("input", () => {
        clearTimeout(searchDebounceTimer);
        searchDebounceTimer = setTimeout(loadExpenses, 250);
    });
    clearFiltersBtn.addEventListener("click", clearFilters);

    confirmDeleteBtn.addEventListener("click", confirmDeleteExpense);
    cancelDeleteBtn.addEventListener("click", closeDeleteModal);
    deleteModal.addEventListener("click", (event) => {
        if (event.target === deleteModal) {
            closeDeleteModal();
        }
    });

    loadExpenses();
    loadMonthlySummary();
}

document.addEventListener("DOMContentLoaded", init);
