# Google Colab Part 2 (c2.py) — Run after c1.py OR combine: cat c1.py c2.py > full_colab.py
import time as _p2_time
print(f"[{_p2_time.strftime('%H:%M:%S')}] ▶ Part 2 started — building UI & launching server...", flush=True)
if "PAGE_HEAD" not in globals() or "setup_tunnel" not in globals():
    raise RuntimeError("Part 1 (k1.py / c1.py) must run in this session before Part 2!")
PAGE = PAGE_HEAD + r"""</head>
<body>
<div id="app" class="home-glow">
  <header>
    <button class="icon-btn" id="menuBtn" aria-label="Menu">
      <svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"><line x1="4" y1="9" x2="20" y2="9"/><line x1="4" y1="15" x2="20" y2="15"/></svg>
    </button>
    <button id="pick">
      <span class="brand" id="pickBrand">Adda</span>
      <span class="mname" id="pickName">Auto</span>
      <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="#9aa0a6" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><polyline points="6 9 12 15 18 9"/></svg>
    </button>
    <div class="hdr-right">
      <button class="icon-btn" id="exportBtn" aria-label="Export Chat" title="Export Chat (.md)">
        <svg width="19" height="19" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round"><path d="M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4"/><polyline points="7 10 12 15 17 10"/><line x1="12" y1="15" x2="12" y2="3"/></svg>
      </button>
      <button class="icon-btn" id="newBtn" aria-label="New Chat" title="New Chat">
        <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round"><path d="M12 20h9"/><path d="M16.5 3.5a2.121 2.121 0 1 1 3 3L7 19l-4 1 1-4Z"/></svg>
      </button>
      <button class="icon-btn" id="hdrSettingsBtn" aria-label="Usage & Settings" title="Usage & Settings">
        <svg width="20" height="20" viewBox="0 0 24 24" fill="currentColor"><circle cx="5" cy="12" r="1.8"/><circle cx="12" cy="12" r="1.8"/><circle cx="19" cy="12" r="1.8"/></svg>
      </button>
    </div>
  </header>

  <main id="log"></main>

  <div class="bottom-dock">
    <div class="dock-row">
      <div class="mode-pills" id="modePills">
        <button class="mode-pill active" data-mode="chat">Chat</button>
        <button class="mode-pill" data-mode="work">Work</button>
      </div>
      <button class="eff-pill" id="effortBtn" data-eff="auto" title="Tap to cycle Power / Effort level">
        <span class="eff-dot"></span>
        <span id="effortTxt">Auto</span>
      </button>
      <button class="dock-util-pill" id="skillBtn" type="button" title="Select active skill (/skill)">
        <span>Skill</span>
      </button>
    </div>
    <div class="engine-pills" id="enginePills">
      <button class="eng-pill active" data-eng="opencode">OpenCode CLI</button>
      <button class="eng-pill" data-eng="claude">Claude Code CLI</button>
      <button class="eng-pill" data-eng="kilo">Kilo Code CLI</button>
      <button class="eng-pill" data-eng="native">Native Agent</button>
    </div>
    <div id="editBanner"><span>Editing prompt · Send to regenerate</span><button type="button" id="editCancelBtn">Cancel</button></div>
    <div id="activeSkillBar"></div>
    <div id="attachPreview"></div>
    <div id="slashMenu"></div>
    <div id="tokCounter"></div>
    <div id="bar">
      <input type="file" id="fileInput" hidden multiple>
      <button class="bar-btn" id="plusBtn" aria-label="Attach">
        <svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"><line x1="12" y1="5" x2="12" y2="19"/><line x1="5" y1="12" x2="19" y2="12"/></svg>
      </button>
      <textarea id="t" rows="1" placeholder="What's next?"></textarea>
      <button class="bar-btn" id="micBtn" aria-label="Voice input">
        <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round"><rect x="9" y="2" width="6" height="12" rx="3"/><path d="M5 10a7 7 0 0 0 14 0"/><line x1="12" y1="17" x2="12" y2="21"/></svg>
      </button>
      <button id="go" aria-label="Send">
        <svg id="goIcon" width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"><line x1="12" y1="19" x2="12" y2="5"/><polyline points="5 12 12 5 19 12"/></svg>
      </button>
    </div>
  </div>
</div>

<button class="scroll-fab" id="scrollFab" aria-label="Scroll to bottom" title="Jump to bottom">
  <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"><polyline points="6 9 12 15 18 9"/></svg>
</button>
<div id="dropOverlay"><div class="drop-card"><div class="drop-ico">📎</div><div class="drop-txt">Drop files to attach</div><div class="drop-sub">Images, code, PDFs, or any file</div></div></div>
<div id="toast"></div>
<div class="shade" id="shade"></div>
<div id="modelDrop"></div>

<aside id="side">
  <div class="side-top">
    <span class="brand" id="sideBrand">Adda</span>
    <button class="icon-btn" id="sideSearchBtn" aria-label="Search">
      <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"><circle cx="11" cy="11" r="7"/><line x1="21" y1="21" x2="16.65" y2="16.65"/></svg>
    </button>
    <button class="icon-btn" id="sideCloseBtn" aria-label="Close">
      <svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"><line x1="18" y1="6" x2="6" y2="18"/><line x1="6" y1="6" x2="18" y2="18"/></svg>
    </button>
  </div>
  <div class="side-search-wrap" id="sideSearchWrap">
    <input class="side-search" id="q" placeholder="Search chats...">
  </div>
  <div class="side-nav">
    <button class="nav-item" id="navNew">
      <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8"><path d="M12 20h9"/><path d="M16.5 3.5a2.121 2.121 0 1 1 3 3L7 19l-4 1 1-4Z"/></svg>
      <span>New Chat</span>
    </button>
    <button class="nav-item" id="navPinFilter">
      <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8"><path d="M12 17v5"/><path d="M9 10.76a2 2 0 0 1-1.11 1.79l-1.78.9A2 2 0 0 0 5 15.24V16a1 1 0 0 0 1 1h12a1 1 0 0 0 1-1v-.76a2 2 0 0 0-1.11-1.79l-1.78-.9A2 2 0 0 1 15 10.76V7a1 1 0 0 1 1-1 2 2 0 0 0 0-4H8a2 2 0 0 0 0 4 1 1 0 0 1 1 1z"/></svg>
      <span id="pinFilterTxt">Pinned Chats</span>
    </button>
    <button class="nav-item" id="navFiles">
      <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8"><path d="M3 7v10a2 2 0 0 0 2 2h14a2 2 0 0 0 2-2V9a2 2 0 0 0-2-2h-6l-2-2H5a2 2 0 0 0-2 2z"/></svg>
      <span>Inputs &amp; Outputs (Storage)</span>
    </button>
    <button class="nav-item" id="navSettings">
      <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8"><circle cx="12" cy="12" r="3"/><path d="M19.4 15a1.65 1.65 0 0 0 .33 1.82l.06.06a2 2 0 1 1-2.83 2.83l-.06-.06a1.65 1.65 0 0 0-1.82-.33 1.65 1.65 0 0 0-1 1.51V21a2 2 0 0 1-4 0v-.09A1.65 1.65 0 0 0 9 19.4a1.65 1.65 0 0 0-1.82.33l-.06.06a2 2 0 1 1-2.83-2.83l.06-.06a1.65 1.65 0 0 0 .33-1.82 1.65 1.65 0 0 0-1.51-1H3a2 2 0 0 1 0-4h.09A1.65 1.65 0 0 0 4.6 9a1.65 1.65 0 0 0-.33-1.82l-.06-.06a2 2 0 1 1 2.83-2.83l.06.06a1.65 1.65 0 0 0 1.82.33H9a1.65 1.65 0 0 0 1-1.51V3a2 2 0 0 1 4 0v.09a1.65 1.65 0 0 0 1 1.51 1.65 1.65 0 0 0 1.82-.33l.06-.06a2 2 0 1 1 2.83 2.83l-.06.06a1.65 1.65 0 0 0-.33 1.82V9a1.65 1.65 0 0 0 1.51 1H21a2 2 0 0 1 0 4h-.09a1.65 1.65 0 0 0-1.51 1z"/></svg>
      <span>Usage & Settings</span>
    </button>
  </div>
  <div class="side-sec-hdr">
    <span id="listScope">All</span>
    <span id="chatCount">0</span>
  </div>
  <div id="chatList"></div>
  <div class="side-foot">
    <button class="pill-dark" id="footSettings" aria-label="Settings">
      <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8"><circle cx="12" cy="12" r="3"/><path d="M12 1v2m0 18v2M4.22 4.22l1.42 1.42m12.72 12.72 1.42 1.42M1 12h2m18 0h2M4.22 19.78l1.42-1.42M18.36 5.64l1.42-1.42"/></svg>
    </button>
    <button class="pill-blue" id="footUsageBadge" style="flex:1;justify-content:center">Left: $10.00</button>
    <button class="pill-blue" id="footNewChat">
      <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2"><path d="M12 20h9"/><path d="M16.5 3.5a2.121 2.121 0 1 1 3 3L7 19l-4 1 1-4Z"/></svg>
      Chat
    </button>
  </div>
</aside>

<div id="settingsModal">
  <div class="set-top">
    <span class="set-title">Settings</span>
    <button class="icon-btn" id="closeSettings" aria-label="Close">✕</button>
  </div>
  <div class="set-tabs">
    <button type="button" class="set-tab active" data-stab="general">General</button>
    <button type="button" class="set-tab" data-stab="usage">Usage</button>
    <button type="button" class="set-tab" data-stab="memory">Memory</button>
    <button type="button" class="set-tab" data-stab="tools">Tools &amp; Skills</button>
  </div>
  <div class="set-body">
    <div class="set-pane active" id="spane-general">
      <div class="set-section">
        <div class="set-sec-title">Appearance</div>
        <div class="theme-row" id="themeRow">
          <button type="button" class="theme-btn" data-th="oled"><span class="th-sw th-oled"></span>OLED</button>
          <button type="button" class="theme-btn" data-th="midnight"><span class="th-sw th-midnight"></span>Midnight</button>
          <button type="button" class="theme-btn" data-th="emerald"><span class="th-sw th-emerald"></span>Olive</button>
          <button type="button" class="theme-btn" data-th="cream"><span class="th-sw th-cream"></span>Cream</button>
        </div>
        <div style="margin-top:12px">
          <label class="set-lbl" id="langLbl" for="langSel">Language</label>
          <select class="set-inp" id="langSel">
            <option value="en">English (Default)</option>
            <option value="bn">বাংলা (Bangla)</option>
          </select>
        </div>
      </div>
      <div class="set-section">
        <div class="set-sec-title">Model &amp; Reasoning</div>
        <div class="prof-pill" id="modelProfPill"></div>
        <div class="set-grid">
          <div>
            <label class="set-lbl">Power / Effort</label>
            <select class="set-inp" id="effortSel">
              <option value="auto">Auto (Default)</option>
              <option value="low">Low (Fast)</option>
              <option value="medium">Medium (Balanced)</option>
              <option value="high">High (Deep)</option>
              <option value="max">Max (Full)</option>
            </select>
          </div>
          <div>
            <label class="set-lbl">Temperature ("auto")</label>
            <input class="set-inp" id="tempInp" type="text" placeholder="auto">
          </div>
        </div>
        <label class="set-lbl">OpenCode API Key</label>
        <input class="set-inp" id="ocKeyInp" type="text" placeholder="public">
        <label class="set-lbl">System Instructions (Optional)</label>
        <textarea class="set-inp" id="sysInp" rows="2" placeholder="Concise, direct instructions applied across chats."></textarea>
      </div>
      <div class="set-section">
        <div class="set-sec-title">Data &amp; Backup</div>
        <input type="file" id="importBackupInp" accept=".json,application/json" hidden>
        <div class="set-row-btns" style="margin-top:0;grid-template-columns:1fr 1fr 1fr">
          <button type="button" class="set-sec-btn" id="backupAllBtn">Export JSON</button>
          <button type="button" class="set-sec-btn" id="importBackupBtn">Import JSON</button>
          <button type="button" class="set-sec-btn danger" id="clearChatsBtn">Clear Unpinned</button>
        </div>
      </div>
    </div>

    <div class="set-pane" id="spane-usage">
      <div class="quota-card" id="quotaBox"></div>
      <div class="set-section">
        <div class="set-sec-title">Quota &amp; Sync</div>
        <div class="set-grid">
          <div>
            <label class="set-lbl">Daily Used Sync ($)</label>
            <input class="set-inp" id="syncDaily" type="number" step="0.01" min="0">
          </div>
          <div>
            <label class="set-lbl">Monthly Used Sync ($)</label>
            <input class="set-inp" id="syncMonthly" type="number" step="0.01" min="0">
          </div>
          <div>
            <label class="set-lbl">Daily Quota ($)</label>
            <input class="set-inp" id="dailyQuotaInp" type="number" step="1" min="1">
          </div>
          <div>
            <label class="set-lbl">Monthly Quota ($)</label>
            <input class="set-inp" id="monthlyQuotaInp" type="number" step="1" min="1">
          </div>
        </div>
      </div>
    </div>

    <div class="set-pane" id="spane-memory">
      <div class="set-section">
        <div class="set-sec-title">Persistent Memory (Token-Compact)</div>
        <div style="font-size:12.5px;color:var(--muted);margin-bottom:10px;line-height:1.45">Short facts kept across chats (capped compactly so extra tokens aren't wasted). Tip: type <code>/remember your fact</code> in chat.</div>
        <div class="mem-add-row">
          <input class="set-inp" id="memNewInp" type="text" placeholder="e.g. Prefer clean Bengali replies with short code comments">
          <button type="button" class="set-sec-btn" id="memAddBtn" style="white-space:nowrap;padding:0 14px">Add</button>
        </div>
        <div class="mem-list" id="memList"></div>
      </div>
    </div>

    <div class="set-pane" id="spane-tools">
      <div class="set-section">
        <div class="set-sec-title">Runtime Environment</div>
        <div class="tool-grid" id="toolsGrid"></div>
      </div>
      <div class="set-section">
        <div class="set-sec-title">Skills Library</div>
        <div style="display:flex;align-items:center;justify-content:space-between;gap:10px">
          <span style="font-size:13px;color:var(--text-2)" id="toolsSkillsNote">Loading skills...</span>
          <button type="button" class="set-sec-btn" id="openSkillFromSettings">Browse Skills</button>
        </div>
      </div>
    </div>
  </div>
  <div class="set-foot">
    <span class="set-uid" id="uidBadge"><span class="sync-dot"></span>Live sync</span>
    <button class="set-save" id="saveSettings">Save Changes</button>
  </div>
</div>

<div id="filesModal">
  <div class="files-top">
    <div class="set-h" style="margin-bottom:8px">
      <span>Inputs &amp; Outputs</span>
      <div style="display:flex;gap:6px;align-items:center">
        <button class="f-act" id="refreshFilesBtn" type="button" title="Refresh files" style="padding:5px 10px;font-size:12px">↻ Refresh</button>
        <button class="icon-btn" id="closeFiles" aria-label="Close">✕</button>
      </div>
    </div>
    <div class="tab-row" style="margin-bottom:0">
      <button class="tab-btn active" id="tabOut">Outputs</button>
      <button class="tab-btn" id="tabIn">Inputs</button>
      <button class="tab-btn" id="tabDrive">Drive</button>
    </div>
    <div class="files-toolbar">
      <input class="files-search" id="filesSearch" type="search" placeholder="Search by name or folder...">
      <select class="files-sort" id="filesSort">
        <option value="newest">Newest</option>
        <option value="name">Name (A–Z)</option>
        <option value="size">Largest</option>
      </select>
      <div id="filesActions" style="display:flex;gap:6px"></div>
    </div>
    <div class="f-cats" id="filesCats">
      <button type="button" class="f-cat active" data-cat="all">All</button>
      <button type="button" class="f-cat" data-cat="media">Media &amp; 3D</button>
      <button type="button" class="f-cat" data-cat="code">Code</button>
      <button type="button" class="f-cat" data-cat="doc">Docs</button>
      <button type="button" class="f-cat" data-cat="other">Other</button>
    </div>
  </div>
  <input type="file" id="bulkInput" hidden multiple>
  <div class="files-body">
    <div id="filesSummary" class="f-summary"></div>
    <div id="filesDropZone" class="dropzone-in" style="display:none">Drop files here or click to upload to <b>inputs/</b></div>
    <div id="filesList"></div>
  </div>
</div>

<div id="skillModal">
  <div class="set-h" style="margin-bottom:8px">
    <span>Skills <span id="skillSelCount" style="font-size:12px;color:var(--muted);font-weight:500;margin-left:6px"></span></span>
    <button class="icon-btn" id="closeSkillModal" aria-label="Close">✕</button>
  </div>
  <input class="m-search" id="skillSearch" type="search" placeholder="Search 3D, 2.5D, 2D, Blender, GSAP, Remotion, Rive...">
  <div id="skillList"></div>
  <div class="sk-foot">
    <button type="button" class="fb-btn" id="clearAllSkillsBtn">Clear All</button>
    <button type="button" class="fb-btn primary" id="applySkillsBtn">Done</button>
  </div>
</div>

<div id="previewModal">
  <div class="set-h" style="margin-bottom:0">
    <span id="previewTitle" style="font-size:15px;white-space:nowrap;overflow:hidden;text-overflow:ellipsis;max-width:75%">Preview</span>
    <div style="display:flex;gap:6px;align-items:center">
      <a id="previewDl" class="f-act" href="#" download>Download</a>
      <button class="icon-btn" id="closePreview" aria-label="Close">✕</button>
    </div>
  </div>
  <div id="previewBody"></div>
</div>

<div id="freebuffModal">
  <div class="set-h" style="margin-bottom:0">
    <span>Freebuff <span id="fbBadge" class="tool-badge no" style="margin-left:6px;vertical-align:middle">Checking</span></span>
    <button class="icon-btn" id="closeFbModal" aria-label="Close">✕</button>
  </div>
  <div class="fb-login-card" id="fbLoginCard">
    <div style="color:var(--text-2);line-height:1.45">Freebuff requires a <b>1-time login</b> (no API key or card needed; ad-funded free models) and runs as an interactive terminal agent.</div>
    <div class="fb-login-row">
      <div style="display:flex;gap:8px;flex-wrap:wrap">
        <button type="button" class="fb-btn primary" id="fbLoginBtn">1-Click Login</button>
        <a class="fb-btn" id="fbLoginLink" href="#" target="_blank" rel="noopener" style="display:none">Open Login Link ↗</a>
      </div>
      <span id="fbLoginNote" style="font-size:12px;color:var(--muted)"></span>
    </div>
  </div>
  <div style="font-size:12.5px;color:var(--text-2);background:var(--surface-2,#1a1d24);border:1px solid var(--border);border-radius:10px;padding:10px 12px;line-height:1.45">
    Freebuff is integrated directly inside <b>Work Mode → Freebuff</b>. After signing in once, just type tasks in the main chat box — replies appear cleanly like OpenCode &amp; Claude Code.
  </div>
  <details style="margin-top:8px">
    <summary style="cursor:pointer;font-size:12px;color:var(--muted)">Advanced: Raw Debug Terminal (optional)</summary>
    <pre class="fb-term-out" id="fbTermOut" style="margin-top:8px;max-height:180px">Optional raw terminal output.</pre>
    <div class="fb-term-bar" style="margin-top:6px">
      <button type="button" class="fb-btn" id="fbStartBtn">Start Raw</button>
      <input class="fb-term-inp" id="fbInp" type="text" placeholder="Raw command">
      <button type="button" class="fb-btn" id="fbSendBtn">Send</button>
      <button type="button" class="fb-btn" id="fbCtrlCBtn" title="Send Ctrl+C">^C</button>
      <button type="button" class="fb-btn danger" id="fbStopBtn">Stop</button>
    </div>
  </details>
</div>
<script>
const $ = id => document.getElementById(id);
const el = (tag, cls, text) => {
  const e = document.createElement(tag);
  if (cls) e.className = cls;
  if (text != null) e.textContent = text;
  return e;
};
const short = m => {
  if (!m) return '';
  if (m === 'auto') return 'Auto';
  if (m.startsWith('auto:')) return 'Auto (' + m.slice(5) + ')';
  return m.split('/').pop().split('@')[0];
};
const fmtTok = n => n >= 1e6 ? (n/1e6).toFixed(2)+'M' : n >= 1e3 ? (n/1e3).toFixed(1)+'k' : String(n||0);
const escHtml = s => String(s == null ? '' : s).replace(/[&<>"']/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
const stripMdForSpeech = s => String(s || '').replace(/```[\s\S]*?```/g, ' Code block. ').replace(/`([^`]+)`/g, '$1').replace(/[#*_~>\[\]()]/g, ' ').replace(/\s+/g, ' ').trim();
let toastTimer = null;
function showToast(msg, ms = 1800) {
  const t = $('toast');
  if (!t) return;
  t.textContent = msg;
  t.classList.add('on');
  clearTimeout(toastTimer);
  toastTimer = setTimeout(() => t.classList.remove('on'), ms);
}

let modelList = [];
let selectedModel = 'auto';
let mode = 'chat';
let workEngine = 'opencode';
let chats = [];
let curId = null;
const activeJobs = Object.create(null); // per-chat concurrent jobs: { [chatId]: {jobId, aborter, status, startTs, lastRender} }
const isCurBusy = () => !!(curId && activeJobs[curId]);
let pinnedOnly = false;
let attachments = [];
let editingIdx = null;
const isAnthropicModel = m => {
  if (!m) return false;
  const s = (typeof m === 'string' ? m : (m.id || '')).toLowerCase();
  return s.includes('claude') || s.includes('anthropic');
};
function ensureClaudeCompatible() {
  if (mode !== 'work' || workEngine !== 'claude') return;
  const res = resolveModel();
  if (isAnthropicModel(res)) return;
  const claudePool = modelList.filter(x => isAnthropicModel(x) && x.provider !== 'opencode-free');
  if (claudePool.length) {
    selectedModel = claudePool.slice().sort((a,b) => b.max_output - a.max_output)[0].id;
    updateBadges();
    saveAll();
  }
}
let activeStorageTab = 'outputs';
let cfg = {temp:'auto', effort:'auto', theme:'oled', system:'', dailyQuota:10, monthlyQuota:100, dailyOffset:0, monthlyOffset:0, opencodeKey:'public', resetUtcHour:0};
let usage = {dailySpent:0, monthlySpent:0, byModel:{}};
let memoryItems = [];
let skillsList = [];
let activeSkills = [];
let stateRev = 0;
let currentUserId = '';

const getCur = () => chats.find(c => c.id === curId) || null;

let saveTimer = null;
function saveAll() {
  try {
    localStorage.setItem('g_chats', JSON.stringify(chats.slice(0, 60)));
    localStorage.setItem('g_model', selectedModel);
    localStorage.setItem('g_cfg', JSON.stringify(cfg));
    localStorage.setItem('g_mem', JSON.stringify(memoryItems));
    localStorage.setItem('g_sync_ts', String(Date.now()));
  } catch(e){}
  clearTimeout(saveTimer);
  saveTimer = setTimeout(() => {
    fetch('/state', {
      method: 'POST',
      headers: {'Content-Type':'application/json'},
      body: JSON.stringify({chats: chats.slice(0, 60), selectedModel, cfg, memory: memoryItems})
    }).then(r => r.json()).then(d => {
      if (d && d.rev) stateRev = Math.max(stateRev, Number(d.rev));
    }).catch(()=>{});
  }, 220);
}

function closeOverlays() {
  $('side').classList.remove('open');
  $('modelDrop').classList.remove('open');
  $('settingsModal').classList.remove('open');
  $('filesModal').classList.remove('open');
  if ($('skillModal')) $('skillModal').classList.remove('open');
  if ($('previewModal')) $('previewModal').classList.remove('open');
  if ($('freebuffModal')) $('freebuffModal').classList.remove('open');
  $('shade').classList.remove('on');
}
function openOverlay(id) {
  closeOverlays();
  $(id).classList.add('open');
  $('shade').classList.add('on');
}
$('shade').onclick = closeOverlays;

function resolveModel() {
  if (!modelList.length) return '';
  if (selectedModel === 'auto') {
    const kagglePaid = modelList.filter(x => x.provider !== 'opencode-free' && x.provider !== 'local-gpu' && x.provider !== 'kilo-free');
    const localGpu = modelList.filter(x => x.provider === 'local-gpu');
    const pool = kagglePaid.length ? kagglePaid : (localGpu.length ? localGpu : modelList);
    return pool.slice().sort((a,b) => b.max_output - a.max_output)[0].id;
  }
  if (selectedModel.startsWith('auto:')) {
    const prov = selectedModel.slice(5);
    const pool = modelList.filter(x => x.provider === prov);
    if (pool.length) return pool.slice().sort((a,b) => b.max_output - a.max_output)[0].id;
  }
  if (modelList.some(x => x.id === selectedModel)) return selectedModel;
  return modelList[0].id;
}

function updateBadges() {
  const resolved = resolveModel();
  const meta = modelList.find(x => x.id === resolved);
  const brand = selectedModel === 'auto' ? 'Adda' : (meta ? meta.brand : 'Adda');
  $('pickBrand').textContent = brand;
  $('sideBrand').textContent = brand;
  document.title = brand;
  $('pickName').textContent = selectedModel === 'auto' ? 'Auto' : short(selectedModel);
  const dUsed = (usage.dailySpent || 0) + (cfg.dailyOffset || 0);
  const dLeft = Math.max((cfg.dailyQuota || 10) - dUsed, 0);
  $('footUsageBadge').textContent = `${(cfg.lang === 'bn' ? 'বাকি' : 'Left')}: $${dLeft.toFixed(2)}`;
}

let modelQuery = '';
function renderModelDropdown(keepFocus = false) {
  const drop = $('modelDrop');
  const prevCaret = keepFocus && $('mSearch') ? $('mSearch').selectionStart : null;
  drop.replaceChildren();

  const sWrap = el('div', 'm-search-wrap');
  const sInp = el('input', 'm-search');
  sInp.id = 'mSearch';
  sInp.type = 'search';
  sInp.placeholder = 'Search models...';
  sInp.value = modelQuery;
  sInp.oninput = () => { modelQuery = sInp.value; renderModelDropdown(true); };
  sWrap.append(sInp);
  drop.append(sWrap);

  const mq = modelQuery.trim().toLowerCase();
  if (!mq) {
    const autoAll = el('button', 'm-opt');
    autoAll.innerHTML = `<span class="chk">${selectedModel==='auto'?'✓':''}</span><div class="info"><div class="title">Auto (Best Kaggle Model)</div><div class="sub">Highest max output · skips rate-limited free tier</div></div>`;
    autoAll.onclick = () => { selectedModel = 'auto'; updateBadges(); saveAll(); closeOverlays(); };
    drop.append(autoAll);
  }

  const groups = {};
  for (const m of modelList) {
    if (mq && !m.id.toLowerCase().includes(mq) && !m.provider.toLowerCase().includes(mq)) continue;
    (groups[m.provider] = groups[m.provider] || []).push(m);
  }
  const entries = Object.entries(groups);
  if (!entries.length) {
    drop.append(el('div', 'm-group', 'No matching models'));
  }
  for (const [prov, items] of entries) {
    drop.append(el('div', 'm-group', prov));
    const autoKey = 'auto:' + prov;
    const isAutoSel = selectedModel === autoKey;
    const provLocked = (mode === 'work' && workEngine === 'claude' && !items.some(x => isAnthropicModel(x)));
    if (!mq) {
      const pAuto = el('button', 'm-opt' + (provLocked ? ' disabled' : ''));
      pAuto.disabled = provLocked;
      pAuto.innerHTML = `<span class="chk">${isAutoSel?'✓':''}</span><div class="info"><div class="title">Auto (${escHtml(prov)})</div><div class="sub">${provLocked ? 'Claude Code CLI: Anthropic only' : 'Best ' + escHtml(prov) + ' model · auto max'}</div></div>`;
      if (!provLocked) pAuto.onclick = () => { selectedModel = autoKey; updateBadges(); saveAll(); closeOverlays(); };
      drop.append(pAuto);
    }

    for (const m of items) {
      const claudeOnlyLock = (mode === 'work' && workEngine === 'claude' && !isAnthropicModel(m));
      const b = el('button', 'm-opt' + (claudeOnlyLock ? ' disabled' : ''));
      const isSel = selectedModel === m.id;
      const isFree = m.price_in === 0 && m.price_out === 0;
      const priceTag = isFree ? `<span class="m-badge free">FREE $0</span>` : `<span class="m-badge">$${escHtml(m.price_in)}/$${escHtml(m.price_out)} /1M</span>`;
      const lockNote = claudeOnlyLock ? `<span class="m-badge">OpenCode/Native only</span>` : '';
      b.innerHTML = `<span class="chk">${isSel?'✓':''}</span><div class="info"><div class="title">${escHtml(short(m.id))}</div><div class="sub">${priceTag}<span>${Math.round(m.max_output/1024)}K max</span>${lockNote}</div></div>`;
      b.disabled = claudeOnlyLock;
      if (!claudeOnlyLock) {
        b.onclick = () => { selectedModel = m.id; updateBadges(); saveAll(); closeOverlays(); };
      }
      drop.append(b);
    }
  }
  if (keepFocus) {
    sInp.focus();
    if (prevCaret != null) sInp.setSelectionRange(prevCaret, prevCaret);
  }
}

$('pick').onclick = () => {
  if ($('modelDrop').classList.contains('open')) return closeOverlays();
  modelQuery = '';
  renderModelDropdown();
  openOverlay('modelDrop');
};

function renderMarkdown(text) {
  const html = DOMPurify.sanitize(marked.parse(text || ''), {FORBID_TAGS:['img','script','iframe']});
  const tmp = document.createElement('div');
  tmp.innerHTML = html;
  tmp.querySelectorAll('pre').forEach(pre => {
    const btn = el('button', 'code-copy', 'Copy');
    btn.onclick = () => {
      const code = pre.querySelector('code')?.textContent || pre.textContent;
      navigator.clipboard.writeText(code).then(() => { btn.textContent = 'Copied'; setTimeout(() => btn.textContent = 'Copy', 1500); });
    };
    pre.appendChild(btn);
  });
  return tmp;
}

const TERM_SVG = '<svg width="13" height="13" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><rect x="2" y="3" width="20" height="14" rx="2"/><line x1="8" y1="21" x2="16" y2="21"/><line x1="12" y1="17" x2="12" y2="21"/></svg>';
const CHEV_DOWN_SVG = '<svg class="chev" width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"><polyline points="6 9 12 15 18 9"/></svg>';

function makeTimelineItem(label, output, isTerm, isActive) {
  const it = el('div', 'tl-item' + (isActive ? ' active' : ''));
  const ico = el('span', 'tl-ico');
  ico.innerHTML = isTerm ? TERM_SVG : '<span class="tl-dot"></span>';
  const hdr = el('div', 'tl-item-hdr');
  hdr.append(el('span', '', label));
  it.append(ico, hdr);
  if (output && String(output).trim()) {
    const out = el('div', 'tl-out', output);
    hdr.onclick = () => it.classList.toggle('open');
    it.append(out);
  }
  return it;
}

function createAssistantBlock(m, isLast, liveChatId) {
  const wrap = el('div', 'a-block');
  const isLive = !!(liveChatId && isLast && activeJobs[liveChatId]);
  if (isLive) {
    wrap.dataset.liveCid = String(liveChatId);
    const bar = el('div', 'think-toggle');
    bar.append(el('span', 'pulse'));
    bar.append(el('span', 'live-status-txt', activeJobs[liveChatId].status || 'Working...'));
    const lt = el('span', 'live-time', ((performance.now() - activeJobs[liveChatId].startTs)/1000).toFixed(1) + 's');
    bar.append(lt);
    wrap.append(bar);
  }
  if (m.think) {
    const tb = el('div', 'think-box');
    const tog = el('button', 'think-toggle');
    tog.innerHTML = `<span>${m.thinkingDone ? 'Show thinking' : 'Thinking...'}</span><svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><polyline points="9 18 15 12 9 6"/></svg>`;
    const tbody = el('div', 'think-body', m.think);
    tog.onclick = () => { tog.classList.toggle('open'); tbody.classList.toggle('open'); };
    tb.append(tog, tbody);
    wrap.append(tb);
  }
  if (m.steps && m.steps.length) {
    const tl = el('div', 'tl-wrap');
    const hdr = el('button', 'tl-hdr' + (isLive ? ' open' : ''));
    const sum = m.steps[m.steps.length - 1].label.slice(0, 56);
    hdr.innerHTML = `<span>${escHtml(sum)} (${m.steps.length} steps)</span>${CHEV_DOWN_SVG}`;
    const body = el('div', 'tl-body' + (isLive ? ' open' : ''));
    hdr.onclick = () => { hdr.classList.toggle('open'); body.classList.toggle('open'); };
    for (const s of m.steps) {
      body.append(makeTimelineItem(s.label, s.output, s.kind === 'term', false));
    }
    tl.append(hdr, body);
    wrap.append(tl);
  }
  if (m.files && m.files.length) {
    const fb = el('div', 'work-files');
    for (const wf of m.files) {
      const chip = el('div', 'file-chip');
      const sName = escHtml(wf.name);
      chip.innerHTML = `<span>📄 ${sName}</span><a href="/workspace_file?path=${encodeURIComponent(wf.path)}" target="_blank" rel="noopener">Open</a><a href="/workspace_file?path=${encodeURIComponent(wf.path)}&dl=1" download="${sName}">Download</a>`;
      fb.append(chip);
    }
    wrap.append(fb);
  }
  const content = el('div', 'a-content');
  content.appendChild(renderMarkdown(m.content));
  wrap.append(content);

  const actions = el('div', 'a-actions');
  const like = el('button', 'act-btn');
  like.innerHTML = `<svg width="17" height="17" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8"><path d="M7 10v12"/><path d="M15 5.88 14 10h5.83a2 2 0 0 1 1.92 2.56l-2.33 8A2 2 0 0 1 17.5 22H4a2 2 0 0 1-2-2v-8a2 2 0 0 1 2-2h2.76a2 2 0 0 0 1.79-1.11L12 2a3.13 3.13 0 0 1 3 3.88Z"/></svg>`;
  like.onclick = () => like.classList.toggle('liked');

  const dislike = el('button', 'act-btn');
  dislike.innerHTML = `<svg width="17" height="17" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8"><path d="M17 14V2"/><path d="M9 18.12 10 14H4.17a2 2 0 0 1-1.92-2.56l2.33-8A2 2 0 0 1 6.5 2H20a2 2 0 0 1 2 2v8a2 2 0 0 1-2 2h-2.76a2 2 0 0 0-1.79 1.11L12 22a3.13 3.13 0 0 1-3-3.88Z"/></svg>`;
  dislike.onclick = () => dislike.classList.toggle('liked');

  const copyBtn = el('button', 'act-btn');
  copyBtn.title = 'Copy';
  copyBtn.innerHTML = `<svg width="17" height="17" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8"><rect x="9" y="9" width="13" height="13" rx="2"/><path d="M5 15H4a2 2 0 0 1-2-2V4a2 2 0 0 1 2-2h9a2 2 0 0 1 2 2v1"/></svg>`;
  copyBtn.onclick = () => navigator.clipboard.writeText(m.content || '').then(() => { copyBtn.style.color = 'var(--blue)'; showToast('Copied response'); setTimeout(() => copyBtn.style.color = '', 1200); });

  actions.append(like, dislike, copyBtn);

  if (isLast && !isLive) {
    const regenBtn = el('button', 'act-btn');
    regenBtn.title = 'Regenerate response';
    regenBtn.innerHTML = `<svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round"><polyline points="23 4 23 10 17 10"/><path d="M20.49 15a9 9 0 1 1-2.12-9.36L23 10"/></svg>`;
    regenBtn.onclick = () => {
      const c = getCur();
      if (!c || isCurBusy() || c.messages.length < 2) return;
      const lastUserIdx = c.messages.length - 2;
      const uMsg = c.messages[lastUserIdx];
      if (!uMsg || uMsg.role !== 'user') return;
      const uTxt = typeof (uMsg.display || uMsg.content) === 'string' ? (uMsg.display || uMsg.content) : '';
      editingIdx = lastUserIdx;
      sendMessage(uTxt);
    };
    actions.append(regenBtn);
  }

  const speakBtn = el('button', 'act-btn act-speak');
  speakBtn.title = 'Read aloud';
  speakBtn.innerHTML = `<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8"><polygon points="11 5 6 9 2 9 2 15 6 15 11 19 11 5"/><path d="M15.54 8.46a5 5 0 0 1 0 7.07"/><path d="M19.07 4.93a10 10 0 0 1 0 14.14"/></svg>`;
  speakBtn.onclick = () => {
    if (!('speechSynthesis' in window)) return showToast('Speech unavailable');
    if (speechSynthesis.speaking) { speechSynthesis.cancel(); showToast('Stopped reading'); return; }
    speechSynthesis.speak(new SpeechSynthesisUtterance(stripMdForSpeech(m.content || '')));
  };

  actions.append(speakBtn);
  wrap.append(actions);

  if (isLast && m.confirmPaid) {
    const ev = m.confirmPaid;
    const card = el('div', 'confirm-card');
    card.innerHTML = `<div>⚠️ <b>OpenCode Free 429 limit</b> reached. Paid model <b>${escHtml(short(ev.fallback_model))}</b> ($${escHtml(ev.price_in)}/$${escHtml(ev.price_out)} per 1M) Use it?</div>`;
    const btns = el('div', 'confirm-btns');
    const yes = el('button', 'confirm-yes', 'Yes, Use Paid Model');
    const no = el('button', 'confirm-no', 'Cancel ($0)');
    yes.onclick = () => {
      const promptTxt = ev.prompt || '';
      delete m.confirmPaid;
      selectedModel = ev.fallback_model;
      updateBadges();
      saveAll();
      sendMessage(promptTxt, ev.fallback_model);
    };
    no.onclick = () => { delete m.confirmPaid; m.content = 'Cancelled ($0 spent).'; saveAll(); draw(); };
    btns.append(yes, no);
    card.append(btns);
    wrap.append(card);
  }
  if (isLast && m.finishReason === 'length') {
    const cont = el('button', 'cont-btn', 'Continue generating →');
    cont.onclick = () => sendMessage('Continue exactly from where you stopped.');
    wrap.append(cont);
  }
  if (m.info) {
    wrap.append(el('div', 'disclaimer', `${m.info} · AI can make mistakes.`));
  }
  return wrap;
}

const isNearBottom = () => { const l = $('log'); return !l || (l.scrollHeight - l.scrollTop - l.clientHeight) < 120; };
const scrollDown = (force = false) => { const l = $('log'); if (force || isNearBottom()) l.scrollTop = l.scrollHeight; };
$('log').addEventListener('scroll', () => {
  const fab = $('scrollFab');
  if (fab) fab.classList.toggle('on', !isNearBottom());
});
$('scrollFab').onclick = () => scrollDown(true);

function draw() {
  syncModeLock();
  syncGoButton();
  const log = $('log');
  const app = $('app');
  const cur = getCur();
  if (!cur || !cur.messages.length) {
    app.classList.add('home-glow');
    const wrap = el('div', 'home-wrap');
    wrap.append(el('div', 'home-greet', mode === 'work' ? (cfg.lang === 'bn' ? 'ওয়ার্ক মোড: কী কাজ করবো?' : 'Work mode: What should we build?') : (cfg.lang === 'bn' ? 'আজ কী নিয়ে কাজ করবো?' : 'What would you like to work on today?')));
    const suggestions = mode === 'work' ? [
      ['Inspect /kaggle/working and list project files', 'M3 7v10a2 2 0 0 0 2 2h14a2 2 0 0 0 2-2V9a2 2 0 0 0-2-2h-6l-2-2H5a2 2 0 0 0-2 2z'],
      ['Build & test a Python script with full verification', 'M4 17l6-6-6-6M12 19h8'],
      ['Analyze files and create a complete web app', 'M12 2l2.4 7.2L22 12l-7.6 2.8L12 22l-2.4-7.2L2 12l7.6-2.8z']
    ] : [
      ['Write a complete, production-ready script', 'M4 17l6-6-6-6M12 19h8'],
      ['Explain this math problem step by step', 'M9 9a3 3 0 1 1 5.12 2.12c-.78.78-1.62 1.13-1.62 2.38M12 17h.01'],
      ['Design a clean responsive web app', 'M12 2l2.4 7.2L22 12l-7.6 2.8L12 22l-2.4-7.2L2 12l7.6-2.8z']
    ];
    for (const [txt, path] of suggestions) {
      const b = el('button', 'sugg-btn');
      b.innerHTML = `<span class="sugg-ico"><svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><path d="${path}"/></svg></span><span>${txt}</span>`;
      b.onclick = () => { $('t').value = txt; resizeInput(); $('t').focus(); };
      wrap.append(b);
    }
    log.replaceChildren(wrap);
  } else {
    app.classList.remove('home-glow');
    const frag = document.createDocumentFragment();
    cur.messages.forEach((m, idx) => {
      if (m.role === 'user') {
        const row = el('div', 'u-row');
        const bub = el('div', 'u-bubble');
        if (m.img) { const im = el('img', 'u-img'); im.src = m.img; bub.append(im); }
        const rawTxt = typeof (m.display || m.content) === 'string' ? (m.display || m.content) : '';
        bub.append(document.createTextNode(rawTxt));
        const uacts = el('div', 'u-actions');
        const cpBtn = el('button', 'u-act-btn', 'Copy');
        cpBtn.title = 'Copy prompt';
        cpBtn.onclick = () => {
          navigator.clipboard.writeText(rawTxt).then(() => {
            cpBtn.textContent = 'Copied';
            cpBtn.classList.add('ok');
            setTimeout(() => { cpBtn.textContent = 'Copy'; cpBtn.classList.remove('ok'); }, 1400);
          });
        };
        const edBtn = el('button', 'u-act-btn', 'Edit');
        edBtn.title = 'Edit & resend prompt';
        edBtn.onclick = () => {
          editingIdx = idx;
          $('t').value = rawTxt;
          $('editBanner').classList.add('on');
          resizeInput();
          $('t').focus();
          $('t').setSelectionRange(rawTxt.length, rawTxt.length);
        };
        uacts.append(cpBtn, edBtn);
        row.append(bub, uacts);
        frag.append(row);
      } else {
        frag.append(createAssistantBlock(m, idx === cur.messages.length - 1, cur.id));
      }
    });
    log.replaceChildren(frag);
    scrollDown();
  }
}

function renderChatList() {
  const q = $('q').value.toLowerCase();
  const filtered = chats.filter(c => (!pinnedOnly || c.pinned) && c.title.toLowerCase().includes(q));
  $('chatCount').textContent = filtered.length;
  $('listScope').textContent = pinnedOnly ? 'Pinned' : 'All';
  const list = $('chatList');
  list.replaceChildren();
  for (const c of filtered) {
    const row = el('div', 'chat-row' + (c.id === curId ? ' sel' : ''));
    const title = el('span', 'ctitle', c.title);
    title.onclick = () => {
      curId = c.id;
      editingIdx = null;
      if ($('editBanner')) $('editBanner').classList.remove('on');
      draw();
      closeOverlays();
    };
    const ren = el('button', 'cact', '✎');
    ren.title = 'Rename chat';
    ren.onclick = e => {
      e.stopPropagation();
      const nt = prompt('Rename chat:', c.title);
      if (nt && nt.trim()) {
        c.title = nt.trim().slice(0, 60);
        saveAll();
        renderChatList();
        showToast('Chat renamed');
      }
    };
    const pin = el('button', 'cact' + (c.pinned ? ' pinned' : ''), '📌');
    pin.title = c.pinned ? 'Unpin' : 'Pin';
    pin.onclick = e => { e.stopPropagation(); c.pinned = !c.pinned; saveAll(); renderChatList(); };
    const del = el('button', 'cact', '✕');
    del.title = 'Delete chat';
    del.onclick = e => {
      e.stopPropagation();
      if (activeJobs[c.id] && activeJobs[c.id].aborter) activeJobs[c.id].aborter.abort();
      chats = chats.filter(x => x.id !== c.id);
      if (curId === c.id) {
        curId = null;
        editingIdx = null;
        if ($('editBanner')) $('editBanner').classList.remove('on');
      }
      saveAll(); renderChatList(); draw();
    };
    if (activeJobs[c.id]) row.append(el('span', 'chat-run-dot'));
    row.append(title, ren, pin, del);
    list.append(row);
  }
}

function resizeInput() {
  const t = $('t');
  t.style.height = '42px';
  t.style.height = Math.min(t.scrollHeight, 140) + 'px';
  const v = t.value;
  $('go').classList.toggle('ready', !!(v.trim() || attachments.length));
  const tc = $('tokCounter');
  if (tc) {
    if (v.length >= 20) {
      const approx = Math.ceil(v.length / 4);
      tc.textContent = `${v.length} chars · ~${approx} tok`;
      tc.classList.add('on');
    } else {
      tc.classList.remove('on');
    }
  }
}
$('t').oninput = resizeInput;
$('t').onkeydown = e => {
  if (e.key === 'Enter' && !e.shiftKey && window.innerWidth > 700) {
    e.preventDefault();
    sendMessage();
  }
};

function renderAttachments() {
  const box = $('attachPreview');
  box.replaceChildren();
  if (!attachments.length) { box.classList.remove('on'); resizeInput(); return; }
  box.classList.add('on');
  attachments.forEach((a, idx) => {
    const ch = el('div', 'att-chip');
    if (a.thumb) {
      const im = el('img'); im.src = a.thumb; ch.append(im);
    } else {
      ch.append(el('span', '', a.type.startsWith('video/') ? '🎬' : a.type.startsWith('audio/') ? '🎵' : '📄'));
    }
    ch.append(el('span', '', a.name));
    const rm = el('button', '', '✕');
    rm.onclick = () => { attachments.splice(idx, 1); renderAttachments(); };
    ch.append(rm);
    box.append(ch);
  });
  resizeInput();
}

async function uploadToKaggle(fileList) {
  for (const f of Array.from(fileList)) {
    const b64 = await new Promise((res, rej) => {
      const r = new FileReader();
      r.onload = () => res(r.result);
      r.onerror = rej;
      r.readAsDataURL(f);
    });
    const resp = await fetch('/upload_file', {
      method: 'POST',
      headers: {'Content-Type':'application/json'},
      body: JSON.stringify({name: f.name, data: b64})
    });
    const j = await resp.json();
    if (j.error) { alert('Upload failed: ' + j.error); continue; }
    let textPreview = '';
    if (f.type.startsWith('text/') || /\.(py|js|ts|json|md|csv|html|css|txt|yaml|yml|xml|sh)$/i.test(f.name)) {
      try { textPreview = (await f.text()).slice(0, 40000); } catch(e){}
    }
    attachments.push({
      name: j.name,
      path: j.path,
      fullPath: j.full_path,
      size: j.size,
      type: f.type || 'application/octet-stream',
      thumb: f.type.startsWith('image/') ? b64 : null,
      textPreview
    });
    renderAttachments();
  }
}

$('plusBtn').onclick = () => $('fileInput').click();
$('fileInput').onchange = async e => {
  if (e.target.files && e.target.files.length) await uploadToKaggle(e.target.files);
  e.target.value = '';
};

// Paste images directly from clipboard into chat
$('t').addEventListener('paste', async e => {
  const items = e.clipboardData && e.clipboardData.items ? Array.from(e.clipboardData.items) : [];
  const files = items.filter(it => it.kind === 'file').map(it => it.getAsFile()).filter(Boolean);
  if (files.length) {
    e.preventDefault();
    showToast(`Uploading ${files.length} pasted file(s)...`);
    await uploadToKaggle(files);
    showToast('File attached');
  }
});

// Drag-and-drop files onto the app window
let dragDepth = 0;
window.addEventListener('dragenter', e => {
  if (e.dataTransfer && Array.from(e.dataTransfer.types || []).includes('Files')) {
    e.preventDefault();
    dragDepth++;
    $('dropOverlay').classList.add('on');
  }
});
window.addEventListener('dragover', e => {
  if (e.dataTransfer && Array.from(e.dataTransfer.types || []).includes('Files')) e.preventDefault();
});
window.addEventListener('dragleave', () => {
  dragDepth = Math.max(0, dragDepth - 1);
  if (dragDepth === 0) $('dropOverlay').classList.remove('on');
});
window.addEventListener('drop', async e => {
  e.preventDefault();
  dragDepth = 0;
  $('dropOverlay').classList.remove('on');
  if (e.dataTransfer && e.dataTransfer.files && e.dataTransfer.files.length) {
    showToast(`Uploading ${e.dataTransfer.files.length} file(s)...`);
    await uploadToKaggle(e.dataTransfer.files);
    showToast('Attached to chat');
  }
});

let mediaRec = null;
let recChunks = [];
let activeSpeech = null;
async function startAudioFallback() {
  if (!navigator.mediaDevices || !navigator.mediaDevices.getUserMedia) {
    return alert('Ei browser-e microphone access available na.');
  }
  try {
    const stream = await navigator.mediaDevices.getUserMedia({audio: true});
    recChunks = [];
    mediaRec = new MediaRecorder(stream);
    mediaRec.ondataavailable = ev => { if (ev.data.size > 0) recChunks.push(ev.data); };
    mediaRec.onstop = async () => {
      stream.getTracks().forEach(tr => tr.stop());
      $('micBtn').classList.remove('rec');
      const blob = new Blob(recChunks, {type: mediaRec.mimeType || 'audio/webm'});
      mediaRec = null;
      const oldPh = $('t').placeholder;
      $('t').placeholder = 'Transcribing voice...';
      try {
        const b64 = await new Promise(res => { const r = new FileReader(); r.onload = () => res(r.result); r.readAsDataURL(blob); });
        const tr = await fetch('/transcribe', {
          method: 'POST',
          headers: {'Content-Type':'application/json'},
          body: JSON.stringify({audio: b64, mime: blob.type})
        });
        const tj = await tr.json();
        if (tj.text) {
          $('t').value += ($('t').value ? ' ' : '') + tj.text.trim();
          resizeInput();
        } else if (tj.error) {
          alert((cfg.lang === 'bn' ? 'ভয়েস ট্রান্সক্রাইব হয়নি: ' : 'Voice transcription failed: ') + tj.error);
        }
      } catch(e) {
        alert('Voice error: ' + e.message);
      } finally {
        $('t').placeholder = oldPh;
      }
    };
    mediaRec.start();
    $('micBtn').classList.add('rec');
  } catch(err) {
    alert((cfg.lang === 'bn' ? 'মাইক্রোফোন অনুমতি দেওয়া হয়নি বা পাওয়া যায়নি: ' : 'Microphone permission denied or unavailable: ') + err.message);
  }
}

$('micBtn').onclick = () => {
  if (mediaRec && mediaRec.state === 'recording') { mediaRec.stop(); return; }
  if (activeSpeech) { activeSpeech.stop(); activeSpeech = null; $('micBtn').classList.remove('rec'); return; }
  const SR = window.SpeechRecognition || window.webkitSpeechRecognition;
  if (SR) {
    try {
      const rec = new SR();
      rec.lang = (cfg.lang === 'bn' ? 'bn-BD' : 'en-US');
      rec.interimResults = false;
      activeSpeech = rec;
      $('micBtn').classList.add('rec');
      rec.onresult = ev => {
        $('t').value += ($('t').value ? ' ' : '') + ev.results[0][0].transcript;
        resizeInput();
      };
      rec.onerror = ev => {
        activeSpeech = null;
        $('micBtn').classList.remove('rec');
        if (ev.error !== 'aborted') startAudioFallback();
      };
      rec.onend = () => { activeSpeech = null; $('micBtn').classList.remove('rec'); };
      rec.start();
      return;
    } catch(e) {
      activeSpeech = null;
      $('micBtn').classList.remove('rec');
    }
  }
  startAudioFallback();
};

function syncModeLock() {
  const cur = getCur();
  const locked = !!(cur && cur.messages && cur.messages.length > 0);
  if (locked && cur.mode) mode = cur.mode;
  if (locked && cur.engine) workEngine = cur.engine;
  document.querySelectorAll('.mode-pill').forEach(b => {
    const isThis = b.dataset.mode === mode;
    b.classList.toggle('active', isThis);
    b.classList.toggle('hidden', locked && !isThis);
    b.classList.toggle('locked', locked && isThis);
  });
  const ep = $('enginePills');
  ep.classList.toggle('on', mode === 'work');
  document.querySelectorAll('.eng-pill').forEach(b => {
    const isThis = b.dataset.eng === workEngine;
    b.classList.toggle('active', isThis);
    b.classList.toggle('hidden', locked && !isThis);
  });
  const engLabel = workEngine === 'freebuff' ? 'Freebuff' : workEngine === 'opencode' ? 'OpenCode CLI' : workEngine === 'claude' ? 'Claude Code CLI' : workEngine === 'kilo' ? 'Kilo Code CLI' : 'Native Agent';
  $('t').placeholder = mode === 'work' ? (cfg.lang === 'bn' ? `একটি টাস্ক দিন (${engLabel})...` : `Give a task (${engLabel})...`) : (cfg.lang === 'bn' ? 'পরবর্তী কী?' : "What's next?");
}

document.querySelectorAll('.eng-pill').forEach(b => {
  b.onclick = () => {
    const cur = getCur();
    if (cur && cur.messages && cur.messages.length > 0) return;
    workEngine = b.dataset.eng;
    if (workEngine === 'kilo' && !String(selectedModel || '').startsWith('kilo/')) {
      const km = modelList.find(x => String(x.id).startsWith('kilo/'));
      if (km) { selectedModel = km.id; updateBadges(); saveAll(); }
    }
    ensureClaudeCompatible();
    syncModeLock();
  };
});

document.querySelectorAll('.mode-pill').forEach(b => {
  b.onclick = () => {
    const cur = getCur();
    if (cur && cur.messages && cur.messages.length > 0) return;
    mode = b.dataset.mode;
    ensureClaudeCompatible();
    syncModeLock();
    if (!cur) draw();
  };
});

function syncGoButton() {
  const running = isCurBusy();
  $('go').classList.toggle('stop', running);
  if (running) {
    $('goIcon').innerHTML = '<rect x="6" y="6" width="12" height="12" rx="2" fill="currentColor" stroke="none"/>';
  } else {
    $('goIcon').innerHTML = '<line x1="12" y1="19" x2="12" y2="5"/><polyline points="5 12 12 5 19 12"/>';
  }
}

function updateLiveAssistantDom(chatId, assistantMsg) {
  if (curId !== chatId) return;
  const block = document.querySelector(`[data-live-cid="${chatId}"]`);
  if (!block) return;
  const st = activeJobs[chatId];
  if (st) {
    const ss = block.querySelector('.live-status-txt');
    if (ss && st.status) ss.textContent = st.status;
  }
  const cd = block.querySelector('.a-content');
  if (cd) cd.replaceChildren(renderMarkdown(assistantMsg.content));
  scrollDown();
}

async function sendMessage(overrideText, forceModel) {
  if (isCurBusy() && !overrideText) {
    const st = activeJobs[curId];
    if (st && st.aborter) st.aborter.abort();
    return;
  }
  const rawText = (overrideText != null ? overrideText : $('t').value).trim();
  if (!rawText && !attachments.length) return;
  if (overrideText == null && !attachments.length && rawText.startsWith('/')) {
    const cmd = rawText.toLowerCase();
    if (cmd === '/new') { $('t').value = ''; resizeInput(); return startNewChat(); }
    if (cmd === '/export') { $('t').value = ''; resizeInput(); return exportCurrentChatMd(); }
    if (cmd === '/freebuff') { $('t').value = ''; resizeInput(); return openFreebuffModal(); }
    if (cmd === '/templates') {
      $('t').value = ''; resizeInput();
      const sm = $('slashMenu');
      sm.replaceChildren();
      for (const tp of PROMPT_TEMPLATES) {
        const b = el('button', 'sl-item');
        b.type = 'button';
        b.innerHTML = `<span class="sl-cmd">${escHtml(tp.name)}</span><span class="sl-desc">${escHtml(tp.prompt.slice(0, 52))}...</span>`;
        b.onclick = () => { sm.classList.remove('on'); $('t').value = tp.prompt; resizeInput(); $('t').focus(); };
        sm.append(b);
      }
      sm.classList.add('on');
      return;
    }
    if (cmd === '/skill' || cmd === '/skills') { $('t').value = ''; resizeInput(); return openSkillModal(); }
    if (cmd.startsWith('/remember ')) {
      const fact = rawText.slice(10).trim();
      if (fact) {
        memoryItems.push({id: 'm_' + Date.now(), text: fact.slice(0, 220), enabled: true, ts: Date.now()});
        saveAll();
        showToast('Saved to memory');
      }
      $('t').value = ''; resizeInput();
      return;
    }
    if (cmd === '/files') { $('t').value = ''; resizeInput(); openOverlay('filesModal'); return renderFilesModal(); }
    if (cmd === '/settings') { $('t').value = ''; resizeInput(); return openSettings(); }
    if (cmd === '/work' || cmd === '/chat') {
      const curCheck = getCur();
      if (!curCheck || !curCheck.messages.length) {
        mode = cmd.slice(1);
        ensureClaudeCompatible();
        syncModeLock();
        draw();
        showToast('Switched to ' + mode.toUpperCase() + ' mode');
      } else {
        showToast('Start a new chat to switch mode');
      }
      $('t').value = ''; resizeInput();
      return;
    }
  }
  const usedModel = forceModel || resolveModel();
  if (!usedModel) return;

  let cur = getCur();
  if (!cur) {
    cur = {id: Date.now() + Math.floor(Math.random()*999), mode, engine: workEngine, title: (rawText || attachments[0].name).slice(0, 42), pinned: false, messages: []};
    chats.unshift(cur);
    curId = cur.id;
  }
  const targetId = cur.id;
  const targetMode = cur.mode || mode;
  const targetEngine = cur.engine || workEngine;
  cur.mode = targetMode;
  cur.engine = targetEngine;

  let userContent = rawText;
  let apiContent = rawText;
  let imgData = null;
  if (attachments.length) {
    const parts = [];
    const fileNotes = [];
    const labels = [];
    for (const a of attachments) {
      labels.push(`[${a.name}]`);
      fileNotes.push(`Uploaded file saved in Kaggle storage: ${a.fullPath} (size: ${a.size} bytes, type: ${a.type})`);
      if (a.thumb) {
        if (!imgData) imgData = a.thumb;
        parts.push({type:'image_url', image_url:{url: a.thumb}});
      } else if (a.textPreview) {
        fileNotes.push(`Content preview of ${a.name}:\n\`\`\`\n${a.textPreview}\n\`\`\``);
      }
    }
    userContent = (rawText ? rawText + '\n\n' : '') + labels.join(' ');
    const fullText = (rawText ? rawText + '\n\n' : '') + fileNotes.join('\n');
    if (parts.length) {
      parts.unshift({type:'text', text: fullText});
      apiContent = parts;
    } else {
      apiContent = fullText;
    }
    attachments = [];
    renderAttachments();
  }

  let wasEdited = false;
  if (editingIdx != null && overrideText == null && cur && editingIdx >= 0 && editingIdx < cur.messages.length) {
    cur.messages = cur.messages.slice(0, editingIdx);
    wasEdited = true;
  }
  editingIdx = null;
  if ($('editBanner')) $('editBanner').classList.remove('on');
  cur.messages.push({role:'user', content: apiContent, display: userContent, img: imgData});
  if (overrideText == null) { $('t').value = ''; resizeInput(); }
  const assistantMsg = {role:'assistant', content:'', think:'', steps:[], files:[], thinkingDone:false, finishReason:'', info:''};
  cur.messages.push(assistantMsg);

  const apiMessages = [];
  if (cfg.system && cfg.system.trim()) apiMessages.push({role:'system', content: cfg.system.trim()});
  for (const m of cur.messages.slice(0, -1)) {
    if (m.role === 'assistant' && (!m.content || !String(m.content).trim())) continue;
    apiMessages.push({role: m.role, content: m.content == null ? '' : m.content});
  }

  const jobState = {
    jobId: null,
    aborter: new AbortController(),
    status: targetMode === 'work' ? 'Working...' : 'Thinking...',
    startTs: performance.now(),
    lastRender: 0
  };
  activeJobs[targetId] = jobState;
  renderChatList();
  draw();
  syncGoButton();

  try {
    const startRes = await fetch('/chat_start', {
      method: 'POST',
      signal: jobState.aborter.signal,
      headers: {'Content-Type':'application/json'},
      body: JSON.stringify({
        model: usedModel,
        chat_id: String(targetId),
        fresh: !!wasEdited,
        mode: targetMode,
        engine: targetEngine,
        effort: cfg.effort || 'auto',
        temperature: cfg.temp,
        active_skills: activeSkills.map(s => s.id), active_skill: activeSkills.map(s => s.id).join(','),
        messages: apiMessages
      })
    });
    if (!startRes.ok) throw new Error('HTTP ' + startRes.status);
    const startJson = await startRes.json();
    if (startJson.error) throw new Error(startJson.error);
    jobState.jobId = startJson.job_id;

    let offset = 0;
    let netFails = 0;
    while (true) {
      if (jobState.aborter.signal.aborted) {
        fetch('/chat_stop', {method:'POST', headers:{'Content-Type':'application/json'}, body:JSON.stringify({job_id: jobState.jobId})}).catch(()=>{});
        throw new DOMException('Aborted', 'AbortError');
      }
      let pdata = null;
      try {
        const pr = await fetch(`/chat_poll?id=${encodeURIComponent(jobState.jobId)}&offset=${offset}`, {signal: jobState.aborter.signal});
        if (!pr.ok) throw new Error('HTTP ' + pr.status);
        pdata = await pr.json();
        netFails = 0;
      } catch (pe) {
        if (pe.name === 'AbortError') throw pe;
        netFails++;
        if (netFails > 25) throw new Error('Connection lost after retries (' + pe.message + ')');
        await new Promise(r => setTimeout(r, Math.min(800 * netFails, 3000)));
        continue;
      }
      const events = pdata.events || [];
      offset = pdata.next != null ? pdata.next : (offset + events.length);
      let needLiveRedraw = false;
      for (const ev of events) {
        if (ev.type === 'status') {
          jobState.status = ev.text;
          if (curId === targetId) {
            const ss = document.querySelector(`[data-live-cid="${targetId}"] .live-status-txt`);
            if (ss) ss.textContent = ev.text;
          }
        } else if (ev.type === 'think') {
          assistantMsg.think += ev.text;
          needLiveRedraw = true;
        } else if (ev.type === 'tool') {
          const isTerm = ev.kind === 'term' || ev.label.startsWith('⚡ run_bash') || ev.label.startsWith('opencode ') || ev.label.startsWith('claude ');
          assistantMsg.steps.push({label: ev.label, output: ev.output, kind: isTerm ? 'term' : 'step'});
          needLiveRedraw = true;
        } else if (ev.type === 'file') {
          if (!assistantMsg.files.some(f => f.path === ev.path)) {
            assistantMsg.files.push({path: ev.path, name: ev.name});
            needLiveRedraw = true;
          }
        } else if (ev.type === 'token') {
          assistantMsg.content += ev.text;
          const now = performance.now();
          if (now - jobState.lastRender > 75) {
            updateLiveAssistantDom(targetId, assistantMsg);
            jobState.lastRender = now;
          }
        } else if (ev.type === 'done') {
          assistantMsg.thinkingDone = true;
          assistantMsg.finishReason = ev.finish_reason || '';
          const costTxt = ev.cost === 0 ? 'FREE' : '$' + Number(ev.cost).toFixed(4);
          const actualM = ev.actual_model || usedModel;
          assistantMsg.info = `${short(actualM)} · ${costTxt} · ${fmtTok(ev.in_tok)} in / ${fmtTok(ev.out_tok)} out · ${ev.secs}s`;
          if (ev.usage) usage = ev.usage;
        } else if (ev.type === 'confirm_paid') {
          ev.prompt = rawText;
          assistantMsg.confirmPaid = ev;
          needLiveRedraw = true;
        } else if (ev.type === 'error') {
          throw new Error(ev.error);
        }
      }
      if (needLiveRedraw && curId === targetId) draw();
      if (pdata.done) break;
      await new Promise(r => setTimeout(r, 220));
    }
  } catch (e) {
    if (e.name === 'AbortError') {
      assistantMsg.info = `${short(usedModel)} · Stopped`;
    } else {
      assistantMsg.content = (assistantMsg.content ? assistantMsg.content + '\n\n' : '') + '**Error:** ' + e.message;
    }
  } finally {
    assistantMsg.thinkingDone = true;
    delete activeJobs[targetId];
    saveAll();
    updateBadges();
    renderChatList();
    if (curId === targetId) {
      draw();
      syncGoButton();
      resizeInput();
    }
  }
}

$('go').onclick = () => sendMessage();
$('menuBtn').onclick = () => { renderChatList(); openOverlay('side'); };
$('sideCloseBtn').onclick = closeOverlays;
$('sideSearchBtn').onclick = () => { $('sideSearchWrap').classList.toggle('on'); $('q').focus(); };
$('q').oninput = renderChatList;
$('navPinFilter').onclick = () => { pinnedOnly = !pinnedOnly; $('pinFilterTxt').textContent = pinnedOnly ? 'Show All Chats' : 'Pinned Chats'; renderChatList(); };

if ($('editCancelBtn')) $('editCancelBtn').onclick = () => { editingIdx = null; $('editBanner').classList.remove('on'); $('t').value = ''; resizeInput(); };
const startNewChat = () => { curId = null; editingIdx = null; if ($('editBanner')) $('editBanner').classList.remove('on'); draw(); renderChatList(); closeOverlays(); $('t').focus(); };
function downloadBlob(filename, content, mime) {
  const blob = new Blob([content], {type: mime});
  const a = document.createElement('a');
  a.href = URL.createObjectURL(blob);
  a.download = filename;
  document.body.appendChild(a);
  a.click();
  setTimeout(() => { URL.revokeObjectURL(a.href); a.remove(); }, 500);
}
function exportCurrentChatMd() {
  const cur = getCur();
  if (!cur || !cur.messages.length) return showToast('No messages to export');
  const lines = [`# ${cur.title}`, ``, `- Mode: ${cur.mode || mode}`, `- Exported: ${new Date().toISOString()}`, ``];
  for (const m of cur.messages) {
    lines.push(`## ${m.role === 'user' ? 'User' : 'Assistant'}`, ``);
    if (m.think) lines.push(`<details><summary>Thinking</summary>

${m.think}

</details>`, ``);
    lines.push(typeof (m.display || m.content) === 'string' ? (m.display || m.content) : '', ``);
    if (m.info) lines.push(`*${m.info}*`, ``);
  }
  const safe = (cur.title || 'chat').replace(/[^A-Za-z0-9_-]+/g, '_').slice(0, 40) || 'chat';
  downloadBlob(`${safe}.md`, lines.join('\n'), 'text/markdown;charset=utf-8');
  showToast('Exported as Markdown');
}
$('exportBtn').onclick = exportCurrentChatMd;
$('backupAllBtn').onclick = () => {
  downloadBlob(`adda_chats_backup_${new Date().toISOString().slice(0,10)}.json`, JSON.stringify({chats, selectedModel, cfg}, null, 2), 'application/json');
  showToast('Backup downloaded');
};
$('clearChatsBtn').onclick = () => {
  const unpinned = chats.filter(c => !c.pinned);
  if (!unpinned.length) return showToast('No unpinned chats');
  if (!confirm(`Delete ${unpinned.length} unpinned chat(s)? Pinned chats will stay.`)) return;
  chats = chats.filter(c => c.pinned);
  if (!chats.some(c => c.id === curId)) {
    curId = null;
    editingIdx = null;
    if ($('editBanner')) $('editBanner').classList.remove('on');
  }
  saveAll();
  renderChatList();
  draw();
  showToast(`Cleared ${unpinned.length} chat(s)`);
};
$('newBtn').onclick = startNewChat;
$('navNew').onclick = startNewChat;
$('footNewChat').onclick = startNewChat;

function renderQuotaBox() {
  const dUsed = (usage.dailySpent || 0) + (cfg.dailyOffset || 0);
  const mUsed = (usage.monthlySpent || 0) + (cfg.monthlyOffset || 0);
  const dQ = cfg.dailyQuota || 10;
  const mQ = cfg.monthlyQuota || 100;
  const dLeft = Math.max(dQ - dUsed, 0);
  const mLeft = Math.max(mQ - mUsed, 0);
  const pct = Math.min((dUsed / dQ) * 100, 100);
  const barColor = pct < 60 ? '#3ddc97' : pct < 85 ? '#fbbc04' : '#f28b82';

  const now = new Date();
  const nxt = new Date(Date.UTC(now.getUTCFullYear(), now.getUTCMonth(), now.getUTCDate(), cfg.resetUtcHour || 0, 0, 0));
  if (nxt <= now) nxt.setUTCDate(nxt.getUTCDate() + 1);
  const mins = Math.floor((nxt - now) / 60000);
  const h = Math.floor(mins / 60), mi = mins % 60;

  let rows = '';
  for (const [mid, v] of Object.entries(usage.byModel || {})) {
    rows += `<tr><td>${escHtml(short(mid))}</td><td>${fmtTok(v.in)}</td><td>${fmtTok(v.out)}</td><td>$${Number(v.cost||0).toFixed(4)}</td></tr>`;
  }
  if (!rows) rows = '<tr><td colspan="4" style="color:#777">No usage recorded yet</td></tr>';

  $('quotaBox').innerHTML = `
    <div class="q-row"><b>Daily Used: $${dUsed.toFixed(3)} / $${dQ.toFixed(2)}</b><span style="color:${barColor}">Left: $${dLeft.toFixed(2)}</span></div>
    <div class="q-bar"><div class="q-fill" style="width:${pct.toFixed(1)}%;background:${barColor}"></div></div>
    <div class="q-row" style="color:var(--muted)"><span>Monthly: $${mUsed.toFixed(2)} / $${mQ.toFixed(0)}</span><span>Left: $${mLeft.toFixed(2)}</span></div>
    <div style="font-size:12px;color:var(--muted);margin-top:4px">Resets in ${h}h ${mi}m</div>
    <table class="q-tbl"><tr><th>Model</th><th>In</th><th>Out</th><th>Cost</th></tr>${rows}</table>
  `;
}

function updateActiveSkillBar() {
  const bar = $('activeSkillBar');
  const btn = $('skillBtn');
  const cnt = $('skillSelCount');
  const applyB = $('applySkillsBtn');
  if (!bar) return;
  bar.replaceChildren();
  if (cnt) cnt.textContent = activeSkills.length ? '(' + activeSkills.length + ' selected)' : '';
  if (applyB) applyB.textContent = activeSkills.length ? 'Use ' + activeSkills.length + ' Skill' + (activeSkills.length > 1 ? 's' : '') : 'Done';
  if (activeSkills.length) {
    for (const s of activeSkills) {
      const chip = el('span', 'sk-chip');
      const nm = el('span', 'sk-chip-n', s.name);
      const x = el('button', 'sk-chip-x', '✕');
      x.type = 'button';
      x.title = 'Remove ' + s.name;
      x.onclick = () => {
        activeSkills = activeSkills.filter(a => a.id !== s.id);
        updateActiveSkillBar();
        if ($('skillModal') && $('skillModal').classList.contains('open')) renderSkillList();
      };
      chip.append(nm, x);
      bar.append(chip);
    }
    if (activeSkills.length > 1) {
      const clr = el('button', 'sk-clear', 'Clear all');
      clr.type = 'button';
      clr.onclick = () => { activeSkills = []; updateActiveSkillBar(); if ($('skillModal').classList.contains('open')) renderSkillList(); };
      bar.append(clr);
    }
    bar.classList.add('on');
    if (btn) {
      btn.classList.add('on');
      const sp = btn.querySelector('span');
      if (sp) sp.textContent = 'Skill · ' + activeSkills.length;
    }
  } else {
    bar.classList.remove('on');
    if (btn) {
      btn.classList.remove('on');
      const sp = btn.querySelector('span');
      if (sp) sp.textContent = 'Skill';
    }
  }
}
if ($('clearAllSkillsBtn')) $('clearAllSkillsBtn').onclick = () => { activeSkills = []; updateActiveSkillBar(); renderSkillList(); };
if ($('applySkillsBtn')) $('applySkillsBtn').onclick = () => {
  closeOverlays();
  if (activeSkills.length) showToast(activeSkills.length + ' skill(s) active');
  $('t').focus();
};

function renderSkillList() {
  const box = $('skillList');
  if (!box) return;
  const q = ($('skillSearch') ? $('skillSearch').value : '').trim().toLowerCase();
  const filtered = skillsList.filter(s => !q || s.name.toLowerCase().includes(q) || (s.description || '').toLowerCase().includes(q));
  box.replaceChildren();
  if (!filtered.length) {
    box.innerHTML = '<div style="color:var(--muted);font-size:13px;padding:12px 4px">No matching skills found.</div>';
    return;
  }
  for (const s of filtered) {
    const isSel = activeSkills.some(a => a.id === s.id);
    const b = el('button', 'sk-row' + (isSel ? ' active' : ''));
    b.type = 'button';
    b.innerHTML = `<div style="min-width:0;flex:1"><div class="sk-row-name">${escHtml(s.name)}</div><div class="sk-row-desc">${escHtml(s.description || 'Skill instructions')}</div></div><span class="sk-check">✓</span>`;
    b.onclick = () => {
      if (isSel) {
        activeSkills = activeSkills.filter(a => a.id !== s.id);
      } else {
        activeSkills = activeSkills.concat([s]);
      }
      updateActiveSkillBar();
      renderSkillList();
    };
    box.append(b);
  }
}

async function openSkillModal() {
  openOverlay('skillModal');
  try {
    const r = await fetch('/skills');
    skillsList = await r.json();
  } catch (e) {}
  renderSkillList();
  if ($('skillSearch')) $('skillSearch').focus();
}
let fbPollTimer = null;
let fbTermOffset = 0;
async function refreshFreebuffStatus() {
  try {
    const r = await fetch('/freebuff_status');
    const st = await r.json();
    const badge = $('fbBadge');
    if (badge) {
      if (!st.installed) { badge.textContent = 'Not installed'; badge.className = 'tool-badge no'; }
      else if (st.logged_in) { badge.textContent = 'Logged in'; badge.className = 'tool-badge ok'; }
      else { badge.textContent = 'Login needed'; badge.className = 'tool-badge no'; }
    }
    if ($('fbLoginCard')) $('fbLoginCard').style.display = st.logged_in ? 'none' : 'flex';
    const lnk = $('fbLoginLink');
    if (lnk) {
      if (st.login_url) { lnk.href = st.login_url; lnk.style.display = 'inline-block'; }
      else { lnk.style.display = 'none'; }
    }
    if ($('fbLoginNote')) {
      $('fbLoginNote').textContent = st.login_error ? st.login_error : (st.login_running ? 'Waiting for login...' : (st.logged_in ? 'Ready' : ''));
    }
    if (st.term_running) {
      const pr = await fetch('/freebuff_term_poll?offset=' + fbTermOffset);
      const pd = await pr.json();
      if (pd && pd.text) {
        const out = $('fbTermOut');
        if (fbTermOffset === 0) out.textContent = '';
        out.textContent += pd.text;
        fbTermOffset = pd.next || (fbTermOffset + pd.text.length);
        out.scrollTop = out.scrollHeight;
      }
    }
  } catch (e) {}
}
function openFreebuffModal() {
  openOverlay('freebuffModal');
  refreshFreebuffStatus();
  clearInterval(fbPollTimer);
  fbPollTimer = setInterval(() => {
    if (!$('freebuffModal').classList.contains('open')) { clearInterval(fbPollTimer); return; }
    refreshFreebuffStatus();
  }, 1200);
}
if ($('fbBtn')) $('fbBtn').onclick = openFreebuffModal;
if ($('closeFbModal')) $('closeFbModal').onclick = () => { clearInterval(fbPollTimer); closeOverlays(); };
if ($('fbLoginBtn')) $('fbLoginBtn').onclick = async () => {
  $('fbLoginNote').textContent = 'Starting login...';
  await fetch('/freebuff_login', {method:'POST'});
  setTimeout(refreshFreebuffStatus, 600);
};
if ($('fbStartBtn')) $('fbStartBtn').onclick = async () => {
  fbTermOffset = 0;
  $('fbTermOut').textContent = 'Starting Freebuff TUI...\n';
  const r = await fetch('/freebuff_term_start', {method:'POST'});
  const d = await r.json();
  if (!d.ok && d.error) $('fbTermOut').textContent = 'Error: ' + d.error;
  refreshFreebuffStatus();
};
async function sendFbInput() {
  const inp = $('fbInp');
  const txt = inp.value;
  inp.value = '';
  await fetch('/freebuff_term_send', {method:'POST', headers:{'Content-Type':'application/json'}, body:JSON.stringify({text: txt + '\r'})});
  setTimeout(refreshFreebuffStatus, 300);
}
if ($('fbSendBtn')) $('fbSendBtn').onclick = sendFbInput;
$('fbInp').onkeydown = e => { if (e.key === 'Enter') { e.preventDefault(); sendFbInput(); } };
if ($('fbCtrlCBtn')) $('fbCtrlCBtn').onclick = () => fetch('/freebuff_term_send', {method:'POST', headers:{'Content-Type':'application/json'}, body:JSON.stringify({text: '\x03'})});
if ($('fbStopBtn')) $('fbStopBtn').onclick = async () => {
  await fetch('/freebuff_term_stop', {method:'POST'});
  showToast('Freebuff stopped');
  refreshFreebuffStatus();
};
$('skillBtn').onclick = openSkillModal;
$('closeSkillModal').onclick = closeOverlays;
$('skillSearch').oninput = renderSkillList;
$('openSkillFromSettings').onclick = () => openSkillModal();

function renderMemoryList() {
  const box = $('memList');
  if (!box) return;
  box.replaceChildren();
  if (!memoryItems.length) {
    box.innerHTML = '<div style="color:var(--muted);font-size:12.5px;padding:8px 2px">No saved memory yet.</div>';
    return;
  }
  memoryItems.forEach((it, idx) => {
    const row = el('div', 'mem-item' + (it.enabled === false ? ' off' : ''));
    const chk = document.createElement('input');
    chk.type = 'checkbox';
    chk.className = 'mem-chk';
    chk.checked = it.enabled !== false;
    chk.onchange = () => { it.enabled = chk.checked; saveAll(); renderMemoryList(); };
    const txt = el('div', 'mem-txt', it.text);
    const del = el('button', 'mem-del', '✕');
    del.type = 'button';
    del.onclick = () => { memoryItems.splice(idx, 1); saveAll(); renderMemoryList(); };
    row.append(chk, txt, del);
    box.append(row);
  });
}
$('memAddBtn').onclick = () => {
  const v = $('memNewInp').value.trim();
  if (!v) return;
  memoryItems.push({id: 'm_' + Date.now(), text: v.slice(0, 220), enabled: true, ts: Date.now()});
  $('memNewInp').value = '';
  saveAll();
  renderMemoryList();
  showToast('Memory saved');
};
$('memNewInp').onkeydown = e => { if (e.key === 'Enter') { e.preventDefault(); $('memAddBtn').click(); } };

async function renderToolsStatus() {
  const grid = $('toolsGrid');
  if (!grid) return;
  grid.innerHTML = '<div style="color:var(--muted);font-size:12.5px">Checking...</div>';
  try {
    const r = await fetch('/tools_status');
    const st = await r.json();
    const fbOk = st.freebuff && st.freebuff.installed;
    const items = [
      ['Claude Code CLI', st.claude_cli],
      ['OpenCode CLI', st.opencode_cli],
      ['Freebuff CLI', fbOk],
      ['Node.js', st.node],
      ['FFmpeg', st.ffmpeg],
      ['Blender 3D', st.blender],
      ['Remotion', st.remotion],
      ['Playwright', st.playwright],
    ];
    grid.replaceChildren();
    for (const [label, ok] of items) {
      const card = el('div', 'tool-card');
      card.innerHTML = `<span class="tool-name">${escHtml(label)}</span><span class="tool-badge ${ok ? 'ok' : 'no'}">${ok ? 'Ready' : 'Missing'}</span>`;
      grid.append(card);
    }
    if (st.gpu && st.gpu.available) {
      const gCard = el('div', 'tool-card');
      gCard.style.gridColumn = '1 / -1';
      const vGb = (st.gpu.total_vram_mb / 1024).toFixed(1);
      gCard.innerHTML = `<span class="tool-name">${escHtml(st.gpu.count)}× ${escHtml(st.gpu.name)} (${vGb} GB) · ${escHtml(st.gpu.model || 'none')}</span><span class="tool-badge ${st.gpu.ready ? 'ok' : 'no'}">${st.gpu.ready ? 'Loaded' : 'Offline'}</span>`;
      grid.prepend(gCard);
    }
    if ($('toolsSkillsNote')) $('toolsSkillsNote').textContent = `${st.skills_count || 0} skills installed in ~/.claude/skills`;
  } catch (e) {
    grid.innerHTML = '<div style="color:var(--red);font-size:12.5px">Status check failed.</div>';
  }
}

document.querySelectorAll('.set-tab').forEach(b => {
  b.onclick = () => {
    const tab = b.dataset.stab;
    document.querySelectorAll('.set-tab').forEach(x => x.classList.toggle('active', x === b));
    document.querySelectorAll('.set-pane').forEach(p => p.classList.toggle('active', p.id === 'spane-' + tab));
    if (tab === 'usage') renderQuotaBox();
    if (tab === 'memory') renderMemoryList();
    if (tab === 'tools') renderToolsStatus();
  };
});

function openSettings() {
  renderQuotaBox();
  renderMemoryList();
  const resolved = resolveModel();
  const m = modelList.find(x => x.id === resolved);
  if (m) {
    const p = m.profile;
    const tInfo = p.supports_temp ? `Temp ${p.temp_min}–${p.temp_max} (auto=${p.temp_default})` : 'Temp disabled (reasoning model)';
    $('modelProfPill').textContent = `${short(m.id)}: Max ${Math.round(p.max_output/1024)}K/call (Auto-Continue ON) · ${tInfo}`;
  }
  if ($('uidBadge')) $('uidBadge').innerHTML = `<span class="sync-dot"></span>ID: ${escHtml(currentUserId || 'local')} · rev #${stateRev}`;
  const dUsed = (usage.dailySpent || 0) + (cfg.dailyOffset || 0);
  const mUsed = (usage.monthlySpent || 0) + (cfg.monthlyOffset || 0);
  $('syncDaily').value = dUsed.toFixed(2);
  $('syncMonthly').value = mUsed.toFixed(2);
  $('dailyQuotaInp').value = cfg.dailyQuota;
  $('monthlyQuotaInp').value = cfg.monthlyQuota;
  $('tempInp').value = cfg.temp != null ? cfg.temp : 'auto';
  $('ocKeyInp').value = cfg.opencodeKey || 'public';
  $('sysInp').value = cfg.system || '';
  openOverlay('settingsModal');
}
$('hdrSettingsBtn').onclick = openSettings;
$('navSettings').onclick = openSettings;
$('footSettings').onclick = openSettings;
$('footUsageBadge').onclick = openSettings;
$('closeSettings').onclick = closeOverlays;
$('saveSettings').onclick = () => {
  const newD = parseFloat($('syncDaily').value);
  const newM = parseFloat($('syncMonthly').value);
  if (!isNaN(newD)) cfg.dailyOffset = newD - (usage.dailySpent || 0);
  if (!isNaN(newM)) cfg.monthlyOffset = newM - (usage.monthlySpent || 0);
  cfg.dailyQuota = parseFloat($('dailyQuotaInp').value) || 10;
  cfg.monthlyQuota = parseFloat($('monthlyQuotaInp').value) || 100;
  const tv = $('tempInp').value.trim().toLowerCase();
  cfg.temp = (tv === '' || tv === 'auto') ? 'auto' : (isNaN(parseFloat(tv)) ? 'auto' : parseFloat(tv));
  cfg.opencodeKey = $('ocKeyInp').value.trim() || 'public';
  cfg.system = $('sysInp').value;
  saveAll();
  updateBadges();
  closeOverlays();
};

let cachedFilesData = null;
function fmtSize(bytes) {
  if (bytes >= 1048576) return (bytes / 1048576).toFixed(2) + ' MB';
  if (bytes >= 1024) return (bytes / 1024).toFixed(1) + ' KB';
  return bytes + ' B';
}
let activeFileCat = 'all';
function fileTypeTag(name) {
  const n = (name || '').toLowerCase();
  if (/\.(png|jpe?g|webp|gif|bmp|svg)$/.test(n)) return ['IMG', 'img', 'media'];
  if (/\.(mp4|webm|mov|mkv|avi)$/.test(n)) return ['VID', 'vid', 'media'];
  if (/\.(mp3|wav|ogg|m4a|flac)$/.test(n)) return ['AUD', 'aud', 'media'];
  if (/\.(blend|glb|gltf|obj|fbx|stl)$/.test(n)) return ['3D', 'm3d', 'media'];
  if (/\.(py|js|ts|tsx|jsx|html|css|json|sh|sql|yaml|yml|toml)$/.test(n)) return ['CODE', 'code', 'code'];
  if (/\.(pdf|md|txt|csv|docx?|xlsx?|pptx?)$/.test(n)) return ['DOC', 'doc', 'doc'];
  if (/\.(zip|tar|gz|7z)$/.test(n)) return ['ZIP', '', 'other'];
  return ['FILE', '', 'other'];
}
function fmtRelTime(ts) {
  if (!ts) return '';
  const diff = Math.max(0, Math.floor(Date.now() / 1000 - ts));
  if (diff < 60) return 'just now';
  if (diff < 3600) return Math.floor(diff / 60) + 'm ago';
  if (diff < 86400) return Math.floor(diff / 3600) + 'h ago';
  const d = new Date(ts * 1000);
  return d.toLocaleDateString();
}
function openFilePreview(it) {
  const url = '/workspace_file?path=' + encodeURIComponent(it.rel);
  $('previewTitle').textContent = it.name;
  $('previewDl').href = url + '&dl=1';
  $('previewDl').download = it.name;
  const body = $('previewBody');
  const [tag] = fileTypeTag(it.name);
  if (tag === 'IMG') {
    body.innerHTML = `<img src="${url}" alt="${escHtml(it.name)}">`;
    openOverlay('previewModal');
  } else if (tag === 'VID') {
    body.innerHTML = `<video src="${url}" controls playsinline></video>`;
    openOverlay('previewModal');
  } else if (tag === 'AUD') {
    body.innerHTML = `<audio src="${url}" controls></audio>`;
    openOverlay('previewModal');
  } else {
    body.innerHTML = '<div style="color:var(--muted);font-size:12.5px">Loading preview...</div>';
    openOverlay('previewModal');
    fetch(url).then(r => r.text()).then(txt => {
      const pre = el('pre', '', txt.slice(0, 60000));
      body.replaceChildren(pre);
    }).catch(() => { body.innerHTML = '<div style="color:var(--red)">Preview failed.</div>'; });
  }
}
$('closePreview').onclick = () => {
  const body = $('previewBody');
  if (body) body.querySelectorAll('video,audio').forEach(m => { try { m.pause(); } catch(e){} });
  $('previewModal').classList.remove('open');
  openOverlay('filesModal');
};

function paintFilesList() {
  const act = $('filesActions');
  const list = $('filesList');
  const dz = $('filesDropZone');
  const sum = $('filesSummary');
  const data = cachedFilesData || {outputs: [], inputs: []};
  const outs = data.outputs || [];
  const ins = data.inputs || [];
  const outBytes = outs.reduce((a, b) => a + (b.size || 0), 0);
  const inBytes = ins.reduce((a, b) => a + (b.size || 0), 0);

  $('tabOut').textContent = `Outputs (${outs.length})`;
  $('tabIn').textContent = `Inputs (${ins.length})`;
  $('tabOut').classList.toggle('active', activeStorageTab === 'outputs');
  $('tabIn').classList.toggle('active', activeStorageTab === 'inputs');
  if (dz) dz.style.display = activeStorageTab === 'inputs' ? 'block' : 'none';
  if ($('filesCats')) {
    $('filesCats').querySelectorAll('.f-cat').forEach(b => b.classList.toggle('active', b.dataset.cat === activeFileCat));
  }

  act.replaceChildren();
  if (activeStorageTab === 'outputs') {
    const zipBtn = el('a', 'f-act', 'Download ZIP');
    zipBtn.href = '/workspace_zip';
    zipBtn.style.padding = '7px 12px';
    act.append(zipBtn);
  } else {
    const upBtn = el('button', 'f-act', '+ Upload');
    upBtn.style.padding = '7px 12px';
    upBtn.onclick = () => $('bulkInput').click();
    act.append(upBtn);
  }

  const pool = (activeStorageTab === 'outputs' ? outs : ins).slice();
  const totalBytes = activeStorageTab === 'outputs' ? outBytes : inBytes;
  let items = pool;
  if (activeFileCat !== 'all') {
    items = items.filter(it => fileTypeTag(it.name)[2] === activeFileCat);
  }
  const q = ($('filesSearch') ? $('filesSearch').value : '').trim().toLowerCase();
  if (q) items = items.filter(it => it.name.toLowerCase().includes(q) || it.rel.toLowerCase().includes(q));
  const sortMode = $('filesSort') ? $('filesSort').value : 'newest';
  if (sortMode === 'name') items.sort((a, b) => a.name.localeCompare(b.name));
  else if (sortMode === 'size') items.sort((a, b) => b.size - a.size);
  else items.sort((a, b) => b.mtime - a.mtime);

  if (sum) {
    sum.innerHTML = `<span>Showing <b>${items.length}</b> of ${pool.length} file${pool.length === 1 ? '' : 's'}</span><span>Total: <b>${fmtSize(totalBytes)}</b></span>`;
  }

  list.replaceChildren();
  if (!items.length) {
    list.innerHTML = `<div style="color:var(--muted);font-size:13px;padding:22px 6px;text-align:center">${(q || activeFileCat !== 'all') ? 'No files match this filter.' : (activeStorageTab === 'inputs' ? 'No input files yet. Upload or drop files above.' : 'No generated outputs yet.')}</div>`;
    return;
  }

  for (const it of items) {
    const card = el('div', 'f-card');
    const top = el('div', 'f-card-top');
    const [tLabel, tCls] = fileTypeTag(it.name);
    if (tLabel === 'IMG') {
      const th = document.createElement('img');
      th.className = 'f-thumb';
      th.loading = 'lazy';
      th.src = '/workspace_file?path=' + encodeURIComponent(it.rel);
      th.alt = it.name;
      top.append(th);
    } else {
      top.append(el('div', 'f-badge-lg ' + tCls, tLabel));
    }

    const info = el('div', 'f-card-info');
    const nm = el('div', 'f-card-name', it.name);
    const meta = el('div', 'f-card-meta', `${fmtSize(it.size)}${it.mtime ? ' · ' + fmtRelTime(it.mtime) : ''} · ${it.rel}`);
    info.append(nm, meta);
    top.append(info);

    const actions = el('div', 'f-card-actions');
    if (['IMG', 'VID', 'AUD', 'CODE', 'DOC'].includes(tLabel)) {
      const prevB = el('button', 'f-act', 'Preview');
      prevB.onclick = () => openFilePreview(it);
      actions.append(prevB);
    }
    const useB = el('button', 'f-act', 'Use');
    useB.title = 'Insert full path into prompt';
    useB.onclick = () => {
      $('t').value += ($('t').value ? '\n' : '') + 'Use file: ' + it.full_path;
      resizeInput();
      closeOverlays();
      $('t').focus();
    };
    const cpB = el('button', 'f-act', 'Copy Path');
    cpB.onclick = () => navigator.clipboard.writeText(it.full_path).then(() => showToast('Path copied'));
    const dlA = el('a', 'f-act', 'Download');
    dlA.href = '/workspace_file?path=' + encodeURIComponent(it.rel) + '&dl=1';
    dlA.download = it.name;
    const delB = el('button', 'f-del', 'Delete');
    delB.onclick = async () => {
      if (!confirm('Delete "' + it.name + '"?')) return;
      await fetch('/delete_file', {method:'POST', headers:{'Content-Type':'application/json'}, body:JSON.stringify({path: it.rel})});
      showToast('Deleted ' + it.name);
      renderFilesModal();
    };
    actions.append(useB, cpB, dlA, delB);

    card.append(top, actions);
    list.append(card);
  }
}

async function renderFilesModal() {
  $('filesList').innerHTML = '<div style="color:var(--muted);font-size:13px;padding:12px 4px">Loading...</div>';
  try {
    const r = await fetch('/files_list');
    cachedFilesData = await r.json();
  } catch (e) {
    cachedFilesData = {outputs: [], inputs: []};
  }
  paintFilesList();
}
if ($('filesSearch')) $('filesSearch').oninput = paintFilesList;
if ($('filesSort')) $('filesSort').onchange = paintFilesList;
if ($('refreshFilesBtn')) $('refreshFilesBtn').onclick = () => { renderFilesModal(); showToast('Files refreshed'); };
if ($('filesCats')) $('filesCats').querySelectorAll('.f-cat').forEach(b => b.onclick = () => { activeFileCat = b.dataset.cat; paintFilesList(); });
if ($('filesDropZone')) {
  $('filesDropZone').onclick = () => $('bulkInput').click();
  $('filesDropZone').addEventListener('dragover', e => { e.preventDefault(); e.stopPropagation(); });
  $('filesDropZone').addEventListener('drop', async e => {
    e.preventDefault(); e.stopPropagation();
    if (e.dataTransfer && e.dataTransfer.files.length) {
      for (const f of Array.from(e.dataTransfer.files)) {
        const b64 = await new Promise(res => { const r = new FileReader(); r.onload = () => res(r.result); r.readAsDataURL(f); });
        await fetch('/upload_file', {method:'POST', headers:{'Content-Type':'application/json'}, body:JSON.stringify({name: f.name, data: b64})});
      }
      showToast('Uploaded to inputs/');
      renderFilesModal();
    }
  });
}

$('navFiles').onclick = () => { openOverlay('filesModal'); renderFilesModal(); };
$('closeFiles').onclick = closeOverlays;
$('tabOut').onclick = () => { activeStorageTab = 'outputs'; renderFilesModal(); };
$('tabIn').onclick = () => { activeStorageTab = 'inputs'; renderFilesModal(); };
if ($('tabDrive')) $('tabDrive').onclick = () => { activeStorageTab = 'drive'; renderDriveFilesModal(); };
async function renderDriveFilesModal() {
  $('tabOut').classList.remove('active');
  $('tabIn').classList.remove('active');
  if ($('tabDrive')) $('tabDrive').classList.add('active');
  if ($('filesDropZone')) $('filesDropZone').style.display = 'none';
  const act = $('filesActions');
  act.replaceChildren();
  const syncB = el('button', 'f-act', '↻ Sync Now');
  syncB.style.padding = '7px 12px';
  syncB.onclick = async () => {
    showToast('Syncing to Google Drive...');
    const r = await fetch('/gdrive_sync_now', {method:'POST'});
    const d = await r.json();
    showToast(d.ok ? ('Synced ' + d.synced + ' file(s) to ' + d.folder_name) : (d.error || 'Sync failed'));
    renderDriveFilesModal();
  };
  const authA = el('a', 'f-act', 'Drive Link');
  authA.href = '/gdrive_auth';
  authA.target = '_blank';
  authA.style.padding = '7px 12px';
  act.append(syncB, authA);
  const list = $('filesList');
  list.innerHTML = '<div style="color:var(--muted);font-size:13px;padding:12px 4px">Loading Drive folder...</div>';
  try {
    const r = await fetch('/gdrive_files');
    const d = await r.json();
    if (!d.ok) {
      list.innerHTML = `<div style="color:var(--muted);font-size:13px;padding:18px 6px;text-align:center">Google Drive not connected yet.<br><a href="/gdrive_auth" target="_blank" style="color:#60a5fa">Open 1-Click Drive Connect ↗</a></div>`;
      return;
    }
    if ($('filesSummary')) $('filesSummary').innerHTML = `<span>Folder: <b>${escHtml(d.folder_name || '')}</b></span><span><b>${(d.files||[]).length}</b> file(s)</span>`;
    list.replaceChildren();
    if (!(d.files || []).length) {
      list.innerHTML = '<div style="color:var(--muted);font-size:13px;padding:18px 6px;text-align:center">Drive folder is empty. Click Sync Now to back up.</div>';
      return;
    }
    for (const f of d.files) {
      const card = el('div', 'f-card');
      const top = el('div', 'f-card-top');
      const [tLabel, tCls] = fileTypeTag(f.name);
      top.append(el('div', 'f-badge-lg ' + tCls, tLabel));
      const info = el('div', 'f-card-info');
      info.append(el('div', 'f-card-name', f.name), el('div', 'f-card-meta', fmtSize(f.size || 0) + ' · ' + f.rel));
      top.append(info);
      const actions = el('div', 'f-card-actions');
      const impB = el('button', 'f-act', 'Import → inputs/');
      impB.onclick = async () => {
        const ir = await fetch('/gdrive_import', {method:'POST', headers:{'Content-Type':'application/json'}, body:JSON.stringify({id: f.id, name: f.name})});
        const idata = await ir.json();
        showToast(idata.ok ? ('Imported to ' + idata.rel) : (idata.error || 'Import failed'));
      };
      const useB = el('button', 'f-act', 'Import & Use');
      useB.onclick = async () => {
        const ir = await fetch('/gdrive_import', {method:'POST', headers:{'Content-Type':'application/json'}, body:JSON.stringify({id: f.id, name: f.name})});
        const idata = await ir.json();
        if (idata.ok) {
          $('t').value += ($('t').value ? '\n' : '') + 'Use file: ' + idata.full_path;
          resizeInput(); closeOverlays(); $('t').focus();
        } else showToast(idata.error || 'Import failed');
      };
      actions.append(impB, useB);
      card.append(top, actions);
      list.append(card);
    }
  } catch (e) {
    list.innerHTML = '<div style="color:var(--red);padding:12px">Failed to load Drive files.</div>';
  }
}

$('bulkInput').onchange = async e => {
  if (!e.target.files || !e.target.files.length) return;
  for (const f of Array.from(e.target.files)) {
    const b64 = await new Promise(res => { const r = new FileReader(); r.onload = () => res(r.result); r.readAsDataURL(f); });
    await fetch('/upload_file', {method:'POST', headers:{'Content-Type':'application/json'}, body:JSON.stringify({name: f.name, data: b64})});
  }
  e.target.value = '';
  renderFilesModal();
};

const SLASH_CMDS = [
  ['/skill', 'Open searchable Skills picker'],
  ['/remember ', 'Save a compact fact to Memory'],
  ['/freebuff', 'Open Freebuff (1-click login & TUI)'],
  ['/templates', 'Insert a ready-made prompt template'],
  ['/work', 'Switch empty chat to Work mode'],
  ['/chat', 'Switch empty chat to Chat mode'],
  ['/export', 'Download current chat as Markdown'],
  ['/files', 'Open Workspace Storage manager'],
  ['/settings', 'Open Settings panel'],
  ['/new', 'Start a new chat'],
];
const PROMPT_TEMPLATES = [
  {name: 'Blender 3D Scene', prompt: 'Create a headless Blender (bpy) script in outputs/ that builds a clean lit 3D scene and renders a preview PNG.'},
  {name: 'Motion Graphics (Remotion)', prompt: 'Build a clean kinetic typography video composition in Remotion and render an H.264 MP4 into outputs/.'},
  {name: 'Python App + Verify', prompt: 'Write a complete Python script in outputs/ with clean error handling and verify syntax/tests using run_bash.'},
  {name: 'Data Analysis + Charts', prompt: 'Analyze the uploaded dataset, verify totals in Python, and save clean high-DPI PNG charts under outputs/.'},
  {name: 'Debug Root Cause', prompt: 'Inspect the code line by line, identify the root cause of bugs, apply minimal fixes, and verify with tests.'},
];
function renderSlashMenu() {
  const sm = $('slashMenu');
  if (!sm) return;
  const v = $('t').value;
  if (!v.startsWith('/') || v.includes('\n') || (v.includes(' ') && !v.startsWith('/remember'))) {
    sm.classList.remove('on');
    return;
  }
  const q = v.trim().toLowerCase();
  const hits = SLASH_CMDS.filter(([c]) => c.toLowerCase().startsWith(q));
  if (!hits.length) { sm.classList.remove('on'); return; }
  sm.replaceChildren();
  for (const [cmd, desc] of hits) {
    const b = el('button', 'sl-item');
    b.type = 'button';
    b.innerHTML = `<span class="sl-cmd">${escHtml(cmd.trim())}</span><span class="sl-desc">${escHtml(desc)}</span>`;
    b.onclick = () => {
      sm.classList.remove('on');
      if (cmd === '/remember ') { $('t').value = '/remember '; resizeInput(); $('t').focus(); return; }
      $('t').value = cmd;
      sendMessage();
    };
    sm.append(b);
  }
  sm.classList.add('on');
}
$('t').addEventListener('input', renderSlashMenu);

$('importBackupBtn').onclick = () => $('importBackupInp').click();
$('importBackupInp').onchange = async e => {
  const f = e.target.files && e.target.files[0];
  e.target.value = '';
  if (!f) return;
  try {
    const parsed = JSON.parse(await f.text());
    let imported = 0;
    if (Array.isArray(parsed.chats)) {
      const ids = new Set(chats.map(c => c.id));
      for (const c of parsed.chats) {
        if (c && c.id != null && !ids.has(c.id)) { chats.push(c); imported++; }
      }
    }
    if (Array.isArray(parsed.memory) && parsed.memory.length) {
      const mSet = new Set(memoryItems.map(m => m.text));
      for (const m of parsed.memory) {
        if (m && m.text && !mSet.has(m.text)) memoryItems.push(m);
      }
    }
    if (parsed.cfg && typeof parsed.cfg === 'object') cfg = Object.assign(cfg, parsed.cfg);
    saveAll();
    renderChatList();
    renderMemoryList();
    updateBadges();
    draw();
    showToast(`Imported ${imported} chat(s)`);
  } catch (err) {
    showToast('Invalid backup JSON');
  }
};

document.addEventListener('keydown', e => {
  if (e.key === 'Escape') {
    closeOverlays();
    if ($('slashMenu')) $('slashMenu').classList.remove('on');
    if (editingIdx != null) { editingIdx = null; if ($('editBanner')) $('editBanner').classList.remove('on'); }
    return;
  }
  if ((e.ctrlKey || e.metaKey) && e.key.toLowerCase() === 'k') {
    e.preventDefault();
    $('sideSearchWrap').classList.add('on');
    if (window.innerWidth < 900) openOverlay('side');
    $('q').focus();
  } else if ((e.ctrlKey || e.metaKey) && e.shiftKey && e.key.toLowerCase() === 'o') {
    e.preventDefault();
    startNewChat();
  }
});

Promise.all([
  fetch('/models').then(r => r.json()),
  fetch('/state').then(r => r.json())
]).then(([modelsData, stateData]) => {
  modelList = modelsData;
  if (stateData) {
    currentUserId = stateData.userId || '';
    stateRev = Number(stateData.rev || 0);
    if (Array.isArray(stateData.memory)) memoryItems = stateData.memory;
    if (stateData.usage) usage = stateData.usage;
  }
  if (stateData && Array.isArray(stateData.chats) && stateData.chats.length) {
    chats = stateData.chats;
    selectedModel = stateData.selectedModel || selectedModel;
    cfg = Object.assign(cfg, stateData.cfg || {});
  } else {
    try {
      chats = JSON.parse(localStorage.getItem('g_chats') || '[]');
      selectedModel = localStorage.getItem('g_model') || 'auto';
      cfg = Object.assign(cfg, JSON.parse(localStorage.getItem('g_cfg') || '{}'));
      const lm = JSON.parse(localStorage.getItem('g_mem') || '[]');
      if (Array.isArray(lm) && !memoryItems.length) memoryItems = lm;
    } catch(e){}
  }
  applyTheme(localStorage.getItem('adda_theme') || cfg.theme || 'cream', false);
  applyEffort(localStorage.getItem('adda_effort') || cfg.effort || 'auto', false);
  updateActiveSkillBar();
  updateBadges();
  renderChatList();
  draw();
  fetch('/skills').then(r => r.json()).then(d => { if (Array.isArray(d)) skillsList = d; }).catch(()=>{});
});

// Real-time multi-tab sync (same browser instant via storage event + copied link via /state_sync rev polling)
window.addEventListener('storage', e => {
  if (e.key === 'g_sync_ts' && !Object.keys(activeJobs).length) {
    try {
      const nc = JSON.parse(localStorage.getItem('g_chats') || '[]');
      const nm = JSON.parse(localStorage.getItem('g_mem') || '[]');
      const ncfg = JSON.parse(localStorage.getItem('g_cfg') || '{}');
      chats = nc;
      memoryItems = nm;
      cfg = Object.assign(cfg, ncfg);
      selectedModel = localStorage.getItem('g_model') || selectedModel;
      applyTheme(cfg.theme || 'cream', false);
      applyEffort(cfg.effort || 'auto', false);
      updateBadges();
      renderChatList();
      draw();
    } catch (err) {}
  }
});
async function pollStateSync() {
  if (document.hidden || Object.keys(activeJobs).length || editingIdx != null) return;
  try {
    const r = await fetch('/state_sync?rev=' + encodeURIComponent(stateRev));
    if (!r.ok) return;
    const d = await r.json();
    if (d && d.changed && d.state) {
      stateRev = Number(d.rev || stateRev);
      chats = Array.isArray(d.state.chats) ? d.state.chats : chats;
      memoryItems = Array.isArray(d.state.memory) ? d.state.memory : memoryItems;
      selectedModel = d.state.selectedModel || selectedModel;
      cfg = Object.assign(cfg, d.state.cfg || {});
      usage = d.state.usage || usage;
      applyTheme(cfg.theme || 'cream', false);
      applyEffort(cfg.effort || 'auto', false);
      updateBadges();
      renderChatList();
      draw();
    }
  } catch (e) {}
}
setInterval(pollStateSync, 2800);
document.addEventListener('visibilitychange', () => { if (!document.hidden) pollStateSync(); });

const EFF_LEVELS = ['auto', 'low', 'medium', 'high', 'max'];
const EFF_LABELS = {auto:'Auto', low:'Low', medium:'Medium', high:'High', max:'Max'};
function applyEffort(val, persist = true){
  const v = EFF_LEVELS.includes(val) ? val : 'auto';
  cfg.effort = v;
  const btn = $('effortBtn');
  if (btn) btn.dataset.eff = v;
  const txt = $('effortTxt');
  if (txt) txt.textContent = EFF_LABELS[v];
  const sel = $('effortSel');
  if (sel) sel.value = v;
  if (persist) {
    try { localStorage.setItem('adda_effort', v); } catch {}
    if (typeof saveAll === 'function') saveAll();
  }
}
function applyTheme(th, persist = true){
  const valid = ['oled', 'midnight', 'emerald', 'cream'];
  const v = valid.includes(th) ? th : 'cream';
  cfg.theme = v;
  document.documentElement.dataset.theme = v;
  document.querySelectorAll('#themeRow .theme-btn').forEach(b => {
    b.classList.toggle('active', b.dataset.th === v);
  });
  if (persist) {
    try { localStorage.setItem('adda_theme', v); } catch {}
    if (typeof saveAll === 'function') saveAll();
  }
}
if ($('effortBtn')) {
  $('effortBtn').onclick = () => {
    const idx = EFF_LEVELS.indexOf(cfg.effort || 'auto');
    applyEffort(EFF_LEVELS[(idx + 1) % EFF_LEVELS.length], true);
  };
}
if ($('effortSel')) {
  $('effortSel').onchange = () => applyEffort($('effortSel').value, true);
}
const I18N_UI = {
  en: {
    settings: 'Settings',
    tabGeneral: 'General',
    tabUsage: 'Usage',
    tabMemory: 'Memory',
    tabTools: 'Tools & Skills',
    language: 'Language',
    left: 'Left',
    nextPlaceholder: "What's next?",
  },
  bn: {
    settings: 'সেটিংস',
    tabGeneral: 'সাধারণ',
    tabUsage: 'ব্যবহার',
    tabMemory: 'মেমরি',
    tabTools: 'টুলস ও স্কিলস',
    language: 'ভাষা (Language)',
    left: 'বাকি',
    nextPlaceholder: 'পরবর্তী কী?',
  }
};
function applyLang(lang, persist = true) {
  const v = (lang === 'bn') ? 'bn' : 'en';
  cfg.lang = v;
  document.documentElement.lang = v;
  const sel = $('langSel');
  if (sel) sel.value = v;
  const t = I18N_UI[v];
  const stitle = document.querySelector('.set-title');
  if (stitle) stitle.textContent = t.settings;
  const tabMap = { general: t.tabGeneral, usage: t.tabUsage, memory: t.tabMemory, tools: t.tabTools };
  document.querySelectorAll('.set-tab').forEach(b => {
    if (tabMap[b.dataset.stab]) b.textContent = tabMap[b.dataset.stab];
  });
  const ll = $('langLbl');
  if (ll) ll.textContent = t.language;
  if (typeof updateUsageBadge === 'function') { try { updateUsageBadge(); } catch {} }
  if (typeof syncModeLock === 'function') { try { syncModeLock(); } catch {} }
  if (typeof draw === 'function') { try { draw(); } catch {} }
  if (persist) {
    try { localStorage.setItem('adda_lang', v); } catch {}
    if (typeof saveAll === 'function') saveAll();
  }
}
if ($('langSel')) {
  $('langSel').onchange = () => applyLang($('langSel').value, true);
}
document.querySelectorAll('#themeRow .theme-btn').forEach(b => {
  b.onclick = () => applyTheme(b.dataset.th, true);
});
try {
  applyTheme(localStorage.getItem('adda_theme') || cfg.theme || 'cream', false);
  applyEffort(localStorage.getItem('adda_effort') || cfg.effort || 'auto', false);
  applyLang(localStorage.getItem('adda_lang') || cfg.lang || 'en', false);
} catch {}

setInterval(() => {
  if (!curId || !activeJobs[curId]) return;
  const lt = document.querySelector(`[data-live-cid="${curId}"] .live-time`);
  if (lt) lt.textContent = ((performance.now() - activeJobs[curId].startTs) / 1000).toFixed(1) + 's';
}, 200);
// Built-in client heartbeat ping to keep Gradio tunnel warm (every 4 min)
setInterval(() => { fetch('/health').catch(()=>{}); }, 240000);
</script>
</body>
</html>
"""

