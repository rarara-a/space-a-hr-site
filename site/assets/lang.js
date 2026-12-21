// 日本語／ベトナム語の切り替え。data-ja / data-vi を持つ要素の文字を入れ替える。選んだ言語はこのブラウザに保存する。
(function(){
  var KEY='hr-lang';
  function get(){try{return localStorage.getItem(KEY)||'ja'}catch(e){return 'ja'}}
  function apply(l){
    document.documentElement.lang=l;
    document.querySelectorAll('[data-ja]').forEach(function(e){var t=e.getAttribute('data-'+l);if(t!==null)e.textContent=t});
    document.querySelectorAll('[data-show]').forEach(function(e){e.hidden=e.getAttribute('data-show')!==l});
    document.querySelectorAll('.lang button').forEach(function(b){b.setAttribute('aria-pressed',b.dataset.l===l)});
    try{localStorage.setItem(KEY,l)}catch(e){}
    document.dispatchEvent(new CustomEvent('langchange',{detail:l}));
  }
  window.HRLang={get:get,apply:apply};
  document.addEventListener('click',function(e){var b=e.target.closest('.lang button');if(b)apply(b.dataset.l)});
  document.addEventListener('DOMContentLoaded',function(){apply(get())});
})();
