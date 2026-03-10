/**
 * TikTok Text Generator - フロントエンドロジック
 */

// DOM要素取得
const articleTitle = document.getElementById('article-title');
const articleText = document.getElementById('article-text');
const analyzeBtn = document.getElementById('analyze-btn');
const charCountDisplay = document.getElementById('char-count');
const loadingSpinner = document.getElementById('loading-spinner');
const errorMessage = document.getElementById('error-message');
const resultsSection = document.getElementById('results-section');
const resetBtn = document.getElementById('reset-btn');
const copyPostBtn = document.getElementById('copy-post-btn');
const regeneratePostBtn = document.getElementById('regenerate-post-btn');
const postInstructions = document.getElementById('post-instructions');

// 結果要素
const summaryText = document.getElementById('summary-text');
const discussionList = document.getElementById('discussion-list');
const socialPostText = document.getElementById('social-post-text');
const postCharCount = document.getElementById('post-char-count');

/**
 * 初期化
 */
function init() {
    // イベントリスナー設定
    articleText.addEventListener('input', updateCharCount);
    analyzeBtn.addEventListener('click', handleAnalyze);
    resetBtn.addEventListener('click', handleReset);
    copyPostBtn.addEventListener('click', handleCopyPost);
    regeneratePostBtn && regeneratePostBtn.addEventListener('click', handleRegeneratePost);

    // コピーボタン設定
    document.querySelectorAll('.copy-btn').forEach(btn => {
        btn.addEventListener('click', handleCopyElement);
    });
}

/**
 * 文字数を更新
 */
function updateCharCount() {
    const count = articleText.value.length;
    charCountDisplay.textContent = count;
    
    // テキストがある時だけ分析ボタンを有効化
    analyzeBtn.disabled = count === 0;
}

/**
 * 分析を実行
 */
async function handleAnalyze() {
    const text = articleText.value.trim();
    const title = articleTitle.value.trim();

    // バリデーション
    if (!text) {
        showError('テキストを入力してください');
        return;
    }

    if (text.length > 10000) {
        showError('テキストが長すぎます（最大10,000文字）');
        return;
    }

    // UI更新
    hideError();
    showLoadingSpinner();
    analyzeBtn.disabled = true;

    try {
        // API呼び出し
        const response = await fetch('/api/analyze', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({
                text: text,
                title: title || undefined,
                post_instructions: postInstructions ? postInstructions.value.trim() : undefined,
            })
        });

        const data = await response.json();

        if (!response.ok || data.status === 'error') {
            throw new Error(data.message || '分析に失敗しました');
        }

        // 結果表示
        displayResults(data.data);

    } catch (error) {
        console.error('エラー:', error);
        showError(error.message || '分析中にエラーが発生しました');
    } finally {
        hideLoadingSpinner();
        analyzeBtn.disabled = false;
    }
}

/**
 * 投稿文のみを再生成
 */
async function handleRegeneratePost() {
    // 必要な要素を取得
    const text = articleText.value.trim();
    const summary = summaryText.textContent || '';
    const discussion = Array.from(discussionList.querySelectorAll('li')).map(li => li.textContent);
    const instructions = postInstructions ? postInstructions.value.trim() : '';

    if (!text) {
        showError('元記事のテキストが必要です');
        return;
    }

    hideError();
    showLoadingSpinner();
    regeneratePostBtn.disabled = true;

    try {
        const response = await fetch('/api/regenerate_post', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({
                text: text,
                summary: summary,
                discussion_points: discussion,
                post_instructions: instructions || undefined,
            })
        });

        const data = await response.json();
        if (!response.ok || data.status === 'error') throw new Error(data.message || '再生成に失敗しました');

        socialPostText.textContent = data.data.social_post;
        postCharCount.textContent = data.data.character_count;
        showCopiedNotification('投稿文を再生成しました');

    } catch (err) {
        console.error('再生成エラー:', err);
        showError(err.message || '投稿文再生成に失敗しました');
    } finally {
        hideLoadingSpinner();
        regeneratePostBtn.disabled = false;
    }
}

/**
 * 結果を表示
 */
function displayResults(data) {
    // サマリー表示
    summaryText.textContent = data.summary;

    // 論点表示
    discussionList.innerHTML = '';
    data.discussion_points.forEach(point => {
        const li = document.createElement('li');
        li.textContent = point;
        discussionList.appendChild(li);
    });

    // SNS投稿文表示
    socialPostText.textContent = data.social_post;
    postCharCount.textContent = data.character_count;

    // 結果セクション表示
    resultsSection.classList.remove('hidden');

    // ページをスクロール
    resultsSection.scrollIntoView({ behavior: 'smooth' });
}

/**
 * 要素をクリップボードにコピー
 */
async function handleCopyElement(event) {
    const btn = event.currentTarget;
    const targetId = btn.getAttribute('data-target');
    const targetElement = document.getElementById(targetId);

    if (!targetElement) return;

    try {
        let text = '';
        
        if (targetId === 'discussion-list') {
            // リスト要素の場合
            const items = targetElement.querySelectorAll('li');
            text = Array.from(items).map(item => item.textContent).join('\n');
        } else {
            // テキスト要素の場合
            text = targetElement.textContent;
        }

        // クリップボードにコピー
        await navigator.clipboard.writeText(text);

        // フィードバック表示
        showCopiedNotification();

        // ボタン表示変更
        const originalText = btn.textContent;
        btn.textContent = '✓';
        setTimeout(() => {
            btn.textContent = originalText;
        }, 2000);

    } catch (error) {
        console.error('コピーエラー:', error);
        showError('コピーに失敗しました');
    }
}

/**
 * 投稿文をコピー
 */
async function handleCopyPost() {
    const text = socialPostText.textContent;

    if (!text) {
        showError('コピーする内容がありません');
        return;
    }

    try {
        await navigator.clipboard.writeText(text);
        showCopiedNotification('投稿文をコピーしました！');

        // ボタン表示変更
        const originalText = copyPostBtn.textContent;
        copyPostBtn.textContent = '✓ コピーしました';
        setTimeout(() => {
            copyPostBtn.textContent = originalText;
        }, 2000);

    } catch (error) {
        console.error('コピーエラー:', error);
        showError('コピーに失敗しました');
    }
}

/**
 * リセット
 */
function handleReset() {
    articleTitle.value = '';
    articleText.value = '';
    charCountDisplay.textContent = '0';
    resultsSection.classList.add('hidden');
    hideError();
    analyzeBtn.disabled = true;
    articleText.focus();
}

/**
 * エラー表示
 */
function showError(message) {
    errorMessage.textContent = message;
    errorMessage.classList.remove('hidden');
}

/**
 * エラー非表示
 */
function hideError() {
    errorMessage.classList.add('hidden');
}

/**
 * ローディング表示
 */
function showLoadingSpinner() {
    loadingSpinner.classList.remove('hidden');
}

/**
 * ローディング非表示
 */
function hideLoadingSpinner() {
    loadingSpinner.classList.add('hidden');
}

/**
 * コピー完了通知表示
 */
function showCopiedNotification(message = 'コピーしました！') {
    const notification = document.createElement('div');
    notification.className = 'copied-notification';
    notification.textContent = message;
    document.body.appendChild(notification);

    // 2秒後に削除
    setTimeout(() => {
        notification.remove();
    }, 2000);
}

/**
 * 初期化実行
 */
document.addEventListener('DOMContentLoaded', init);
