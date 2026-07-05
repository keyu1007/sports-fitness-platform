/**
 * =============================================================================
 * 体育健身指导平台 - 全局 JavaScript 工具
 * =============================================================================
 * 提供：
 *   1. AJAX 请求封装（基于 Fetch API）
 *   2. 通用提示弹窗（Toast）
 *   3. 确认对话框
 *   4. 日期格式化工具
 *   5. 表单序列化工具
 * =============================================================================
 */

;(function (global) {
    "use strict";

    // =========================================================================
    // 1. AJAX 请求封装
    // =========================================================================
    const api = {
        /**
         * 发送 GET 请求
         * @param {string} url - 请求地址
         * @param {object} params - 查询参数
         * @returns {Promise<object>} - { code, data, msg }
         */
        get(url, params = {}) {
            const query = new URLSearchParams(params).toString();
            const fullUrl = query ? `${url}?${query}` : url;
            return fetch(fullUrl, {
                method: "GET",
                headers: { "X-Requested-With": "XMLHttpRequest" },
                credentials: "same-origin",
            }).then(handleResponse);
        },

        /**
         * 发送 POST 请求
         * @param {string} url - 请求地址
         * @param {object|FormData} data - 请求体（JSON 或 FormData）
         * @returns {Promise<object>}
         */
        post(url, data = {}) {
            const isFormData = data instanceof FormData;
            const options = {
                method: "POST",
                headers: isFormData ? {} : { "Content-Type": "application/json" },
                body: isFormData ? data : JSON.stringify(data),
                credentials: "same-origin",
            };
            return fetch(url, options).then(handleResponse);
        },

        /**
         * 发送 PUT 请求
         */
        put(url, data = {}) {
            return fetch(url, {
                method: "PUT",
                headers: { "Content-Type": "application/json" },
                body: JSON.stringify(data),
                credentials: "same-origin",
            }).then(handleResponse);
        },

        /**
         * 发送 DELETE 请求
         */
        delete(url, data = {}) {
            return fetch(url, {
                method: "DELETE",
                headers: { "Content-Type": "application/json" },
                body: JSON.stringify(data),
                credentials: "same-origin",
            }).then(handleResponse);
        },
    };

    /**
     * 统一处理响应
     */
    function handleResponse(response) {
        return response.json().then((json) => {
            if (json.code === 401) {
                // 未登录，跳转登录页
                window.location.href = "/api/auth/login";
                return Promise.reject(json);
            }
            if (json.code === 403) {
                Toast.show("权限不足", "error");
                return Promise.reject(json);
            }
            return json;
        });
    }

    // =========================================================================
    // 2. Toast 轻提示
    // =========================================================================
    const Toast = {
        /**
         * 显示提示消息
         * @param {string} message - 提示文字
         * @param {string} type - success | error | warning | info
         * @param {number} duration - 显示时长(ms)，默认 3000
         */
        show(message, type = "info", duration = 3000) {
            const colors = {
                success: "var(--color-success)",
                error: "var(--color-danger)",
                warning: "var(--color-warning)",
                info: "var(--color-info)",
            };

            const toast = document.createElement("div");
            toast.textContent = message;
            Object.assign(toast.style, {
                position: "fixed",
                top: "20px",
                left: "50%",
                transform: "translateX(-50%)",
                padding: "12px 24px",
                background: colors[type] || colors.info,
                color: "#fff",
                borderRadius: "var(--radius, 8px)",
                fontSize: "14px",
                zIndex: "9999",
                opacity: "0",
                transition: "opacity 0.3s",
                boxShadow: "0 4px 12px rgba(0,0,0,0.2)",
            });

            document.body.appendChild(toast);

            // 淡入
            requestAnimationFrame(() => { toast.style.opacity = "1"; });

            // 淡出后移除
            setTimeout(() => {
                toast.style.opacity = "0";
                setTimeout(() => document.body.removeChild(toast), 300);
            }, duration);
        },
    };

    // =========================================================================
    // 3. 确认对话框
    // =========================================================================
    function confirmDialog(message, title = "确认操作") {
        return new Promise((resolve) => {
            if (window.confirm(message)) {
                resolve(true);
            } else {
                resolve(false);
            }
        });
    }

    // =========================================================================
    // 4. 日期格式化工具
    // =========================================================================
    function formatDate(dateStr, format = "YYYY-MM-DD") {
        if (!dateStr) return "";
        const d = new Date(dateStr);
        if (isNaN(d.getTime())) return dateStr;

        const map = {
            YYYY: d.getFullYear(),
            MM: String(d.getMonth() + 1).padStart(2, "0"),
            DD: String(d.getDate()).padStart(2, "0"),
            HH: String(d.getHours()).padStart(2, "0"),
            mm: String(d.getMinutes()).padStart(2, "0"),
            ss: String(d.getSeconds()).padStart(2, "0"),
        };

        return format.replace(/YYYY|MM|DD|HH|mm|ss/g, (m) => map[m]);
    }

    /**
     * 相对时间（如"3分钟前""2小时前""昨天"）
     */
    function timeAgo(dateStr) {
        const now = Date.now();
        const past = new Date(dateStr).getTime();
        const diff = Math.floor((now - past) / 1000);

        if (diff < 60) return "刚刚";
        if (diff < 3600) return Math.floor(diff / 60) + "分钟前";
        if (diff < 86400) return Math.floor(diff / 3600) + "小时前";
        if (diff < 172800) return "昨天";
        if (diff < 2592000) return Math.floor(diff / 86400) + "天前";
        return formatDate(dateStr);
    }

    // =========================================================================
    // 5. 表单序列化（jQuery风格）
    // =========================================================================
    function serializeForm(formElement) {
        const data = {};
        const formData = new FormData(formElement);
        formData.forEach((value, key) => {
            if (data[key]) {
                data[key] = Array.isArray(data[key]) ? [...data[key], value] : [data[key], value];
            } else {
                data[key] = value;
            }
        });
        return data;
    }

    // =========================================================================
    // 暴露到全局
    // =========================================================================
    global.FitnessApp = {
        api,
        Toast,
        confirm: confirmDialog,
        formatDate,
        timeAgo,
        serializeForm,
    };

})(window);
