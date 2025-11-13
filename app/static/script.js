const form = document.getElementById('metrics-form');
const statusNode = document.getElementById('status');
const resultsWrapper = document.getElementById('results');
const resultsBody = resultsWrapper.querySelector('tbody');
const errorsWrapper = document.getElementById('errors');
const errorsList = errorsWrapper.querySelector('ul');

function formatNumber(value) {
  if (value === null || value === undefined) {
    return '—';
  }
  return value.toLocaleString('en-US');
}

function resetView() {
  resultsWrapper.hidden = true;
  errorsWrapper.hidden = true;
  resultsBody.innerHTML = '';
  errorsList.innerHTML = '';
}

form.addEventListener('submit', async (event) => {
  event.preventDefault();
  const textarea = form.urls;
  const urls = textarea.value
    .split(/\n|\r/)
    .map((item) => item.trim())
    .filter(Boolean);

  if (!urls.length) {
    statusNode.textContent = '请至少输入一个链接。';
    return;
  }

  resetView();
  statusNode.textContent = '抓取中，请稍候…';
  form.querySelector('button').disabled = true;

  try {
    const response = await fetch('/api/metrics', {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
      },
      body: JSON.stringify({ urls }),
    });

    const payload = await response.json();

    if (!response.ok) {
      throw new Error(payload?.detail ? JSON.stringify(payload.detail) : '请求失败');
    }

    statusNode.textContent = '抓取完成。';
    if (payload.results?.length) {
      resultsWrapper.hidden = false;
      payload.results.forEach((item) => {
        const row = document.createElement('tr');
        const cells = [
          item.platform || '—',
          item.title || '—',
          formatNumber(item.view_count),
          formatNumber(item.comment_count),
          formatNumber(item.repost_count),
          formatNumber(item.like_count),
        ];

        cells.forEach((value, index) => {
          const td = document.createElement('td');
          td.textContent = value;
          const label = ['平台', '标题', '播放量', '评论量', '转发/分享', '点赞'][index];
          td.dataset.label = label;
          row.appendChild(td);
        });

        resultsBody.appendChild(row);
      });
    }

    const failed = payload.failed || {};
    const failedEntries = Object.entries(failed);
    if (failedEntries.length) {
      errorsWrapper.hidden = false;
      failedEntries.forEach(([url, reason]) => {
        const li = document.createElement('li');
        li.innerHTML = `<strong>${url}</strong>：${reason}`;
        errorsList.appendChild(li);
      });
    }
  } catch (error) {
    console.error(error);
    statusNode.textContent = `请求失败：${error.message}`;
  } finally {
    form.querySelector('button').disabled = false;
  }
});
