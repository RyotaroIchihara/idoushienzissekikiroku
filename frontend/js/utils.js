/**
 * ユーティリティ関数
 */

/**
 * 日付をYYYY-MM-DD形式にフォーマット
 */
function formatDate(date) {
    if (!date) return '';
    const d = new Date(date);
    return d.toISOString().split('T')[0];
}

/**
 * 日付をYYYY年MM月DD日形式にフォーマット
 */
function formatDateJapanese(date) {
    if (!date) return '';
    const d = new Date(date);
    return `${d.getFullYear()}年${d.getMonth() + 1}月${d.getDate()}日`;
}

/**
 * 時刻をHH:MM形式にフォーマット
 */
function formatTime(time) {
    if (!time) return '';
    return time.substring(0, 5);
}

/**
 * 分を時間単位（小数）にフォーマット
 */
function formatDuration(minutes) {
    if (!minutes && minutes !== 0) return '';
    const hours = minutes / 60;
    // 小数点以下2桁まで、不要な0は削除
    return parseFloat(hours.toFixed(2)).toString();
}

/**
 * 今日の日付をYYYY-MM-DD形式で取得
 */
function getTodayString() {
    return new Date().toISOString().split('T')[0];
}

/**
 * 現在の年月を取得
 */
function getCurrentYearMonth() {
    const now = new Date();
    return {
        year: now.getFullYear(),
        month: now.getMonth() + 1,
    };
}

/**
 * 要素を表示
 */
function showElement(element) {
    if (element) element.classList.remove('hidden');
}

/**
 * 要素を非表示
 */
function hideElement(element) {
    if (element) element.classList.add('hidden');
}

/**
 * ローディング表示
 */
function showLoading(container) {
    container.innerHTML = `
        <div class="flex justify-center items-center py-8">
            <div class="animate-spin rounded-full h-8 w-8 border-b-2 border-blue-600"></div>
            <span class="ml-2 text-gray-600">読み込み中...</span>
        </div>
    `;
}

/**
 * エラーメッセージ表示
 */
function showError(container, message) {
    container.innerHTML = `
        <div class="bg-red-100 border border-red-400 text-red-700 px-4 py-3 rounded">
            <p>${escapeHtml(message)}</p>
        </div>
    `;
}

/**
 * 成功メッセージ表示
 */
function showSuccess(message) {
    const toast = document.createElement('div');
    toast.className = 'fixed top-4 right-4 bg-green-500 text-white px-6 py-3 rounded shadow-lg z-50';
    toast.textContent = message;
    document.body.appendChild(toast);
    setTimeout(() => toast.remove(), 3000);
}

/**
 * 確認ダイアログ
 */
function confirmDialog(message) {
    return confirm(message);
}

/**
 * HTMLエスケープ
 */
function escapeHtml(text) {
    if (!text) return '';
    const div = document.createElement('div');
    div.textContent = text;
    return div.innerHTML;
}

/**
 * セレクトボックスにオプションを追加
 */
function populateSelect(selectElement, items, valueKey = 'id', textKey = 'name', placeholder = '選択してください') {
    selectElement.innerHTML = `<option value="">${placeholder}</option>`;
    items.forEach(item => {
        const option = document.createElement('option');
        option.value = item[valueKey];
        option.textContent = item[textKey];
        selectElement.appendChild(option);
    });
}

/**
 * フォームデータを取得
 */
function getFormData(form) {
    const formData = new FormData(form);
    const data = {};
    for (const [key, value] of formData.entries()) {
        data[key] = value;
    }
    return data;
}

/**
 * フォームにデータをセット
 */
function setFormData(form, data) {
    Object.keys(data).forEach(key => {
        const input = form.elements[key];
        if (input) {
            input.value = data[key] || '';
        }
    });
}

/**
 * クエリパラメータを取得
 */
function getQueryParams() {
    const params = new URLSearchParams(window.location.search);
    const result = {};
    for (const [key, value] of params.entries()) {
        result[key] = value;
    }
    return result;
}

// グローバルに公開
window.utils = {
    formatDate,
    formatDateJapanese,
    formatTime,
    formatDuration,
    getTodayString,
    getCurrentYearMonth,
    showElement,
    hideElement,
    showLoading,
    showError,
    showSuccess,
    confirmDialog,
    escapeHtml,
    populateSelect,
    getFormData,
    setFormData,
    getQueryParams,
};
