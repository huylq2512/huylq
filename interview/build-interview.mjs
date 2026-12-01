// Rebuild: node interview/build-interview.mjs [absolute path to marked's entry module]
// Without the optional path, install `marked` in your Node environment first.
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath, pathToFileURL } from 'node:url';
const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const { marked } = await import(process.argv[2] ? pathToFileURL(process.argv[2]).href : 'marked');
const source = fs.readFileSync(path.join(root, 'interview/interview-answers-en-vi.md'), 'utf8');
const esc = s => s.replaceAll('&', '&amp;').replaceAll('<', '&lt;').replaceAll('>', '&gt;').replaceAll('"', '&quot;');
const render = s => marked.parse(s, { gfm: true });
const parts = source.split(/(?=^## )/m);
let questions = 0;
const chapters = parts.slice(1).map((part, index) => {
  const title = part.match(/^## (.+)/)[1];
  const body = part.replace(/^## .+\r?\n/, '');
  const items = body.split(/(?=^### \d+ )/m);
  const content = items.map(item => {
    const match = item.match(/^### (\d+) (.+)\r?\n/);
    if (!match) return `<div class="chapter-notes">${render(item)}</div>`;
    questions++;
    const [, number, heading] = match;
    const chunks = item.slice(match[0].length).split(/(?=^\*\*(?:English|Tiếng Việt)[^\n]*\*\*)/m);
    const answers = chunks.map(chunk => {
      const language = /^\*\*English/.test(chunk) ? 'en' : /^\*\*Tiếng Việt/.test(chunk) ? 'vi' : '';
      return `<div${language ? ` class="answer answer-${language}" lang="${language}"` : ' class="note"'}>${render(chunk)}</div>`;
    }).join('');
    return `<details class="question" id="q-${number}" data-number="${number}"${number === '1' ? ' open' : ''}><summary><span class="q-number">${number.padStart(3, '0')}</span><h3>${esc(heading)}</h3></summary><div class="question-body">${answers}<a class="permalink" href="#q-${number}" aria-label="Liên kết đến câu ${number}">Liên kết câu ${number}</a></div></details>`;
  }).join('');
  return { title, id: `chapter-${index + 1}`, count: items.filter(x => /^### \d+ /m.test(x)).length, content };
});
if (questions !== 124) throw new Error(`Expected 124 questions; found ${questions}`);
const nav = chapters.map(c => `<a href="#${c.id}" data-nav="${c.id}"><span>${esc(c.title)}</span>${c.count ? `<small>${c.count}</small>` : ''}</a>`).join('');
const body = chapters.map(c => `<section class="chapter${c.count ? ' has-questions' : ' appendix'}" id="${c.id}"><header class="chapter-heading"><h2>${esc(c.title)}</h2>${c.count ? `<span>${c.count} câu hỏi</span>` : ''}</header>${c.content}</section>`).join('');
const overview = render(parts[0].replace(/^# .+\r?\n/, ''));
const html = `<!doctype html>
<html lang="vi"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="description" content="124 câu hỏi và câu trả lời phỏng vấn Anh–Việt: Python, SQL, AI, ERP, Team Lead và ứng tuyển LITE-ON.">
<title>Luyện phỏng vấn Anh–Việt · Lưu Quang Huy</title>
<link rel="stylesheet" href="interview.css"></head>
<body><a class="skip" href="#main">Đến nội dung chính</a>
<div class="layout"><aside class="sidebar"><a class="brand" href="#top"><span class="brand-mark" aria-hidden="true">H</span><span>LƯU QUANG HUY<small>Interview notebook</small></span></a>
<div class="side-label">NỘI DUNG ÔN TẬP</div><nav aria-label="Mục lục">${nav}</nav>
<div class="side-footer"><a href="index.html">Học từ vựng</a><a href="tenses.html">Ôn ngữ pháp</a></div></aside>
<main id="main"><header class="hero" id="top"><p class="eyebrow">PHỎNG VẤN PHẦN MỀM · ANH & VIỆT</p><h1>Kể rõ kinh nghiệm.<br><span>Tự tin bước tiếp.</span></h1><p class="lead">Bộ câu hỏi và câu trả lời để luyện nói về công việc, giải pháp kỹ thuật và những dự án bạn đã làm.</p>
<div class="topics"><span>Python & SQL</span><span>AI & tích hợp</span><span>Giải quyết vấn đề</span><span>Team Lead</span></div>
<div class="stats"><div><strong>124</strong><span>Câu hỏi đầy đủ</span></div><div><strong>14</strong><span>Chủ đề phỏng vấn</span></div><div><strong>EN / VI</strong><span>Học theo từng ý</span></div></div></header>
<div class="mobile-nav"><label for="chapter-select">Chuyển đến chủ đề</label><select id="chapter-select"><option value="">Chọn chủ đề</option>${chapters.map(c => `<option value="${c.id}">${esc(c.title)}</option>`).join('')}</select></div>
<div class="study-tools" aria-label="Công cụ ôn tập"><div class="search-field"><label for="search">Tìm trong câu hỏi và câu trả lời</label><input id="search" type="search" placeholder="Ví dụ: giới thiệu, Python, Scrum…" autocomplete="off"></div>
<fieldset class="language"><legend>Ngôn ngữ câu trả lời</legend><div class="segments"><button type="button" data-lang="both" aria-pressed="true">Anh–Việt</button><button type="button" data-lang="en" aria-pressed="false">English</button><button type="button" data-lang="vi" aria-pressed="false">Tiếng Việt</button></div></fieldset>
<div class="tools-bottom"><p id="result-status" role="status" aria-live="polite" aria-atomic="true">124 câu hỏi · Bấm vào câu hỏi để mở câu trả lời.</p><div><button id="expand" type="button">Mở tất cả</button><button id="collapse" type="button">Thu gọn</button><button id="print" type="button">In tài liệu</button></div></div></div>
<details class="reading-note"><summary>Hướng dẫn sử dụng và lưu ý về câu trả lời mẫu</summary>${overview}</details>
<p id="empty" hidden>Không tìm thấy nội dung phù hợp. Thử từ khóa khác hoặc xóa ô tìm kiếm.</p>
<div id="chapters">${body}</div><footer class="page-footer">Luyện từng ý, nói bằng trải nghiệm thật.<a href="#top">Về đầu trang</a></footer>
</main></div><script src="interview.js"></script></body></html>`;
fs.writeFileSync(path.join(root, 'docs/interview.html'), html);
console.log(`Built docs/interview.html with ${questions} questions and ${chapters.length} sections.`);
