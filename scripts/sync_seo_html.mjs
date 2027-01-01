#!/usr/bin/env node
/**
 * sync_seo_html.mjs
 *
 * 将 site-content.js 中的数据预渲染为静态 HTML 写入 index.html 的对应容器，
 * 使百度、Bing、Google 以及社交分享爬虫无需执行 JS 即可抓取完整内容。
 *
 * 用法：
 *   node scripts/sync_seo_html.mjs
 *   node scripts/sync_seo_html.mjs --update-sitemap
 *   node scripts/sync_seo_html.mjs --bump-version --update-sitemap
 */

import fs from 'node:fs';
import path from 'node:path';
import vm from 'node:vm';
import { fileURLToPath } from 'node:url';

const __filename = fileURLToPath(import.meta.url);
const __dirname = path.dirname(__filename);
const ROOT = path.resolve(__dirname, '..');

const siteContentPath = path.join(ROOT, 'site-content.js');
const indexPath = path.join(ROOT, 'index.html');
const sitemapPath = path.join(ROOT, 'sitemap.xml');
const versionPath = path.join(ROOT, 'version.json');

function loadSiteContent() {
  const code = fs.readFileSync(siteContentPath, 'utf8');
  const dummyEl = { innerHTML: '' };
  const sandbox = {
    window: {},
    document: {
      getElementById: () => dummyEl,
    },
  };
  vm.runInNewContext(code, sandbox, { filename: 'site-content.js' });
  if (!sandbox.window.SITE_CONTENT) {
    throw new Error('未能从 site-content.js 读取到 window.SITE_CONTENT');
  }
  return sandbox.window.SITE_CONTENT;
}

function renderHeader(content) {
  const h = content.header;
  const dl = content.download;
  return (
    '<h1><a href="' + h.homeUrl + '">' +
    '<img class="logo" src="' + h.logo + '" alt="' + h.logoAlt + '" title="' + h.logoTitle + '"></a>' +
    h.heading + '</h1>' +
    '<p class="subtitle">' + h.subtitle + '<span id="updateDate">' + h.updateDate + '</span></p>' +
    '<a class="download-btn" onclick="forceDownload(\'' + dl.file + '\', \'' + dl.fileName + '\')">' +
    '<svg style="width:18px;height:18px;margin-right:6px;" viewBox="0 0 24 24">' +
    '<path fill="currentColor" d="M19 9h-4V3H9v6H5l7 7 7-7zM5 18v2h14v-2H5z" /></svg>' +
    dl.text +
    '</a>'
  );
}

function renderCards(content) {
  let html = '';
  for (const card of content.cards) {
    html += '<div class="card" style="border-top-color:' + card.borderColor + ';">';
    html += '<div class="card-head"><h2>' + card.name + '</h2>';
    if (card.download) {
      html += '<a class="card-download-btn" onclick="forceDownload(\'' +
        card.download.file + '\', \'' + card.download.fileName + '\', this)">' +
        '<svg style="width:16px;height:16px;margin-right:5px;vertical-align:-2px;" viewBox="0 0 24 24">' +
        '<path fill="currentColor" d="M19 9h-4V3H9v6H5l7 7 7-7zM5 18v2h14v-2H5z" /></svg>' +
        card.download.text + '</a>';
    }
    html += '</div>';

    if (card.tags && card.tags.length) {
      html += '<div class="tags">';
      for (const tag of card.tags) {
        html += '<div class="tag" style="background:' + tag.background + '; color:' + tag.color + ';">' + tag.text + '</div>';
      }
      html += '</div>';
    }

    for (const section of card.sections || []) {
      html += '<div class="section-title">' + section.title + '</div><ul>';
      for (const item of section.items) {
        html += '<li>' + item + '</li>';
      }
      html += '</ul>';
    }

    if (card.inviteCode) {
      html += '<div class="section-title invite-title">🔑 专属邀请码：</div>' +
        '<div class="code-row">' +
        '<div class="code-box" data-code="' + card.inviteCode + '">' + card.inviteCode + '</div>' +
        '<button class="copy-btn" type="button" data-code="' + card.inviteCode + '">复制</button>' +
        '</div>';
    }

    if (card.register) {
      html += '<a href="' + card.register.url + '" target="_blank" rel="noopener noreferrer" class="btn" style="background:' + card.register.background + ';">' + card.register.text + '</a>';
    }

    html += '</div>';
  }
  return html;
}

function renderContact(content) {
  const c = content.contact;
  let html = '<h3>' + c.title + '</h3>' +
    '<p style="color:#666;">' + c.description + '</p>' +
    '<div class="contact-buttons">';
  for (const btn of c.buttons) {
    if (btn.type === 'wechat') {
      html += '<button type="button" onclick="copyWeChat(this)" class="contact-btn wechat">' +
        btn.icon + '<span>' + btn.label + '</span></button>';
    } else {
      html += '<a href="' + btn.url + '" target="_blank" rel="noopener noreferrer" class="contact-btn">' +
        btn.icon + btn.label + '</a>';
    }
  }
  html += '</div>';
  return html;
}

