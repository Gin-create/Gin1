// 登录表单提交
document.addEventListener('DOMContentLoaded', function() {
    // 登录表单处理
    const loginForm = document.getElementById('loginForm');
    if (loginForm) {
        loginForm.addEventListener('submit', function(e) {
            e.preventDefault();
            
            const username = document.getElementById('username').value;
            const password = document.getElementById('password').value;
            
            // 创建FormData对象
            const formData = new FormData();
            formData.append('username', username);
            formData.append('password', password);
            
            // 提交表单
            fetch('/login', {
                method: 'POST',
                body: formData
            })
            .then(response => response.text())
            .then(html => {
                // 如果登录成功，页面会重定向到dashboard
                if (html.includes('dashboard')) {
                    window.location.href = '/dashboard';
                } else {
                    // 更新当前页面以显示错误信息
                    document.body.innerHTML = html;
                }
            })
            .catch(error => {
                console.error('登录失败:', error);
                alert('登录失败，请重试');
            });
        });
    }
    
    // 仪表盘功能
    if (document.querySelector('.dashboard-container')) {
        initDashboard();
    }
});

// 初始化仪表盘功能
function initDashboard() {
    // 爬取功能
    const crawlBtn = document.getElementById('crawlBtn');
    const keywordInput = document.getElementById('keyword');
    const searchStatus = document.getElementById('searchStatus');
    const dataList = document.getElementById('dataList');
    
    if (crawlBtn && keywordInput && searchStatus && dataList) {
        crawlBtn.addEventListener('click', function() {
            const keyword = keywordInput.value.trim();
            if (!keyword) {
                searchStatus.innerHTML = '<div class="error-message">请输入搜索关键词</div>';
                return;
            }
            
            searchStatus.innerHTML = '<div class="loading"></div> 正在爬取数据...';
            crawlBtn.disabled = true;
            
            // 调用爬虫API
            fetch('/api/crawl', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json'
                },
                body: JSON.stringify({ keyword: keyword })
            })
            .then(response => response.json())
            .then(result => {
                if (result.success) {
                    searchStatus.innerHTML = '<div class="success-message">爬取成功</div>';
                    // 显示爬取结果
                    displayCrawlResults(result);
                } else {
                    searchStatus.innerHTML = `<div class="error-message">爬取失败: ${result.error}</div>`;
                }
            })
            .catch(error => {
                searchStatus.innerHTML = `<div class="error-message">爬取失败: ${error.message}</div>`;
            })
            .finally(() => {
                crawlBtn.disabled = false;
            });
        });
    }
    
    // 全选功能
    const selectAllBtn = document.getElementById('selectAllBtn');
    if (selectAllBtn) {
        selectAllBtn.addEventListener('click', function() {
            const checkboxes = document.querySelectorAll('.data-item input[type="checkbox"]');
            const isAllChecked = document.querySelectorAll('.data-item input[type="checkbox"]:checked').length === checkboxes.length;
            
            checkboxes.forEach(checkbox => {
                checkbox.checked = !isAllChecked;
            });
        });
    }
    
    // 批量保存功能
    const saveSelectedBtn = document.getElementById('saveSelectedBtn');
    if (saveSelectedBtn) {
        saveSelectedBtn.addEventListener('click', function() {
            const selectedItems = [];
            const checkboxes = document.querySelectorAll('.data-item input[type="checkbox"]:checked');
            
            checkboxes.forEach(checkbox => {
                const dataItem = checkbox.closest('.data-item');
                const keyword = dataItem.querySelector('.data-info h3').textContent;
                const content = dataItem.dataset.content;
                
                selectedItems.push({ keyword, content });
            });
            
            if (selectedItems.length === 0) {
                alert('请选择要保存的数据');
                return;
            }
            
            // 调用保存API
            fetch('/api/save_data', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json'
                },
                body: JSON.stringify({ data: selectedItems })
            })
            .then(response => response.json())
            .then(result => {
                if (result.success) {
                    alert('数据保存成功');
                    // 清空已保存的数据
                    const checkboxes = document.querySelectorAll('.data-item input[type="checkbox"]:checked');
                    checkboxes.forEach(checkbox => {
                        checkbox.closest('.data-item').remove();
                    });
                } else {
                    alert(`保存失败: ${result.error}`);
                }
            })
            .catch(error => {
                alert(`保存失败: ${error.message}`);
            });
        });
    }
    
    // 数据仓库搜索功能
    const repoSearchBtn = document.getElementById('repoSearchBtn');
    const repoKeyword = document.getElementById('repoKeyword');
    const repoDate = document.getElementById('repoDate');
    const repoList = document.getElementById('repoList');
    
    if (repoSearchBtn && repoKeyword && repoDate && repoList) {
        // 初始加载数据仓库
        loadRepositoryData();
        
        // 搜索按钮点击事件
        repoSearchBtn.addEventListener('click', loadRepositoryData);
        
        // 日期选择器变化事件
        repoDate.addEventListener('change', loadRepositoryData);
        
        // 关键词输入框回车事件
        repoKeyword.addEventListener('keypress', function(e) {
            if (e.key === 'Enter') {
                loadRepositoryData();
            }
        });
    }
    
    // 初始化预览模态框
    initPreviewModal();
}

