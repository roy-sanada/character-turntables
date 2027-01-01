/* Character Turntables i18n: lightweight zh/en switcher.
   Default: browser language (zh* -> Chinese, otherwise English),
   so English readers from X land on English. Choice persists in localStorage. */
(function () {
  var KEY = 'ct-lang';
  var page = window.I18N_PAGE || {};
  var STR = {
    zh: {
      homeTitle: '角色 360° 转台 · Character Turntables',
      homeH1: '角色 360° 转台',
      homeSub: '点任意角色进入转台 · 左右拖动旋转 · 上下拖动看头脚 · 滚轮 / 双指缩放',
      enter: '进入转台 →',
      footerCount: 'Character Turntables · 共 5 位角色 · ',
      support: '☕ 支持这个项目',
      darkStage: '深色舞台', lightStage: '浅色舞台',
      loading: '正在载入 72 帧…',
      gizmo: '球形控制', gizmoTitle: '拖动球体无限转，圆点是当前方向',
      zoom: '缩放 ', pan: '上下移动 ', feet: '脚', head: '头',
      reset: '回到正面',
      hint: '拖人物或拖球旋转 · 上下拖动看头脚 · 滚轮 / 双指缩放',
      back: '← 全部角色',
      doubao: '豆包版', muse: 'Muse版',
      previewAlt: '八视角预览'
    },
    en: {
      homeTitle: 'Character Turntables · 360° Character Showcase',
      homeH1: 'Character Turntables',
      homeSub: 'Tap a character to open the turntable · drag sideways to rotate · drag up/down for head & feet · scroll / pinch to zoom',
      enter: 'Open turntable →',
      footerCount: 'Character Turntables · 5 characters · ',
      support: '☕ Support this project',
      darkStage: 'Dark stage', lightStage: 'Light stage',
      loading: 'Loading 72 frames…',
      gizmo: 'Orbit ball', gizmoTitle: 'Drag the ball to spin freely; the dot is the current direction',
      zoom: 'Zoom ', pan: 'Pan ', feet: 'Feet', head: 'Head',
      reset: 'Reset to front',
      hint: 'Drag the character or the ball to rotate · drag up/down for head & feet · scroll / pinch to zoom',
      back: '← All characters',
      doubao: 'Doubao', muse: 'Muse',
      previewAlt: '8-angle preview'
    }
  };
  var CHARS = {
    vice:      { zh: '薇思',        en: 'Vice',        subZh: 'Vice',            subEn: '薇思' },
    mature:    { zh: '麦卓',        en: 'Mature',      subZh: 'Mature',          subEn: '麦卓' },
    char010:   { zh: '艾莉亚・星语', en: 'Aria Starwhisper', subZh: 'char_010',        subEn: 'char_010 · 艾莉亚・星语' },
    char003:   { zh: '顾言辞',      en: 'Gu Yanci',    subZh: 'char_003 · P015', subEn: 'char_003 · P015 · 顾言辞' },
    moqinghan: { zh: '莫清寒',      en: 'Mo Qinghan',  subZh: 'Mo Qinghan',      subEn: '莫清寒' }
  };

  function detect() {
    try {
      var saved = localStorage.getItem(KEY);
      if (saved === 'zh' || saved === 'en') return saved;
    } catch (e) {}
    var nav = (navigator.language || 'zh').toLowerCase();
    return nav.indexOf('zh') === 0 ? 'zh' : 'en';
  }
  var lang = detect();

  function setText(el, text) { if (el && text != null) el.textContent = text; }
  function firstTextNode(el) {
    if (!el) return null;
    for (var i = 0; i < el.childNodes.length; i++)
      if (el.childNodes[i].nodeType === 3 && el.childNodes[i].textContent.trim()) return el.childNodes[i];
    return null;
  }

  function apply() {
    var t = STR[lang];
    document.documentElement.lang = lang === 'zh' ? 'zh-CN' : 'en';
    if (page.title) document.title = page.title[lang];
    else if (!page.slug) document.title = t.homeTitle;

    // Homepage
    var h1 = document.querySelector('header h1');
    if (page.h1) setText(h1, page.h1[lang]);
    else if (!page.slug) setText(h1, t.homeH1);
    if (!page.slug) {
      setText(document.querySelector('header p'), t.homeSub);
      document.querySelectorAll('.card').forEach(function (card) {
        var slug = (card.getAttribute('href') || '').replace(/\//g, '');
        var c = CHARS[slug]; if (!c) return;
        setText(card.querySelector('.name'), lang === 'zh' ? c.zh : c.en);
        setText(card.querySelector('.en'), lang === 'zh' ? c.subZh : c.subEn);
        setText(card.querySelector('.go'), t.enter);
        var img = card.querySelector('img');
        if (img) img.alt = (lang === 'zh' ? c.zh : c.en) + ' ' + t.previewAlt;
      });
      var footer = document.querySelector('footer');
      if (footer) {
        var n = firstTextNode(footer);
        if (n) n.textContent = t.footerCount;
        setText(footer.querySelector('a'), t.support);
      }
    }

    // Character page controls
    var bg = document.getElementById('bgBtn');
    if (bg) bg.textContent = document.body.classList.contains('dark') ? t.lightStage : t.darkStage;
    var loading = document.getElementById('loading');
    if (loading && /载入|Loading/.test(loading.textContent)) {
      var m = loading.textContent.match(/(豆包版|Muse版|Doubao|Muse)?\s*(\d+)?\s*(帧|frames)?/);
      var model = /豆包|Doubao/.test(loading.textContent) ? t.doubao
                : /Muse/.test(loading.textContent) ? t.muse : '';
      var count = (loading.textContent.match(/\d+/) || ['72'])[0];
      loading.textContent = lang === 'zh'
        ? '正在载入 ' + (model ? model + ' ' : '') + count + ' 帧…'
        : 'Loading ' + (model ? model + ' ' : '') + count + ' frames…';
    }
    var gizmo = document.getElementById('gizmo');
    if (gizmo) {
      gizmo.title = t.gizmoTitle;
      var gl = gizmo.closest('label'), gn = firstTextNode(gl);
      if (gn) gn.textContent = t.gizmo + '\n    ';
    }
    var zoom = document.getElementById('zoomSlider');
    if (zoom) { var zn = firstTextNode(zoom.closest('label')); if (zn) zn.textContent = t.zoom; }
    var pan = document.getElementById('panSlider');
    if (pan) {
      var pl = pan.closest('label'), pn = firstTextNode(pl);
      if (pn) pn.textContent = t.pan;
      var ends = pl.querySelectorAll('.pan-end');
      if (ends[0]) ends[0].textContent = t.feet;
      if (ends[1]) ends[1].textContent = t.head;
    }
    setText(document.getElementById('resetBtn'), t.reset);
    setText(document.querySelector('.hint'), t.hint);
    setText(document.querySelector('[data-showcase-home]'), t.back);
    document.querySelectorAll('.model-switch button').forEach(function (b) {
      b.textContent = b.dataset.model === 'doubao' ? t.doubao : t.muse;
    });
    var btn = document.getElementById('langBtn');
    if (btn) btn.textContent = lang === 'zh' ? 'EN' : '中文';
  }

  // Keep dynamically-set labels (stage toggle, model loading) in current language.
  var observer = new MutationObserver(function (muts) {
    var need = muts.some(function (m) {
      return m.target.id === 'bgBtn' || m.target.id === 'loading' ||
             (m.target.parentNode && (m.target.parentNode.id === 'bgBtn' || m.target.parentNode.id === 'loading'));
    });
    if (need) { observer.disconnect(); apply(); watch(); }
  });
  function watch() {
    observer.observe(document.body, { childList: true, characterData: true, subtree: true });
  }

  var btn = document.createElement('button');
  btn.id = 'langBtn'; btn.type = 'button';
  btn.setAttribute('aria-label', 'Switch language / 切换语言');
  btn.style.cssText = 'position:fixed;right:16px;top:14px;z-index:20;font:inherit;font-size:13px;' +
    'padding:6px 14px;border-radius:999px;border:1px solid rgba(128,120,105,.45);' +
    'background:rgba(255,255,255,.35);color:inherit;cursor:pointer;backdrop-filter:blur(4px)';
  btn.addEventListener('click', function () {
    lang = lang === 'zh' ? 'en' : 'zh';
    try { localStorage.setItem(KEY, lang); } catch (e) {}
    apply();
  });
  document.body.appendChild(btn);
  apply();
  watch();
})();
