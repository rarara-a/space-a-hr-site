// 言語はURLで分けている（ベトナム語＝/、日本語＝/ja/）。このファイルは表示の切り替えをしない。
// ページの言語を返す HRLang.get() と、data-show（言語ごとに出し分ける部品）の表示だけを受け持つ。
(function(){
  function get(){return document.documentElement.lang==='ja'?'ja':'vi'}
  window.HRLang={get:get};
  document.addEventListener('DOMContentLoaded',function(){
    var l=get();
    document.querySelectorAll('[data-show]').forEach(function(e){e.hidden=e.getAttribute('data-show')!==l});
  });
})();