// 显示爬取结果
function displayCrawlResults(result) {
    const dataList = document.getElementById('dataList');
    if (!dataList) return;
    
    // 清空现有数据
    dataList.innerHTML = '';
    
    // 遍历所有搜索结果
    result.data.forEach((item, index) => {
        // 创建数据项
        const dataItem = document.createElement('div');
        dataItem.className = 'data-item';
        
        // 构建完整内容
        let fullContent = `${item.title}\n\n${item.summary}\n\n来源: ${item.source || '未知'}\n链接: ${item.url}`;
        dataItem.dataset.content = fullContent;
        dataItem.dataset.url = item.url;
        
        // 预览内容
        let previewContent = item.summary || item.title;
        if (previewContent.length > 200) {
            previewContent = previewContent.substring(0, 200) + '...';
        }
        
        // 添加到数据列表
        dataItem.innerHTML = `
            <input type="checkbox">
            <div class="data-info">
                <h3>${item.title}</h3>
                <p>${previewContent}</p>
                <div class="data-meta">
                    <span>来源: ${item.source || '未知'}</span>
                    <span>时间: ${new Date().toLocaleString()}</span>
                    <span>类型: ${item.type}</span>
                    <a href="${item.url}" class="result-url" target="_blank">查看原文</a>
                </div>
            </div>
            <div class="data-actions-item">
                <button class="preview-btn">预览</button>
            </div>
        `;
        
        // 添加预览按钮事件
        const previewBtn = dataItem.querySelector('.preview-btn');
        if (previewBtn) {
            previewBtn.addEventListener('click', function() {
                showPreview(fullContent, item.url);
            });
        }
        
        // 添加到数据列表
        dataList.appendChild(dataItem);
    });
    
    // 显示结果数量
    searchStatus.innerHTML = `<div class="success-message">爬取成功，找到 ${result.data.length} 条结果</div>`;
}

// 加载数据仓库数据
function loadRepositoryData() {
    const repoKeyword = document.getElementById('repoKeyword');
    const repoDate = document.getElementById('repoDate');
    const repoList = document.getElementById('repoList');
    
    if (!repoKeyword || !repoDate || !repoList) return;
    
    const keyword = repoKeyword.value.trim();
    const date = repoDate.value;
    
    repoList.innerHTML = '<div class="loading" style="margin: 20px auto; display: block;"></div> 正在加载数据...';
    
    // 构建查询参数
    let queryParams = [];
    if (keyword) {
        queryParams.push(`keyword=${encodeURIComponent(keyword)}`);
    }
    if (date) {
        queryParams.push(`date=${date}`);
    }
    
    const url = `/api/data_repository${queryParams.length ? '?' + queryParams.join('&') : ''}`;
    
    // 调用API
    fetch(url)
    .then(response => response.json())
    .then(result => {
        if (result.success) {
            if (result.data.length === 0) {
                repoList.innerHTML = '<p style="text-align: center; padding: 30px; color: #666;">暂无数据</p>';
                return;
            }
            
            // 显示数据
            let html = '';
            result.data.forEach(item => {
                // 截取内容预览
                let previewContent = item.content;
                if (previewContent.length > 200) {
                    previewContent = previewContent.substring(0, 200) + '...';
                }
                
                // 去除HTML标签
                previewContent = previewContent.replace(/<[^>]*>/g, '');
                
                html += `
                    <div class="repo-item">
                        <div class="repo-info">
                            <h3>${item.keyword}</h3>
                            <p>${previewContent}</p>
                            <div class="repo-meta">
                                <span>来源: ${item.source}</span>
                                <span>时间: ${new Date(item.created_at).toLocaleString()}</span>
                                <span>长度: ${item.content.length} 字符</span>
                                <span>状态: ${item.status}</span>
                            </div>
                        </div>
                        <div class="data-actions-item">
                            <button class="preview-btn" data-content="${escapeHtml(item.content)}">预览</button>
                        </div>
                    </div>
                `;
            });
            
            repoList.innerHTML = html;
            
            // 添加预览按钮事件
            const previewBtns = repoList.querySelectorAll('.preview-btn');
            previewBtns.forEach(btn => {
                btn.addEventListener('click', function() {
                    const content = this.getAttribute('data-content');
                    showPreview(unescapeHtml(content));
                });
            });
        } else {
            repoList.innerHTML = `<p style="text-align: center; padding: 30px; color: #c62828;">加载失败: ${result.error}</p>`;
        }
    })
    .catch(error => {
        repoList.innerHTML = `<p style="text-align: center; padding: 30px; color: #c62828;">加载失败: ${error.message}</p>`;
    });
}

// 初始化预览模态框
function initPreviewModal() {
    const modal = document.getElementById('previewModal');
    const closeBtn = document.querySelector('.close');
    
    if (modal && closeBtn) {
        // 关闭按钮点击事件
        closeBtn.addEventListener('click', function() {
            modal.style.display = 'none';
        });
        
        // 点击模态框外部关闭
        window.addEventListener('click', function(e) {
            if (e.target === modal) {
                modal.style.display = 'none';
            }
        });
    }
}

// 显示预览内容
function showPreview(content, url = '') {
    const modal = document.getElementById('previewModal');
    const previewContent = document.getElementById('previewContent');
    const previewFooter = document.querySelector('.preview-footer');
    
    if (modal && previewContent) {
        // 去除HTML标签或保持格式
        previewContent.textContent = content;
        
        // 添加链接按钮
        if (previewFooter) {
            if (url && url !== '#') {
                previewFooter.innerHTML = `<a href="${url}" target="_blank" class="visit-url-btn">访问网页</a>`;
            } else {
                previewFooter.innerHTML = '';
            }
        }
        
        modal.style.display = 'block';
    }
}

// HTML转义
function escapeHtml(text) {
    const div = document.createElement('div');
    div.textContent = text;
    return div.innerHTML;
}

// HTML反转义
function unescapeHtml(html) {
    const div = document.createElement('div');
    div.innerHTML = html;
    return div.textContent || div.innerText;
}