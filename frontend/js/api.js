/**
 * API通信共通モジュール
 */
const API_BASE_URL = '/api';

/**
 * APIリクエストを送信する
 * @param {string} endpoint - エンドポイント
 * @param {Object} options - fetchオプション
 * @returns {Promise<any>} レスポンスデータ
 */
async function apiRequest(endpoint, options = {}) {
    const url = `${API_BASE_URL}${endpoint}`;
    const defaultOptions = {
        headers: {
            'Content-Type': 'application/json',
        },
    };
    
    const response = await fetch(url, { ...defaultOptions, ...options });
    
    if (!response.ok) {
        const error = await response.json().catch(() => ({ detail: 'エラーが発生しました' }));
        throw new Error(error.detail || `HTTP error! status: ${response.status}`);
    }
    
    // 204 No Content の場合
    if (response.status === 204) {
        return null;
    }
    
    return response.json();
}

/**
 * GETリクエスト
 */
async function apiGet(endpoint, params = {}) {
    const queryString = new URLSearchParams(params).toString();
    const url = queryString ? `${endpoint}?${queryString}` : endpoint;
    return apiRequest(url);
}

/**
 * POSTリクエスト
 */
async function apiPost(endpoint, data) {
    return apiRequest(endpoint, {
        method: 'POST',
        body: JSON.stringify(data),
    });
}

/**
 * PUTリクエスト
 */
async function apiPut(endpoint, data) {
    return apiRequest(endpoint, {
        method: 'PUT',
        body: JSON.stringify(data),
    });
}

/**
 * DELETEリクエスト
 */
async function apiDelete(endpoint) {
    return apiRequest(endpoint, {
        method: 'DELETE',
    });
}

/**
 * ファイルダウンロード
 */
async function apiDownload(endpoint, params = {}, filename = 'download.xlsx') {
    const queryString = new URLSearchParams(params).toString();
    const url = `${API_BASE_URL}${endpoint}${queryString ? '?' + queryString : ''}`;
    
    const response = await fetch(url);
    
    if (!response.ok) {
        throw new Error('ダウンロードに失敗しました');
    }
    
    const blob = await response.blob();
    const downloadUrl = window.URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = downloadUrl;
    a.download = filename;
    document.body.appendChild(a);
    a.click();
    document.body.removeChild(a);
    window.URL.revokeObjectURL(downloadUrl);
}

// API関数をエクスポート（グローバルに公開）
window.api = {
    get: apiGet,
    post: apiPost,
    put: apiPut,
    delete: apiDelete,
    download: apiDownload,
};
