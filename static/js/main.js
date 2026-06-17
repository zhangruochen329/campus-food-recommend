/**
 * 校园周边美食推荐系统 - 公共 JavaScript
 * 包含：用户状态管理、通用工具函数、UI 更新等
 */

// ============================================
// 用户状态管理（使用 localStorage 缓存用户信息）
// ============================================

function getCurrentUser() {
    /** 获取当前登录用户信息 */
    var data = localStorage.getItem('currentUser');
    return data ? JSON.parse(data) : null;
}

function setCurrentUser(user) {
    /** 设置当前用户信息到缓存 */
    if (user) {
        localStorage.setItem('currentUser', JSON.stringify(user));
    } else {
        localStorage.removeItem('currentUser');
    }
}

function initUserStatus() {
    /**
     * 初始化导航栏用户状态
     * 根据登录状态显示不同的导航按钮
     */
    var user = getCurrentUser();
    var userNav = document.getElementById('userNav');
    if (!userNav) return;

    if (user) {
        // 已登录：显示用户名和下拉菜单
        userNav.innerHTML =
            '<div class="dropdown">' +
            '<button class="btn btn-outline-light dropdown-toggle btn-sm" ' +
            'data-bs-toggle="dropdown" aria-expanded="false">' +
            '<i class="bi bi-person-circle"></i> ' + escapeHtml(user.username) +
            '</button>' +
            '<ul class="dropdown-menu">' +
            '<li><a class="dropdown-item" href="/profile"><i class="bi bi-person"></i> 个人中心</a></li>' +
            '<li><hr class="dropdown-divider"></li>' +
            '<li><a class="dropdown-item" href="#" onclick="doLogout()">' +
            '<i class="bi bi-box-arrow-right"></i> 退出登录</a></li>' +
            '</ul></div>';
    } else {
        // 未登录：显示登录/注册按钮
        userNav.innerHTML =
            '<a href="/login" class="btn btn-outline-light me-2 btn-sm">登录</a>' +
            '<a href="/register" class="btn btn-light btn-sm">注册</a>';
    }
}

function doLogout() {
    /** 退出登录：清除缓存并跳转到首页 */
    fetch('/api/user/logout', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
    }).finally(function() {
        localStorage.removeItem('currentUser');
        location.href = '/';
    });
}


// ============================================
// 通用工具函数
// ============================================

function escapeHtml(text) {
    /** 转义 HTML 特殊字符，防止 XSS 攻击 */
    if (!text) return '';
    var div = document.createElement('div');
    div.appendChild(document.createTextNode(text));
    return div.innerHTML;
}

function showAlert(element, message) {
    /** 在指定元素中显示错误提示 */
    if (!element) return;
    element.textContent = message;
    element.classList.remove('d-none');
    // 3秒后自动隐藏
    setTimeout(function() {
        element.classList.add('d-none');
    }, 3000);
}

function renderRestaurantCards(containerId, restaurants) {
    /** 渲染餐厅卡片列表到指定容器 */
    var container = document.getElementById(containerId);
    if (!container) return;

    if (!restaurants || restaurants.length === 0) {
        container.innerHTML =
            '<div class="col-12 text-center text-muted py-5">暂无数据</div>';
        return;
    }

    var html = '';
    restaurants.forEach(function(r) {
        var distText = '';
        if (r.distance !== undefined && r.distance !== null) {
            distText = '<small class="text-success"><i class="bi bi-geo-alt"></i> ' +
                r.distance + 'km</small>';
        }
        var imgUrl = r.image || '/static/images/default.jpg';
        html +=
            '<div class="col-md-3 col-sm-6 mb-3">' +
            '<div class="card restaurant-card h-100 shadow-sm" ' +
            'onclick="location.href=\'/restaurant/' + r.id + '\'">' +
            '<div class="card-img-wrapper">' +
            '<img src="' + imgUrl + '" class="card-img-top" alt="' + escapeHtml(r.name) +
            '" onerror="this.src=\'/static/images/default.jpg\'">' +
            '</div>' +
            '<div class="card-body">' +
            '<h6 class="card-title fw-bold">' + escapeHtml(r.name) + '</h6>' +
            '<p class="card-text small text-muted mb-1">' +
            escapeHtml(r.type) + ' | 人均 ¥' + r.price + '</p>' +
            '<div class="d-flex justify-content-between align-items-center">' +
            '<span class="text-warning"><i class="bi bi-star-fill"></i> ' + r.score + '</span>' +
            distText +
            '</div>' +
            '</div></div></div>';
    });
    container.innerHTML = html;
}


// ============================================
// 地图相关工具函数（供多个页面使用）
// ============================================

function getCampusLocation() {
    /** 获取校园默认坐标 */
    return { lat: 39.9930, lng: 116.3119 };
}
