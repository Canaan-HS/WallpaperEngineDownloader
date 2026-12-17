// ==UserScript==
// @name         AutoCrawl
// @description  懶得繞過反爬的自動化獲取 https://steamdb.info/charts/ 遊戲 APP ID 的油猴腳本, 回到第一頁按下獲取即可
// @version      1.0
// @author       Canaan HS

// @match        *://steamdb.info/*

// @license      MPL-2.0

// @run-at       document-start
// @grant        GM_registerMenuCommand

// @require      https://update.greasyfork.org/scripts/487608/1983254/SyntaxLite_min.js
// ==/UserScript==

Lib.regMenu({
  "Start Get ID": {
    func() {
      let new_data = {};

      function task() {
        // 抓取名稱與 ID
        for (const tr of Lib.$qa("#table-apps tr.app")) {
          new_data[
            tr.$q(".applogo").nextElementSibling.$text() // name
          ] = tr.$gAttr("data-appid"); // id
        }

        // 判斷是否有下一頁
        const next = Lib.$q("button.next");
        if (!next.$gAttr("tabindex")) {
          next.click();
          task();
        } else {
          Lib.outputJson(new_data, "ID");
        }
      }

      task();
    }
  }
});