function renderFloating(content) {
  let html = '';
  for (const link of content.floatingLinks) {
    html += '<a class="floating-link ' + link.className + '" href="' + link.href +
      '" target="_blank" rel="noopener noreferrer" aria-label="' + link.ariaLabel + '">' +
      '<span>' + link.text + '</span><span class="floating-icon">' + link.icon + '</span></a>';
  }
  return html;
}

function replaceContainer(html, tag, id, inner) {
  const openRe = new RegExp(`<${tag}\\b[^>]*\\bid="${id}"[^>]*>`, 'i');
  const openMatch = openRe.exec(html);
  if (!openMatch) {
    throw new Error(`未在 index.html 中找到 <${tag} id="${id}"> 容器`);
  }

  const contentStart = openMatch.index + openMatch[0].length;
  const tagTokenRe = new RegExp(`<\\/?${tag}\\b[^>]*>`, 'gi');
  tagTokenRe.lastIndex = contentStart;

  let depth = 1;
  let token;
  while ((token = tagTokenRe.exec(html)) !== null) {
    const raw = token[0];
    if (raw.startsWith('</')) {
      depth -= 1;
      if (depth === 0) {
        return html.slice(0, contentStart) + inner + html.slice(token.index);
      }
    } else if (!raw.endsWith('/>')) {
      depth += 1;
    }
  }

  throw new Error(`未能找到 <${tag} id="${id}"> 的闭合标签 </${tag}>`);
}

function getTodayUtc8() {
  const now = new Date();
  const utc8 = new Date(now.getTime() + 8 * 60 * 60 * 1000);
  return utc8.toISOString().slice(0, 10);
}

function updateSitemapToday() {
  const today = getTodayUtc8();
  let xml = fs.readFileSync(sitemapPath, 'utf8');
  xml = xml.replace(
    /(<loc>https:\/\/kirinbonus\.com\/<\/loc>\s*<lastmod>)\d{4}-\d{2}-\d{2}(<\/lastmod>)/,
    `$1${today}$2`
  );
  fs.writeFileSync(sitemapPath, xml, 'utf8');
  console.log(`Updated sitemap.xml homepage lastmod -> ${today}`);
}

function bumpVersion(html) {
  const today = getTodayUtc8();
  const compactDate = today.replace(/-/g, '');
  let seq = 1;
  if (fs.existsSync(versionPath)) {
    try {
      const prev = JSON.parse(fs.readFileSync(versionPath, 'utf8'));
      const m = /^(\d{8})-(\d+)$/.exec(prev.version || '');
      if (m && m[1] === compactDate) {
        seq = Number(m[2]) + 1;
      }
    } catch { }
  }
  const nextVersion = `${compactDate}-${seq}`;
  fs.writeFileSync(
    versionPath,
    JSON.stringify({ version: nextVersion, updatedAt: today }, null, 2) + '\n',
    'utf8'
  );

  let updated = html;
  updated = updated.replace(/(const SITE_VERSION = ')[^']+(';)/, `$1${nextVersion}$2`);
  updated = updated.replace(/(href="index\.css\?v=)[^"]+(")/, `$1${nextVersion}$2`);
  updated = updated.replace(/(src="site-content\.js\?v=)[^"]+(")/, `$1${nextVersion}$2`);
  updated = updated.replace(/(src="activity-data\.js\?v=)[^"]+(")/, `$1${nextVersion}$2`);
  updated = updated.replace(/(最新返利活动\.png\?v=)[^'"]+(['"])/g, `$1${nextVersion}$2`);
  console.log(`Bumped version.json & index.html ?v= -> ${nextVersion}`);
  return updated;
}

const content = loadSiteContent();
let indexHtml = fs.readFileSync(indexPath, 'utf8');

indexHtml = replaceContainer(indexHtml, 'header', 'siteHeader', renderHeader(content));
indexHtml = replaceContainer(indexHtml, 'div', 'cardsGrid', renderCards(content));
indexHtml = replaceContainer(indexHtml, 'div', 'contactSection', renderContact(content));
indexHtml = replaceContainer(indexHtml, 'div', 'floatingStack', renderFloating(content));

if (process.argv.includes('--bump-version')) {
  indexHtml = bumpVersion(indexHtml);
}

fs.writeFileSync(indexPath, indexHtml, 'utf8');
console.log(`Pre-rendered ${content.cards.length} platform cards into index.html`);

if (process.argv.includes('--update-sitemap')) {
  updateSitemapToday();
}