class ThreadingServer(ThreadingHTTPServer):
    daemon_threads = True
    allow_reuse_address = True

class Handler(BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"
    def log_message(self, *args):
        pass

    def reply(self, body, kind="application/json", code=200, extra_headers=None):
        data = body.encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", kind if "charset=" in kind else (kind + "; charset=utf-8"))
        self.send_header("Content-Length", str(len(data)))
        if extra_headers:
            for hk, hv in extra_headers:
                self.send_header(hk, hv)
        self.end_headers()
        try:
            self.wfile.write(data)
        except (BrokenPipeError, ConnectionResetError, OSError):
            pass

    def _cookie_token(self):
        raw = self.headers.get("Cookie", "")
        for part in raw.split(";"):
            k, _, v = part.strip().partition("=")
            if k == "adda_auth":
                return v
        return ""

    def _query_token(self):
        if "?" not in self.path:
            return ""
        qs = self.path.split("?", 1)[1]
        for part in qs.split("&"):
            k, _, v = part.partition("=")
            if k == "k":
                return v
        return ""

    def allowed(self):
        if self.path.split("?", 1)[0] == "/gdrive_callback" and f"state={ACCESS_TOKEN}" in self.path:
            return True
        tok = self._query_token() or self.headers.get("X-Auth-Token", "") or self._cookie_token()
        if tok and secrets.compare_digest(tok.encode(), ACCESS_TOKEN.encode()):
            return True
        login_html = """<!doctype html><html><body style="background:#000;color:#e3e3e3;font-family:sans-serif;display:grid;place-items:center;height:100vh;margin:0">
        <form onsubmit="location.href='/?k='+encodeURIComponent(document.getElementById('k').value);return false" style="background:#1e1f20;padding:24px;border-radius:20px;width:min(320px,90vw);text-align:center">
        <div style="font-size:18px;margin-bottom:12px">Access Key</div>
        <input id="k" type="password" placeholder="Paste key from Kaggle" style="width:100%;padding:10px 12px;border-radius:12px;background:#000;color:#fff;border:1px solid #333;box-sizing:border-box;margin-bottom:12px">
        <button style="width:100%;padding:10px;border-radius:14px;background:#8ab4f8;color:#062e6f;font-weight:600;border:0;cursor:pointer">Open</button>
        </form></body></html>"""
        self.reply(login_html, "text/html", 401)
        return False

    def send_sse(self, obj):
        payload = f"data: {json.dumps(obj, ensure_ascii=False)}\n\n".encode("utf-8")
        self.wfile.write(payload)
        self.wfile.flush()

    def do_GET(self):
        if not self.allowed():
            return
        qtok = self._query_token()
        path = self.path.split("?", 1)[0]
        if qtok and path == "/":
            self.reply(PAGE, "text/html", 200, [
                ("Set-Cookie", f"adda_auth={ACCESS_TOKEN}; Path=/; Max-Age=2592000; SameSite=Lax"),
                ("Set-Cookie", f"adda_uid={USER_ID}; Path=/; Max-Age=2592000; SameSite=Lax"),
            ])
            return
        if path == "/health":
            with JOBS_LOCK:
                active_n = sum(1 for v in JOBS.values() if not v.get("done"))
            self.reply(json.dumps({
                "ok": True,
                "uptime_sec": int(time.time() - SERVER_START_TS),
                "active_jobs": active_n,
                "claude": bool(CLAUDE_BIN),
                "opencode": bool(OPENCODE_BIN),
                "skills": SETUP_STATUS.get("skills", 0),
                "env": ENV_NAME,
                "has_proxy": HAS_KAGGLE_PROXY,
                "gpu": GPU_INFO,
                "local_models": list(LOCAL_MODELS),
                "freebuff": get_freebuff_status(),
            }))
            return
        if path == "/models":
            info = []
            for m in ALL_MODELS:
                pin, pout = get_price(m)
                prof = get_model_profile(m)
                info.append({
                    "id": m,
                    "provider": get_provider(m),
                    "brand": get_brand_name(m),
                    "max_output": prof["max_output"],
                    "price_in": pin,
                    "price_out": pout,
                    "profile": prof,
                })
            self.reply(json.dumps(info))
        elif path == "/state":
            self.reply(json.dumps(load_state(), ensure_ascii=False))
        elif path == "/state_sync":
            qs = self.path.split("?", 1)[1] if "?" in self.path else ""
            client_rev = 0
            for part in qs.split("&"):
                k, _, v = part.partition("=")
                if k == "rev":
                    try:
                        client_rev = int(v)
                    except Exception:
                        client_rev = 0
            if client_rev == STATE_REV["v"]:
                self.reply(json.dumps({"changed": False, "rev": STATE_REV["v"]}))
            else:
                self.reply(json.dumps({"changed": True, "rev": STATE_REV["v"], "state": load_state()}, ensure_ascii=False))
        elif path == "/skills":
            self.reply(json.dumps(list_installed_skills(), ensure_ascii=False))
        elif path == "/tools_status":
            self.reply(json.dumps(get_tools_status()))
        elif path == "/gdrive_auth":
            _cid, _csec = _gd_load_oauth_client()
            _redir_uri = (GDRIVE_STATE.get("public_url", "").rstrip("/") + "/gdrive_callback") if GDRIVE_STATE.get("public_url") else ""
            _has_oauth = bool(_cid and _csec)
            page = """<!doctype html><html><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Continue with Google — Drive Backup</title>
<style>
body{margin:0;min-height:100vh;display:flex;align-items:center;justify-content:center;background:#0e0f12;color:#ececf1;font-family:system-ui,-apple-system,sans-serif;padding:20px;box-sizing:border-box}
.card{width:100%;max-width:440px;background:#16181d;border:1px solid #2b2f3a;border-radius:16px;padding:26px 24px;box-shadow:0 20px 60px rgba(0,0,0,.45)}
h1{font-size:20px;margin:0 0 8px}
p{color:#a1a7b3;font-size:13.5px;line-height:1.5;margin:0 0 16px}
.gbtn{display:inline-flex;align-items:center;justify-content:center;gap:10px;width:100%;box-sizing:border-box;padding:12px 16px;border-radius:10px;border:1px solid #dadce0;background:#fff;color:#1f1f1f;font-weight:600;font-size:14.5px;cursor:pointer;text-decoration:none;transition:.15s}
.gbtn:hover{background:#f1f3f4}
.btn{display:inline-flex;align-items:center;justify-content:center;width:100%;box-sizing:border-box;padding:10px 14px;border-radius:10px;border:1px solid #323846;background:#1f232b;color:#d6dae3;font-weight:500;font-size:13px;cursor:pointer;margin-top:8px}
.inp{width:100%;box-sizing:border-box;padding:9px 11px;border-radius:9px;border:1px solid #323846;background:#0e1015;color:#ececf1;font-size:12.5px;margin-top:5px}
.ok{background:rgba(34,197,94,.12);border:1px solid rgba(34,197,94,.35);color:#86efac;padding:10px 12px;border-radius:10px;font-size:13px;font-weight:600;margin-bottom:14px}
.wait{background:rgba(245,158,11,.1);border:1px solid rgba(245,158,11,.3);color:#fcd34d;padding:10px 12px;border-radius:10px;font-size:12.5px;margin-bottom:14px;line-height:1.45}
details{margin-top:14px;border-top:1px solid #262a34;padding-top:10px}
summary{cursor:pointer;font-size:12px;color:#9aa0a6;user-select:none}
code{background:#0e1015;padding:2px 6px;border-radius:5px;font-size:11px;word-break:break-all;color:#93c5fd}
</style></head><body><div class="card">
<h1>Google Drive Connect</h1>
<p>Sign in with Google to auto-create a numbered folder (e.g. <b>Adda (1) 2026-12-18 16-30</b>) and back up everything every <b>2 minutes</b>.</p>
<div id="st" class="wait">Checking status...</div>
<button id="googleBtn" class="gbtn" onclick="continueWithGoogle()">
  <svg width="18" height="18" viewBox="0 0 48 48"><path fill="#EA4335" d="M24 9.5c3.5 0 6.6 1.2 9.1 3.6l6.8-6.8C35.8 2.4 30.3 0 24 0 14.6 0 6.5 5.4 2.6 13.2l7.9 6.1C12.4 13.4 17.7 9.5 24 9.5z"/><path fill="#4285F4" d="M46.5 24.5c0-1.6-.1-3.1-.4-4.5H24v9h12.7c-.6 3-2.3 5.5-4.8 7.2l7.5 5.8c4.4-4 7.1-10 7.1-17.5z"/><path fill="#FBBC05" d="M10.5 28.7c-.5-1.4-.8-3-.8-4.7s.3-3.3.8-4.7l-7.9-6.1C1 16.4 0 20.1 0 24s1 7.6 2.6 10.8l7.9-6.1z"/><path fill="#34A853" d="M24 48c6.3 0 11.7-2.1 15.6-5.7l-7.5-5.8c-2.1 1.4-4.8 2.2-8.1 2.2-6.3 0-11.6-3.9-13.5-9.5l-7.9 6.1C6.5 42.6 14.6 48 24 48z"/></svg>
  Continue with Google
</button>
<button id="syncBtn" class="btn" onclick="syncNow()" style="display:none">Sync Now</button>

<details id="rcloneBox" open>
  <summary>Kaggle Recommended: Permanent rclone Token (No Expiry!)</summary>
  <p style="font-size:12px;margin:8px 0 6px">Run <code>rclone authorize "drive"</code> once on PC or Termux, save the JSON token, and paste it here forever:</p>
  <textarea id="rcInp" class="inp" rows="3" placeholder='Paste rclone token JSON: {"access_token":"...","refresh_token":"..."}'></textarea>
  <button class="btn" onclick="connectRclone()">Connect Permanently (rclone)</button>
</details>
<details id="oauthSetup">
  <summary>One-time Google OAuth Setup (for Kaggle)</summary>
  <p style="font-size:12px;margin:8px 0 6px">In Google Cloud Console → APIs &amp; Services → Credentials → Create OAuth Client ID (Web), add this Redirect URI:</p>
  <code id="redirCode">__REDIR__</code>
  <input id="cidInp" class="inp" type="text" placeholder="Google OAuth Client ID">
  <input id="csecInp" class="inp" type="password" placeholder="Google OAuth Client Secret">
  <button class="btn" onclick="saveClient()">Save &amp; Enable Continue with Google</button>
</details>

<details>
  <summary>Advanced: Paste ya29... Access Token directly</summary>
  <input id="tokInp" class="inp" type="password" placeholder="Paste ya29... access token">
  <button class="btn" onclick="connectToken()">Connect with Token</button>
</details>
</div>
<script>
const K = new URLSearchParams(location.search).get('k') || '';
const HAS_OAUTH = __HAS_OAUTH__;
let CUR_ENV = '';
async function refresh(){
  const r = await fetch('/gdrive_status?k=' + encodeURIComponent(K));
  const d = await r.json();
  CUR_ENV = d.env || '';
  const st = document.getElementById('st');
  document.getElementById('syncBtn').style.display = d.connected ? 'inline-flex' : 'none';
  if (d.connected){
    const ago = d.last_sync ? (' · Last sync: ' + new Date(d.last_sync * 1000).toLocaleTimeString()) : '';
    st.className = 'ok';
    st.textContent = 'Connected ✓ · Folder: ' + d.folder_name + ago;
  } else if (d.last_error){
    st.className = 'wait';
    st.textContent = d.last_error;
  } else {
    st.className = 'wait';
    st.textContent = CUR_ENV === 'colab'
      ? 'Ready — tap Continue with Google to mount Drive.'
      : (HAS_OAUTH ? 'Ready — tap Continue with Google to sign in.' : 'For Kaggle: complete the 1-time OAuth Setup below, then tap Continue with Google.');
  }
}
async function continueWithGoogle(){
  const st = document.getElementById('st');
  if (CUR_ENV === 'colab'){
    st.className = 'wait';
    st.textContent = 'Connecting Google Drive in Colab...';
    try {
      const r = await fetch('/gdrive_connect_colab?k=' + encodeURIComponent(K), {method:'POST'});
      const d = await r.json();
      if (!d.connected && d.error) {
        st.className = 'wait';
        st.textContent = d.error;
      } else {
        refresh();
      }
    } catch (e) {
      st.className = 'wait';
      st.textContent = 'Connection error: ' + e.message;
    }
    return;
  }
  const r = await fetch('/gdrive_oauth_start?k=' + encodeURIComponent(K));
  const d = await r.json();
  if (d.url){
    location.href = d.url;
  } else {
    document.getElementById('oauthSetup').open = true;
    st.className = 'wait';
    st.textContent = d.error || 'Open One-time Google OAuth Setup below first.';
  }
}
async function saveClient(){
  const cid = document.getElementById('cidInp').value.trim();
  const csec = document.getElementById('csecInp').value.trim();
  const r = await fetch('/gdrive_save_client?k=' + encodeURIComponent(K), {method:'POST', headers:{'Content-Type':'application/json'}, body:JSON.stringify({client_id: cid, client_secret: csec})});
  const d = await r.json();
  if (d.ok){
    document.getElementById('st').className = 'ok';
    document.getElementById('st').textContent = 'Saved ✓ — Now tap Continue with Google!';
  } else {
    document.getElementById('st').textContent = d.error || 'Save failed';
  }
}
async function connectRclone(){
  const token = document.getElementById('rcInp').value.trim();
  if (!token) return;
  document.getElementById('st').textContent = 'Connecting via rclone (installing if needed)...';
  const r = await fetch('/gdrive_connect_rclone?k=' + encodeURIComponent(K), {method:'POST', headers:{'Content-Type':'application/json'}, body:JSON.stringify({token})});
  const d = await r.json();
  if (!d.connected && d.error){
    document.getElementById('st').className = 'wait';
    document.getElementById('st').textContent = d.error;
  }
  refresh();
}
async function connectToken(){
  const token = document.getElementById('tokInp').value.trim();
  if (!token) return;
  await fetch('/gdrive_connect_token?k=' + encodeURIComponent(K), {method:'POST', headers:{'Content-Type':'application/json'}, body:JSON.stringify({token})});
  refresh();
}
async function syncNow(){
  document.getElementById('st').textContent = 'Syncing files to Drive...';
  await fetch('/gdrive_sync_now?k=' + encodeURIComponent(K), {method:'POST'});
  refresh();
}
refresh();
setInterval(refresh, 5000);
</script></body></html>""".replace("__REDIR__", _redir_uri or "Wait for tunnel...").replace("__HAS_OAUTH__", "true" if _has_oauth else "false")
            _hdrs = [("Set-Cookie", f"adda_auth={ACCESS_TOKEN}; Path=/; Max-Age=2592000; SameSite=Lax")] if qtok else None
            self.reply(page, "text/html; charset=utf-8", 200, _hdrs)
        elif path == "/gdrive_oauth_start":
            u, err = gdrive_build_auth_url()
            self.reply(json.dumps({"ok": bool(u), "url": u or "", "error": err}, ensure_ascii=False))
        elif path == "/gdrive_callback":
            qs = self.path.split("?", 1)[1] if "?" in self.path else ""
            params = urllib.parse.parse_qs(qs)
            code = (params.get("code") or [""])[0]
            res = gdrive_exchange_code(code) if code else {"ok": False, "error": "Missing authorization code."}
            if res.get("connected"):
                body = f"<html><body style='background:#0e0f12;color:#86efac;font-family:system-ui;display:flex;align-items:center;justify-content:center;min-height:100vh'><div><h2>Google Drive Connected ✓</h2><p style='color:#d6dae3'>Folder: <b>{res.get('folder_name','')}</b> · Auto-backup every 2 min.</p><p><a href='/?u={USER_ID}&k={ACCESS_TOKEN}' style='color:#60a5fa'>Back to Adda →</a></p></div></body></html>"
            else:
                body = f"<html><body style='background:#0e0f12;color:#fcd34d;font-family:system-ui;display:flex;align-items:center;justify-content:center;min-height:100vh'><div><h2>Drive Connection Failed</h2><p>{res.get('error','Unknown error')}</p><p><a href='/gdrive_auth?k={ACCESS_TOKEN}' style='color:#60a5fa'>Try again →</a></p></div></body></html>"
            self.reply(body, "text/html; charset=utf-8")
        elif path == "/kilo_auth":
            start_kilo_login(force=False)
            page = """<!doctype html><html><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Kilo Code CLI — Free Login</title>
<style>
body{margin:0;min-height:100vh;display:flex;align-items:center;justify-content:center;background:#faf7f0;color:#222;font-family:system-ui,-apple-system,sans-serif;padding:20px;box-sizing:border-box}
.card{width:100%;max-width:440px;background:#fff;border:1px solid #e6dfd1;border-radius:16px;padding:24px;box-shadow:0 12px 36px rgba(0,0,0,.08)}
h1{font-size:20px;margin:0 0 8px}
p{color:#555;font-size:13.5px;line-height:1.5;margin:0 0 14px}
.ok{background:#e7f6ec;border:1px solid #9fd3b0;color:#1b5e34;padding:10px 12px;border-radius:10px;font-size:13px;font-weight:600;margin-bottom:14px}
.wait{background:#fff6e0;border:1px solid #f0d08a;color:#7a5400;padding:10px 12px;border-radius:10px;font-size:13px;margin-bottom:14px;line-height:1.45}
.btn{display:inline-flex;align-items:center;justify-content:center;width:100%;box-sizing:border-box;padding:11px 14px;border-radius:10px;border:none;background:#35694e;color:#fff;font-weight:600;font-size:14px;cursor:pointer;text-decoration:none;margin-top:8px}
.btn2{display:inline-flex;align-items:center;justify-content:center;width:100%;box-sizing:border-box;padding:10px 14px;border-radius:10px;border:1px solid #d8d0c0;background:#f5f0e6;color:#333;font-weight:500;font-size:13px;cursor:pointer;margin-top:8px}
.code{background:#f5f0e6;border:1px dashed #35694e;border-radius:10px;padding:10px;text-align:center;font-family:monospace;font-size:20px;font-weight:700;letter-spacing:2px;margin:10px 0}
pre{background:#1b1d22;color:#d6dae3;padding:10px;border-radius:10px;font-size:11px;max-height:150px;overflow:auto;white-space:pre-wrap;word-break:break-word;margin-top:12px}
input{width:100%;box-sizing:border-box;padding:9px 11px;border-radius:9px;border:1px solid #d8d0c0;background:#fff;font-size:12.5px;margin-top:6px}
details{margin-top:14px;border-top:1px solid #eee6d8;padding-top:10px}
summary{cursor:pointer;font-size:12px;color:#666}
</style></head><body><div class="card">
<h1>Kilo Code CLI Login</h1>
<p>One-time free sign-in (no credit card required). Once connected, all Kilo free models appear automatically in Adda.</p>
<div id="st" class="wait">Checking Kilo login status...</div>
<a id="loginLink" class="btn" href="#" target="_blank" style="display:none">Open Kilo Login Page →</a>
<div id="codeBox" class="code" style="display:none"></div>
<button class="btn2" onclick="restart()">Refresh / Restart Login Link</button>
<pre id="logBox" style="display:none"></pre>
<details>
  <summary>Alternative: Paste KILOCODE_TOKEN</summary>
  <input id="tokInp" type="password" placeholder="Paste KILOCODE_TOKEN">
  <button class="btn2" onclick="saveTok()">Save Token</button>
</details>
</div>
<script>
const K = new URLSearchParams(location.search).get('k') || '';
async function poll(){
  try {
    const r = await fetch('/kilo_auth_status?k=' + encodeURIComponent(K), {cache:'no-store'});
    const d = await r.json();
    const st = document.getElementById('st');
    const lk = document.getElementById('loginLink');
    const cb = document.getElementById('codeBox');
    const lb = document.getElementById('logBox');
    if (d.logged_in){
      st.className = 'ok';
      st.textContent = 'Connected ✓ — Kilo Code CLI is signed in! Return to Adda and pick Kilo Free.';
      lk.style.display = 'none'; cb.style.display = 'none';
      return;
    }
    if (d.error){
      st.className = 'wait';
      st.textContent = d.error;
    } else if (d.url){
      st.className = 'wait';
      st.textContent = 'Tap the button below to sign in (free account, no card):';
      lk.href = d.url;
      lk.style.display = 'inline-flex';
    } else if (!d.installed){
      st.textContent = 'Installing Kilo Code CLI... wait a moment.';
    } else {
      st.textContent = 'Generating Kilo login link...';
    }
    if (d.code){
      cb.textContent = d.code;
      cb.style.display = 'block';
    } else {
      cb.style.display = 'none';
    }
    if (d.log){
      lb.textContent = d.log;
      lb.style.display = 'block';
    }
  } catch (e) {
    document.getElementById('st').textContent = 'Status check failed: ' + e.message;
  }
}
async function restart(){
  document.getElementById('st').textContent = 'Restarting Kilo login...';
  await fetch('/kilo_auth_start?k=' + encodeURIComponent(K), {method:'POST'});
  setTimeout(poll, 700);
}
async function saveTok(){
  const token = document.getElementById('tokInp').value.trim();
  if (!token) return;
  const r = await fetch('/kilo_auth_token?k=' + encodeURIComponent(K), {method:'POST', headers:{'Content-Type':'application/json'}, body:JSON.stringify({token})});
  const d = await r.json();
  if (d.ok) poll();
  else document.getElementById('st').textContent = d.error || 'Failed to save token.';
}
poll();
setInterval(poll, 2500);
</script></body></html>"""
            _hdrs = [("Set-Cookie", f"adda_auth={ACCESS_TOKEN}; Path=/; Max-Age=2592000; SameSite=Lax")] if qtok else None
            self.reply(page, "text/html; charset=utf-8", 200, _hdrs)
        elif path == "/kilo_auth_status":
            self.reply(json.dumps(get_kilo_auth_status(), ensure_ascii=False))
        elif path == "/gdrive_status":
            self.reply(json.dumps(gdrive_status(), ensure_ascii=False))
        elif path == "/gdrive_files":
            self.reply(json.dumps(gdrive_list_files(), ensure_ascii=False))
        elif path == "/freebuff_auth":
            if not is_freebuff_logged_in():
                threading.Thread(target=lambda: start_freebuff_login(), daemon=True).start()
            page = """<!doctype html><html><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Freebuff Login</title>
<style>
body{margin:0;min-height:100vh;display:flex;align-items:center;justify-content:center;background:#0e0f12;color:#ececf1;font-family:system-ui,-apple-system,sans-serif;padding:20px;box-sizing:border-box}
.card{width:100%;max-width:440px;background:#16181d;border:1px solid #2b2f3a;border-radius:16px;padding:24px;box-shadow:0 20px 60px rgba(0,0,0,.45)}
h1{font-size:20px;margin:0 0 8px}
p{color:#a1a7b3;font-size:14px;line-height:1.5;margin:0 0 18px}
.btn{display:inline-flex;align-items:center;justify-content:center;gap:8px;width:100%;box-sizing:border-box;padding:12px 16px;border-radius:10px;border:1px solid #3b82f6;background:#2563eb;color:#fff;font-weight:600;font-size:14px;text-decoration:none;cursor:pointer}
.btn.sec{background:#1f232b;border-color:#323846;color:#d6dae3;margin-top:10px}
.ok{background:rgba(34,197,94,.12);border:1px solid rgba(34,197,94,.35);color:#86efac;padding:10px 12px;border-radius:10px;font-size:13px;font-weight:600;margin-bottom:14px}
.wait{background:rgba(245,158,11,.1);border:1px solid rgba(245,158,11,.3);color:#fcd34d;padding:10px 12px;border-radius:10px;font-size:13px;margin-bottom:14px}
</style></head><body><div class="card">
<h1>Freebuff Login</h1>
<p>1-time login (no API key or card needed). After signing in, return to Adda and select <b>Work → Freebuff</b>.</p>
<div id="st" class="wait">Checking Freebuff login status...</div>
<a id="lnk" class="btn" href="#" target="_blank" rel="noopener" style="display:none">Open Freebuff Login ↗</a>
<pre id="fblog" style="display:none;margin-top:10px;padding:8px;border-radius:8px;background:#0e1015;color:#9aa0a6;font-size:11px;white-space:pre-wrap;word-break:break-all;max-height:130px;overflow:auto"></pre>
<button class="btn sec" onclick="startLogin()">Refresh / Restart Login Link</button>
</div>
<script>
const K = new URLSearchParams(location.search).get('k') || '__TOKEN__';
async function startLogin(){
  const st = document.getElementById('st');
  st.className = 'wait';
  st.textContent = 'Generating fresh Freebuff login link...';
  try{
    const r = await fetch('/freebuff_login?k=' + encodeURIComponent(K), {method:'POST', headers:{'Content-Type':'application/json'}, body:JSON.stringify({force:true})});
    if (!r.ok){ st.textContent = 'Login trigger HTTP ' + r.status; return; }
  }catch(e){
    st.textContent = 'Network error: ' + (e.message || e);
    return;
  }
  poll();
}
async function poll(){
  const st = document.getElementById('st');
  const lnk = document.getElementById('lnk');
  const lg = document.getElementById('fblog');
  try{
    const r = await fetch('/freebuff_status?k=' + encodeURIComponent(K), {cache:'no-store'});
    if (!r.ok){
      st.className = 'wait';
      st.textContent = 'Status HTTP ' + r.status + ' — reopen Link #2 from your notebook cell.';
      return;
    }
    const d = await r.json();
    if (d.logged_in){
      st.className = 'ok';
      st.textContent = 'Connected ✓ — Freebuff is ready in Adda (Work → Freebuff).';
      lnk.style.display = 'none';
      lg.style.display = 'none';
      return;
    }
    if (d.login_url){
      st.className = 'wait';
      st.textContent = 'Tap the button below to complete your 1-time Freebuff login:';
      lnk.href = d.login_url;
      lnk.style.display = 'inline-flex';
      lg.style.display = 'none';
    } else if (d.login_error){
      st.className = 'wait';
      st.textContent = d.login_error;
      lnk.style.display = 'none';
    } else {
      st.className = 'wait';
      st.textContent = d.login_running ? 'Generating Freebuff login link...' : 'No login link yet — tap Refresh / Restart Login Link below.';
      lnk.style.display = 'none';
    }
    if (d.login_log && !d.login_url){
      lg.style.display = 'block';
      lg.textContent = d.login_log.slice(-500);
    }
  }catch(e){
    st.className = 'wait';
    st.textContent = 'Error checking status: ' + (e.message || e);
  }
}
poll();
setInterval(poll, 1600);
</script></body></html>""".replace("__TOKEN__", ACCESS_TOKEN)
            _hdrs = [("Set-Cookie", f"adda_auth={ACCESS_TOKEN}; Path=/; Max-Age=2592000; SameSite=Lax")] if qtok else None
            self.reply(page, "text/html; charset=utf-8", 200, _hdrs)
        elif path == "/freebuff_status":
            self.reply(json.dumps(get_freebuff_status(), ensure_ascii=False))
        elif path == "/freebuff_term_poll":
            qs = self.path.split("?", 1)[1] if "?" in self.path else ""
            off = 0
            for part in qs.split("&"):
                k, _, v = part.partition("=")
                if k == "offset":
                    try:
                        off = max(0, int(v))
                    except Exception:
                        off = 0
            self.reply(json.dumps(fb_term_poll(off), ensure_ascii=False))
        elif path == "/files_list":
            def scan_dir(d):
                res = []
                if os.path.isdir(d):
                    for root, _, files in os.walk(d):
                        for fn in sorted(files):
                            fp = os.path.join(root, fn)
                            rel = os.path.relpath(fp, WORKDIR)
                            st_f = os.stat(fp)
                            res.append({"name": fn, "rel": rel, "full_path": fp, "size": st_f.st_size, "mtime": st_f.st_mtime})
                res.sort(key=lambda x: x["mtime"], reverse=True)
                return res
            outs_raw = scan_dir(OUTPUT_DIR) + [x for x in scan_dir(SESS_ROOT) if x["name"] not in SECRET_FILES]
            if os.path.isdir(WORKDIR):
                for fn in sorted(os.listdir(WORKDIR)):
                    fp = os.path.join(WORKDIR, fn)
                    if os.path.isfile(fp) and fn not in SECRET_FILES:
                        st_f = os.stat(fp)
                        outs_raw.append({"name": fn, "rel": fn, "full_path": fp, "size": st_f.st_size, "mtime": st_f.st_mtime})
            seen_fp = set()
            outs = []
            for item in outs_raw:
                if item["full_path"] not in seen_fp:
                    seen_fp.add(item["full_path"])
                    outs.append(item)
            outs.sort(key=lambda x: x["mtime"], reverse=True)
            self.reply(json.dumps({"inputs": scan_dir(INPUT_DIR), "outputs": outs, "workdir": WORKDIR}))
            return
        elif path == "/workspace_zip":
            import io, zipfile
            buf = io.BytesIO()
            with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED) as zf:
                for root, _, files in os.walk(OUTPUT_DIR):
                    for fn in files:
                        fp = os.path.join(root, fn)
                        zf.write(fp, os.path.relpath(fp, OUTPUT_DIR))
                for root, _, files in os.walk(SESS_ROOT):
                    for fn in files:
                        if fn not in SECRET_FILES:
                            fp = os.path.join(root, fn)
                            zf.write(fp, os.path.relpath(fp, WORKDIR))
                for fn in os.listdir(WORKDIR):
                    fp = os.path.join(WORKDIR, fn)
                    if os.path.isfile(fp) and fn not in SECRET_FILES:
                        zf.write(fp, fn)
            data = buf.getvalue()
            self.send_response(200)
            self.send_header("Content-Type", "application/zip")
            self.send_header("Content-Length", str(len(data)))
            self.send_header("Content-Disposition", 'attachment; filename="adda_outputs.zip"')
            self.end_headers()
            self.wfile.write(data)
            return
        elif path == "/workspace_file":
            import mimetypes, urllib.parse
            qs = self.path.split("?", 1)[1] if "?" in self.path else ""
            params = dict(urllib.parse.parse_qsl(qs))
            rel = params.get("path", "")
            fp = resolve_ws_path(rel)
            _ws = os.path.abspath(WORKDIR)
            if os.path.commonpath([_ws, fp]) != _ws or not os.path.isfile(fp) or os.path.basename(fp) in SECRET_FILES:
                self.reply("File not found", "text/plain", 404)
                return
            with open(fp, "rb") as f:
                data = f.read()
            ctype, _ = mimetypes.guess_type(fp)
            ctype = ctype or "application/octet-stream"
            self.send_response(200)
            self.send_header("Content-Type", ctype + ("; charset=utf-8" if ctype.startswith("text/") or "javascript" in ctype or "json" in ctype else ""))
            self.send_header("Content-Length", str(len(data)))
            if params.get("dl") == "1":
                safe_fn = re.sub(r'["\r\n]+', "_", os.path.basename(fp))
                self.send_header("Content-Disposition", f'attachment; filename="{safe_fn}"')
            self.end_headers()
            try:
                self.wfile.write(data)
            except (BrokenPipeError, ConnectionResetError, OSError):
                pass
            return
        elif path == "/chat_poll":
            qs = self.path.split("?", 1)[1] if "?" in self.path else ""
            params = {}
            for part in qs.split("&"):
                k, _, v = part.partition("=")
                if k:
                    params[k] = v
            jid = params.get("id", "")
            try:
                off = max(0, int(params.get("offset", "0")))
            except Exception:
                off = 0
            with JOBS_LOCK:
                job = JOBS.get(jid)
                if not job:
                    self.reply(json.dumps({"events": [{"type": "error", "error": "Job expired"}], "next": off, "done": True}))
                    return
                evs = job["events"][off:]
                nxt = off + len(evs)
                done = job["done"]
            self.reply(json.dumps({"events": evs, "next": nxt, "done": done}, ensure_ascii=False))
        else:
            self.reply(PAGE, "text/html")

    def do_POST(self):
        if not self.allowed():
            return
        try:
            length = max(0, int(self.headers.get("Content-Length", 0) or 0))
            q = json.loads(self.rfile.read(length) or b"{}")
        except Exception:
            self.reply('{"error":"Invalid JSON request"}', code=400)
            return

        if self.path == "/upload_file":
            raw_name = os.path.basename(q.get("name", "upload.bin")) or "upload.bin"
            raw_name = re.sub(r"[^A-Za-z0-9._-]", "_", raw_name)
            data_url = q.get("data", "")
            b64 = data_url.split(",", 1)[1] if "," in data_url else data_url
            raw_bytes = base64.b64decode(b64)
            fp = os.path.join(INPUT_DIR, raw_name)
            with open(fp, "wb") as f:
                f.write(raw_bytes)
            self.reply(json.dumps({"name": raw_name, "path": os.path.relpath(fp, WORKDIR), "full_path": fp, "size": len(raw_bytes)}))
            return

        if self.path == "/delete_file":
            fp = resolve_ws_path(q.get("path", ""))
            _ws = os.path.abspath(WORKDIR)
            if os.path.commonpath([_ws, fp]) == _ws and os.path.isfile(fp) and os.path.basename(fp) not in SECRET_FILES:
                os.remove(fp)
            self.reply('{"ok":true}')
            return

        _pp = self.path.split("?", 1)[0]
        if _pp == "/kilo_auth_start":
            self.reply(json.dumps(start_kilo_login(force=True), ensure_ascii=False))
            return
        if _pp == "/kilo_auth_token":
            self.reply(json.dumps(set_kilo_token(q.get("token", "")), ensure_ascii=False))
            return
        if _pp == "/gdrive_connect_colab":
            self.reply(json.dumps(gdrive_connect_colab(), ensure_ascii=False))
            return
        if _pp == "/gdrive_save_client":
            self.reply(json.dumps(gdrive_save_oauth_client(q.get("client_id", ""), q.get("client_secret", "")), ensure_ascii=False))
            return
        if _pp == "/gdrive_connect_rclone":
            self.reply(json.dumps(gdrive_connect_rclone_token(q.get("token", "")), ensure_ascii=False))
            return
        if _pp == "/gdrive_connect_token":
            self.reply(json.dumps(gdrive_connect_token(q.get("token", "")), ensure_ascii=False))
            return
        if _pp == "/gdrive_sync_now":
            self.reply(json.dumps(gdrive_sync_now(), ensure_ascii=False))
            return
        if _pp == "/gdrive_import":
            self.reply(json.dumps(gdrive_import_file(q.get("id", ""), q.get("name", "")), ensure_ascii=False))
            return
        if self.path.split("?", 1)[0] == "/freebuff_login":
            self.reply(json.dumps(start_freebuff_login(force=bool(q.get('force'))), ensure_ascii=False))
            return
        if self.path == "/freebuff_term_start":
            self.reply(json.dumps(fb_term_start(WORKDIR), ensure_ascii=False))
            return
        if self.path == "/freebuff_term_send":
            self.reply(json.dumps(fb_term_send(q.get("text", "")), ensure_ascii=False))
            return
        if self.path == "/freebuff_term_stop":
            self.reply(json.dumps(fb_term_stop(), ensure_ascii=False))
            return
        if self.path == "/transcribe":
            import tempfile
            data_url = q.get("audio", "")
            b64 = data_url.split(",", 1)[1] if "," in data_url else data_url
            raw_audio = base64.b64decode(b64)
            mime = q.get("mime", "audio/webm")
            ext = ".mp4" if "mp4" in mime else ".webm"
            with tempfile.NamedTemporaryFile(suffix=ext, delete=False) as tf:
                tf.write(raw_audio)
                apath = tf.name
            try:
                if client is None or not MODELS:
                    self.reply(json.dumps({"error": "Server transcription requires Kaggle proxy models (use browser voice input instead)."}), code=400)
                    return
                try:
                    with open(apath, "rb") as af:
                        tr = client.audio.transcriptions.create(model="whisper-1", file=af)
                    self.reply(json.dumps({"text": tr.text}))
                    return
                except Exception:
                    pass
                gem_m = next((m for m in MODELS if "gemini" in m.lower()), MODELS[0])
                resp = client.chat.completions.create(
                    model=gem_m,
                    messages=[{
                        "role": "user",
                        "content": [
                            {"type": "text", "text": "Transcribe this voice recording verbatim in its original language (Bengali or English). Output ONLY the transcription text."},
                            {"type": "input_audio", "input_audio": {"data": b64, "format": ext.lstrip(".")}},
                        ],
                    }],
                )
                txt = resp.choices[0].message.content or ""
                self.reply(json.dumps({"text": txt.strip()}))
            except Exception as e:
                self.reply(json.dumps({"error": str(e)[:250]}), code=500)
            finally:
                try:
                    os.remove(apath)
                except Exception:
                    pass
            return

        if self.path == "/state":
            st = load_state()
            if "chats" in q:
                st["chats"] = q["chats"][:60]
            if "memory" in q and isinstance(q["memory"], list):
                st["memory"] = q["memory"][:100]
            if "selectedModel" in q:
                st["selectedModel"] = q["selectedModel"]
            if "cfg" in q:
                st["cfg"].update(q["cfg"])
            save_state(st)
            self.reply(json.dumps({"ok": True, "rev": st.get("rev", STATE_REV["v"])}))
            return

        if self.path == "/chat_stop":
            jid = q.get("job_id", "")
            with JOBS_LOCK:
                if jid in JOBS:
                    JOBS[jid]["stop"] = True
            self.reply('{"ok":true}')
            return

        if self.path != "/chat_start":
            self.reply('{"error":"Not found"}', code=404)
            return

        jid = secrets.token_hex(8)
        with JOBS_LOCK:
            # Prune old finished jobs (keep latest 20)
            if len(JOBS) > 20:
                old_ids = [k for k, v in JOBS.items() if v.get("done")][:-10]
                for k in old_ids:
                    JOBS.pop(k, None)
            JOBS[jid] = {"events": [], "done": False, "stop": False}

        emitted_any = {"flag": False}
        def emit(ev):
            if ev.get("type") in ("token", "file", "confirm_paid", "error"):
                emitted_any["flag"] = True
            with JOBS_LOCK:
                job = JOBS.get(jid)
                if job:
                    job["events"].append(ev)

        def is_stopped():
            with JOBS_LOCK:
                return JOBS.get(jid, {}).get("stop", False)

        def worker():
            try:
                st = load_state()
                full_model = q["model"]
                mode = q.get("mode", "chat")
                raw_temp = q.get("temperature")
                effort = (q.get("effort") or "auto").strip().lower()
                chat_id = str(q.get("chat_id") or "default")
                fresh_sess = bool(q.get("fresh", False))
                TL.dir = session_dir(chat_id)
                raw_sk_list = q.get("active_skills")
                skill_ids = []
                if isinstance(raw_sk_list, list):
                    skill_ids = [str(x).strip() for x in raw_sk_list if str(x).strip()]
                if not skill_ids:
                    _s_one = str(q.get("active_skill") or "").strip()
                    if _s_one:
                        skill_ids = [x.strip() for x in _s_one.split(",") if x.strip()]
                # Deduplicate preserving order
                _seen_sk = set()
                skill_ids = [x for x in skill_ids if not (x in _seen_sk or _seen_sk.add(x))]
                loaded_skills = []
                per_cap = max(4000, 24000 // max(1, len(skill_ids)))
                for _sid in skill_ids[:8]:
                    _sn, _sb = read_skill_body(_sid)
                    if _sn and _sb:
                        loaded_skills.append((_sn, _sb[:per_cap]))
                skill_name = ", ".join(n for n, _ in loaded_skills)
                skill_body = "\n\n---\n\n".join(f"### SKILL: {n}\n{b}" for n, b in loaded_skills)
                mem_block = format_memory_block(st.get("memory", []))
                extra_sys_parts = []
                if mem_block:
                    extra_sys_parts.append(mem_block)
                if skill_body:
                    extra_sys_parts.append(f"ACTIVE SKILLS ({skill_name}): Combine and follow ALL of these instructions for this task:\n\n{skill_body}")
                extra_sys = "\n\n".join(extra_sys_parts)

                messages = [
                    {"role": m["role"], "content": "" if m.get("content") is None else m["content"]}
                    for m in q.get("messages", [])
                    if not (m.get("role") == "assistant" and not m.get("content") and not m.get("tool_calls"))
                ]
                messages = trim_messages_for_budget(messages)
                if extra_sys:
                    if messages and messages[0].get("role") == "system":
                        messages[0]["content"] = extra_sys + "\n\n" + str(messages[0]["content"])
                    else:
                        messages.insert(0, {"role": "system", "content": extra_sys})
                if skill_name:
                    emit({"type": "tool", "label": f"Skills active ({len(loaded_skills)}): {skill_name}" if len(loaded_skills) > 1 else f"Skill active: {skill_name}", "kind": "step", "output": f"Loaded {len(loaded_skills)} skill(s): {skill_name} ({len(skill_body)} chars)."})
                api_client, real_model = get_client_for_model(full_model, st["cfg"])

                start = time.time()
                in_tok, out_tok = 0, 0
                finish_reason = ""
                actual_model = full_model

                def handle_opencode_fallback(err):
                    nonlocal api_client, real_model, actual_model
                    if full_model.startswith("opencode/") and ("429" in str(err) or "FreeUsageLimitError" in str(err)):
                        if OPENCODE_BIN:
                            emit({"type": "status", "text": "OpenCode 429 · Trying free CLI..."})
                            cli_out = run_opencode_cli(full_model, messages)
                            if cli_out:
                                emit({"type": "token", "text": cli_out})
                                return "cli_done"
                        tried = 0
                        for alt in OPENCODE_MODELS:
                            if alt != full_model and tried < 2:
                                tried += 1
                                emit({"type": "status", "text": f"Trying free {alt.split('/')[-1]}..."})
                                try:
                                    oc_cli, oc_real = get_client_for_model(alt, st["cfg"])
                                    r_test, _ = call_llm(oc_cli, oc_real, alt, messages, raw_temp, mode, stream=False, effort=effort)
                                    txt = r_test.choices[0].message.content or ""
                                    if txt:
                                        emit({"type": "tool", "label": f"↻ Switched to free {alt.split('/')[-1]} ($0)", "output": "Primary OpenCode free model hit 429; used another $0 OpenCode free model."})
                                        emit({"type": "token", "text": txt})
                                        actual_model = alt
                                        return "cli_done"
                                except Exception:
                                    continue
                        # NEVER spend paid quota without explicit user permission
                        if not MODELS:
                            emit({"type": "error", "error": "OpenCode Free hit 429 rate limit and no paid Kaggle models are configured on this runtime."})
                            return "need_permission"
                        fb = MODELS[0]
                        pin, pout = get_price(fb)
                        emit({
                            "type": "confirm_paid",
                            "fallback_model": fb,
                            "price_in": pin,
                            "price_out": pout,
                        })
                        return "need_permission"
                    return None

                work_engine = q.get("engine", "native")
                if (mode == "work" and work_engine == "freebuff") or str(full_model).startswith("freebuff/"):
                    last_user_text = ""
                    for _m in reversed(messages):
                        if _m.get("role") == "user":
                            _c = _m.get("content", "")
                            if isinstance(_c, list):
                                last_user_text = " ".join(x.get("text", "") for x in _c if isinstance(x, dict) and x.get("type") == "text")
                            else:
                                last_user_text = str(_c)
                            break
                    fb_prompt = ((extra_sys + "\n\n") if extra_sys else "") + last_user_text
                    cli_res, cli_err = run_freebuff_bridge(fb_prompt, emit, is_stopped, cwd=WORKDIR)
                    if cli_res is not None:
                        if not str(actual_model).startswith("freebuff/"):
                            actual_model = "freebuff/auto-free"
                        in_tok = max(len(fb_prompt) // 4, 1)
                        out_tok = max(len(cli_res) // 4, 1)
                        mode = "cli_finished"
                    elif cli_err == "FREEBUFF_NOT_LOGGED_IN":
                        emit({"type": "error", "error": "Freebuff login required. Open Link #2 (Freebuff 1-Tap Login) printed in your notebook cell output to sign in once, then send your task again."})
                        mode = "cli_finished"
                    else:
                        emit({"type": "tool", "label": f"↻ {cli_err}", "kind": "step", "output": "Continuing seamlessly with Native Agent."})
                elif (mode == "work" and work_engine == "kilo") or str(full_model).startswith("kilo/"):
                    last_user_text = ""
                    for _m in reversed(messages):
                        if _m.get("role") == "user":
                            _c = _m.get("content", "")
                            if isinstance(_c, list):
                                last_user_text = " ".join(x.get("text", "") for x in _c if isinstance(x, dict) and x.get("type") == "text")
                            else:
                                last_user_text = str(_c)
                            break
                    k_prompt = ((extra_sys + "\n\n") if extra_sys else "") + last_user_text
                    cli_res, cli_err = run_kilo_cli(k_prompt, emit, is_stopped, cwd=WORKDIR, model=actual_model)
                    if cli_res is not None:
                        in_tok = max(len(k_prompt) // 4, 1)
                        out_tok = max(len(cli_res) // 4, 1)
                        mode = "cli_finished"
                    else:
                        emit({"type": "tool", "label": f"↻ {cli_err}", "kind": "step", "output": "Continuing seamlessly with Native Agent."})
                elif mode == "work" and work_engine in ("opencode", "claude"):
                    last_user_text = ""
                    for _m in reversed(messages):
                        if _m.get("role") == "user":
                            _c = _m.get("content", "")
                            if isinstance(_c, list):
                                last_user_text = " ".join(x.get("text", "") for x in _c if isinstance(x, dict) and x.get("type") == "text")
                            else:
                                last_user_text = str(_c)
                            break
                    cli_ctx = (extra_sys + "\n\n") if extra_sys else ""
                    full_prompt = (
                        f"Work inside {WORKDIR}. Save all final output files/apps/reports into {OUTPUT_DIR}/. "
                        "Verify syntax/tests before finishing and summarize concisely.\n\n"
                        f"{cli_ctx}USER TASK:\n{last_user_text}"
                    )
                    emit({"type": "status", "text": f"Starting {work_engine.title()} CLI ({actual_model.split('/')[-1]})..."})
                    hist_lines = []
                    for _hm in messages[:-1][-8:]:
                        _hc = _hm.get("content", "")
                        if isinstance(_hc, list):
                            _hc = " ".join(x.get("text", "") for x in _hc if isinstance(x, dict) and x.get("type") == "text")
                        _hc = str(_hc).strip()
                        if _hc:
                            hist_lines.append(f"{_hm.get('role', 'user').upper()}: {_hc[:600]}")
                    cli_res, cli_err, tok_pair = run_cli_engine(
                        work_engine, actual_model, full_prompt, emit, is_stopped,
                        effort=effort, chat_id=chat_id, history="\n".join(hist_lines), fresh=fresh_sess,
                    )
                    if cli_res is not None:
                        if cli_res:
                            emit({"type": "token", "text": cli_res})
                        if tok_pair and (tok_pair[0] or tok_pair[1]):
                            in_tok, out_tok = tok_pair
                        else:
                            out_tok = max(len(cli_res) // 4, 1)
                            in_tok = max(len(full_prompt) // 4, 1)
                        mode = "cli_finished"
                    else:
                        emit({"type": "tool", "label": f"↻ {cli_err}", "kind": "step", "output": "Continuing seamlessly with Native Agent."})

                if mode == "cli_finished":
                    pass
                elif mode == "work":
                    sys_work = (
                        f"You are an autonomous coding & execution agent (Claude Code / OpenCode / Gemini Task mode) operating inside {WORKDIR}. "
                        "RULES FOR WORK MODE: "
                        "1) ALWAYS act with tools (list_files, read_file, write_file, run_bash) instead of just talking. "
                        f"2) Save all final output files/apps/reports into outputs/ (i.e. {OUTPUT_DIR}/<filename>) using write_file (never dump thousands of lines of raw code into chat when a file should be created). "
                        "3) ALWAYS run a verification command via run_bash (e.g., python3 -m py_compile, node --check, or running tests) to confirm zero syntax/runtime errors. "
                        "4) In your final reply, give a concise summary of what you built, the exact file path(s) created, and the verification output."
                    )
                    if messages and messages[0]["role"] == "system":
                        messages[0]["content"] = sys_work + "\n\n" + str(messages[0]["content"])
                    else:
                        messages.insert(0, {"role": "system", "content": sys_work})

                    wrote_any_file = False
                    use_native_tools = True
                    work_cont = 0
                    for _step in range(25):
                        if is_stopped():
                            break
                        emit({"type": "status", "text": f"Work Step {_step + 1} · Planning..."})
                        try:
                            resp, _ = call_llm(api_client, real_model, actual_model, messages, raw_temp, mode, stream=False, tools=WORK_TOOLS if use_native_tools else None, effort=effort)
                        except Exception as te:
                            fb_res = handle_opencode_fallback(te)
                            if fb_res in ("cli_done", "need_permission"):
                                break
                            if use_native_tools and any(k in str(te).lower() for k in ("tool", "function", "unsupported", "not supported")):
                                use_native_tools = False
                                messages.append({"role": "system", "content": "Native function tools unavailable for this endpoint. To write files, output <work_write path=\"outputs/filename.ext\">FULL_CONTENT</work_write> and to run bash, output <work_bash>COMMAND</work_bash>."})
                                resp, _ = call_llm(api_client, real_model, actual_model, messages, raw_temp, mode, stream=False, tools=None, effort=effort)
                            else:
                                raise
                        if getattr(resp, "usage", None):
                            in_tok += resp.usage.prompt_tokens or 0
                            out_tok += resp.usage.completion_tokens or 0
                        ch = resp.choices[0]
                        finish_reason = ch.finish_reason or ""
                        msg = ch.message
                        rc = getattr(msg, "reasoning_content", None)
                        if rc:
                            emit({"type": "think", "text": rc})
                        tcalls = getattr(msg, "tool_calls", None) or []
                        if not tcalls and msg.content:
                            # Check XML fallback tool tags (<work_write> / <work_bash>)
                            xml_writes = re.findall(r'<work_write\s+path=["\']([^"\']+)["\']>(.*?)</work_write>', msg.content, re.S)
                            xml_bashes = re.findall(r'<work_bash>(.*?)</work_bash>', msg.content, re.S)
                            if xml_writes or xml_bashes:
                                messages.append({"role": "assistant", "content": msg.content})
                                obs = []
                                for wp, wc in xml_writes:
                                    res = exec_work_tool("write_file", {"path": wp, "content": wc.strip()})
                                    emit({"type": "tool", "label": f"⚡ write_file: {wp}", "output": res})
                                    if not res.startswith("Tool error"):
                                        wrote_any_file = True
                                        fp = resolve_ws_path(wp)
                                        emit({"type": "file", "path": os.path.relpath(fp, WORKDIR), "name": os.path.basename(fp)})
                                    obs.append(res)
                                for bc in xml_bashes:
                                    res = exec_work_tool("run_bash", {"command": bc.strip()})
                                    emit({"type": "tool", "label": f"⚡ run_bash: {bc.strip()[:60]}", "output": res})
                                    obs.append(res)
                                messages.append({"role": "user", "content": "Tool results:\n" + "\n".join(obs)})
                                continue
                        if not tcalls:
                            if msg.content:
                                emit({"type": "token", "text": msg.content})
                                # If model dumped a complete HTML/code file in text without write_file, auto-save it to outputs/
                                if not wrote_any_file and finish_reason != "length":
                                    m_html = re.search(r'```html\s*(<!doctype html.*</html>|<html.*</html>)\s*```', msg.content, re.S | re.I)
                                    m_code = re.search(r'```(python|py|javascript|js)\s*(.*?)\s*```', msg.content, re.S | re.I)
                                    if m_html:
                                        fn = f"output_{int(time.time())}.html"
                                        fp = os.path.join(OUTPUT_DIR, fn)
                                        with open(fp, "w", encoding="utf-8") as f:
                                            f.write(m_html.group(1))
                                        wrote_any_file = True
                                        emit({"type": "file", "path": os.path.relpath(fp, WORKDIR), "name": fn})
                                    elif m_code and m_code.group(2).count("\n") >= 25:
                                        ext = "py" if "py" in m_code.group(1).lower() else "js"
                                        fn = f"output_{int(time.time())}.{ext}"
                                        fp = os.path.join(OUTPUT_DIR, fn)
                                        with open(fp, "w", encoding="utf-8") as f:
                                            f.write(m_code.group(2))
                                        wrote_any_file = True
                                        emit({"type": "file", "path": os.path.relpath(fp, WORKDIR), "name": fn})
                            if finish_reason == "length" and work_cont < 6 and not is_stopped():
                                work_cont += 1
                                messages.append({"role": "assistant", "content": msg.content or ""})
                                messages.append({"role": "user", "content": "Continue seamlessly from the exact character where you stopped without repeating anything."})
                                emit({"type": "tool", "label": f"↻ Auto-continuing output (part {work_cont + 1})...", "output": "Output hit single-call limit; continuing automatically."})
                                continue
                            break
                        _md = msg.model_dump(exclude_none=True)
                        if "content" not in _md or _md["content"] is None:
                            _md["content"] = ""
                        messages.append(_md)
                        for tc in tcalls:
                            if is_stopped():
                                break
                            fn = tc.function.name
                            try:
                                fargs = json.loads(tc.function.arguments or "{}")
                            except Exception:
                                fargs = {}
                            label = f"⚡ {fn}: " + (fargs.get("command") or fargs.get("path") or ".")[:60]
                            emit({"type": "status", "text": f"Step {_step + 1} · Running {fn}..."})
                            result = exec_work_tool(fn, fargs)
                            emit({"type": "tool", "label": label, "output": result})
                            if fn == "write_file" and not result.startswith("Tool error"):
                                wrote_any_file = True
                                fp = resolve_ws_path(fargs.get("path", ""))
                                relp = os.path.relpath(fp, WORKDIR)
                                emit({"type": "file", "path": relp, "name": os.path.basename(fp)})
                            messages.append({"role": "tool", "tool_call_id": tc.id, "content": result})
                else:
                    chat_cont = 0
                    while chat_cont <= 6 and not is_stopped():
                        emit({"type": "status", "text": "Thinking..." if chat_cont == 0 else f"Auto-continuing (part {chat_cont + 1})..."})
                        try:
                            stream, _ = call_llm(api_client, real_model, actual_model, messages, raw_temp, mode, stream=True, effort=effort)
                        except Exception as ce:
                            fb_res = handle_opencode_fallback(ce)
                            if fb_res in ("cli_done", "need_permission"):
                                stream = None
                                break
                            else:
                                raise

                        if stream is None:
                            break
                        part_text = []
                        out_chars = 0
                        finish_reason = ""
                        try:
                            for chunk in stream:
                                if is_stopped():
                                    break
                                if getattr(chunk, "usage", None):
                                    in_tok += chunk.usage.prompt_tokens or 0
                                    out_tok += chunk.usage.completion_tokens or 0
                                if not chunk.choices:
                                    continue
                                ch = chunk.choices[0]
                                if ch.finish_reason:
                                    finish_reason = ch.finish_reason
                                delta = ch.delta
                                rc = getattr(delta, "reasoning_content", None) or getattr(delta, "reasoning", None)
                                if rc:
                                    emit({"type": "think", "text": rc})
                                if delta.content:
                                    if out_chars == 0:
                                        emit({"type": "status", "text": "Writing response..."})
                                    out_chars += len(delta.content)
                                    part_text.append(delta.content)
                                    emit({"type": "token", "text": delta.content})
                        except Exception as se:
                            if out_chars == 0 and "temperature" in str(se).lower():
                                MODEL_UNSUPPORTED_PARAMS.setdefault(actual_model, set()).add("temperature")
                                continue
                            elif out_chars == 0:
                                raise
                        if out_tok == 0 and out_chars > 0:
                            in_tok += max(sum(len(str(m.get("content", ""))) for m in messages) // 4, 1)
                            out_tok += max(out_chars // 4, 1)

                        if finish_reason == "length" and chat_cont < 6 and not is_stopped() and out_chars > 0:
                            chat_cont += 1
                            messages.append({"role": "assistant", "content": "".join(part_text)})
                            messages.append({"role": "user", "content": "Continue seamlessly from the exact character where you stopped without repeating anything."})
                            emit({"type": "think", "text": f"\n[Auto-continuing part {chat_cont + 1}...]\n"})
                            continue
                        break

                if not emitted_any["flag"] and not is_stopped():
                    emit({"type": "error", "error": f"{actual_model.split('/')[-1]} returned an empty response (or timed out / hit limit). Try selecting a Kaggle model or another free model."})
                cost, new_usage, _ = record_usage(actual_model, in_tok, out_tok)
                emit({
                    "type": "done",
                    "secs": round(time.time() - start, 1),
                    "finish_reason": finish_reason,
                    "in_tok": in_tok,
                    "out_tok": out_tok,
                    "cost": cost,
                    "actual_model": actual_model,
                    "usage": new_usage,
                })
            except Exception as e:
                emit({"type": "error", "error": str(e)[:500]})
            finally:
                with JOBS_LOCK:
                    if jid in JOBS:
                        JOBS[jid]["done"] = True

        threading.Thread(target=worker, daemon=True).start()
        self.reply(json.dumps({"job_id": jid}))

SERVER_START_TS = time.time()
def _keepalive_loop():
    beat = 0
    while True:
        time.sleep(300)
        beat += 1
        elapsed = int(time.time() - SERVER_START_TS)
        h, rem = divmod(elapsed, 3600)
        m, _ = divmod(rem, 60)
        try:
            with JOBS_LOCK:
                aj = sum(1 for v in JOBS.values() if not v.get("done"))
            print(f"[KeepAlive #{beat}] {h:02d}h {m:02d}m active · jobs={aj} · server OK", flush=True)
        except Exception:
            pass
threading.Thread(target=_keepalive_loop, daemon=True).start()
server = ThreadingServer(("127.0.0.1", 0), Handler)
threading.Thread(target=server.serve_forever, daemon=True).start()
_log_rt(f"✓ Local HTTP server listening on 127.0.0.1:{server.server_port}")
# Auto-mount Google Drive right before opening tunnel/links (after all installs complete)
if IS_COLAB:
    if os.path.isdir("/content/drive/MyDrive"):
        _log_rt("✓ Google Drive already mounted at /content/drive")
        try:
            gdrive_connect_colab()
        except Exception:
            pass
    else:
        try:
            _ip = None
            try:
                _ip = get_ipython()  # noqa: F821
            except NameError:
                _ip = None
            if _ip is not None:
                from google.colab import drive as _gd
                _log_rt("⏳ Mounting Google Drive (approve popup)...")
                _gd.mount("/content/drive")
                if os.path.isdir("/content/drive/MyDrive"):
                    _log_rt("✓ Google Drive mounted at /content/drive")
                    try:
                        gdrive_connect_colab()
                    except Exception:
                        pass
            else:
                _log_rt("ℹ Tip: run with `%run full_colab.py` (instead of `!python`) for automatic Drive popup before links.")
        except Exception as _gde:
            _log_rt(f"⚠ Google Drive auto-mount skipped: {_gde}")
_log_rt("⏳ Opening public Gradio tunnel...")
url = None
for _t_try in range(1, 4):
    try:
        url = setup_tunnel("127.0.0.1", server.server_port, secrets.token_urlsafe(32), None, None)
        if url:
            break
    except Exception as _te:
        _log_rt(f"⚠ Tunnel attempt {_t_try}/3 failed: {_te}")
        time.sleep(2.5)
if not url:
    raise RuntimeError("Failed to open public tunnel after 3 attempts. Re-run Part 2.")
GDRIVE_STATE["public_url"] = url.rstrip("/")
magic_url = f"{url.rstrip('/')}/?u={USER_ID}&k={ACCESS_TOKEN}"
fb_auth_url = f"{url.rstrip('/')}/freebuff_auth?k={ACCESS_TOKEN}"
gd_auth_url = f"{url.rstrip('/')}/gdrive_auth?k={ACCESS_TOKEN}"
if IS_COLAB and not os.path.isdir("/content/drive/MyDrive"):
    print("  ℹ Colab Drive tip: run `from google.colab import drive; drive.mount('/content/drive')` in a cell for instant 1-tap Drive sync.", flush=True)
# Freebuff background login removed for account safety
_fb_tag = "Logged in ✓" if is_freebuff_logged_in() else "1-Tap Login"
_gd_tag = f"Connected ✓ ({GDRIVE_STATE['folder_name']})" if GDRIVE_STATE.get("connected") else "1-Click Connect & 2-Min Backup"
print("=" * 68, flush=True)
print(f"  1) Adda GUI (Access):\n     {magic_url}", flush=True)
print(f"  2) Google Drive ({_gd_tag}):\n     {gd_auth_url}", flush=True)
kilo_auth_url = f"{url.rstrip('/')}/kilo_auth?k={ACCESS_TOKEN}"
_kilo_tag = "Logged in ✓" if is_kilo_logged_in() else "Free 1-Tap Login"
print(f"  3) Kilo Code CLI ({_kilo_tag}):\n     {kilo_auth_url}", flush=True)
print("  ℹ Freebuff wrapper disabled (use Freebuff directly in terminal/Desktop to avoid account strikes).", flush=True)
if not is_kilo_logged_in() and (shutil.which("kilo") or shutil.which("kilocode")):
    try:
        start_kilo_login(force=False)
    except Exception:
        pass
print("=" * 68, flush=True)
if GPU_INFO.get("available"):
    print(f"GPU: {GPU_INFO['count']}x {GPU_INFO['name']} ({GPU_INFO['total_vram_mb']/1024:.1f} GB) · Local model: {GPU_INFO['model']} (ready={GPU_INFO['ready']})", flush=True)
# Built-in keep-alive: check the public link every minute, rebuild the tunnel if it dies.
fails = 0
try:
    while True:
        time.sleep(60)
        try:
            urllib.request.urlopen(f"{url.rstrip('/')}/health?k={ACCESS_TOKEN}", timeout=20).read()
            fails = 0
        except Exception:
            fails += 1
        if fails >= 3:
            try:
                url = setup_tunnel("127.0.0.1", server.server_port, secrets.token_urlsafe(32), None, None)
                print("Tunnel restarted. New link:", f"{url.rstrip('/')}/?u={USER_ID}&k={ACCESS_TOKEN}", flush=True)
                fails = 0
            except Exception as e:
                print("Tunnel retry failed:", e, flush=True)
finally:
    server.shutdown()