/* 基业长青 · 创业工具箱
   六个工具均为本地计算，数据保存在 localStorage，不上传服务器。
   依赖：无。与 site.js 共存。 */
(function () {
  "use strict";

  var root = document.querySelector("[data-tool]");
  if (!root) return;

  function $(sel, ctx) { return (ctx || root).querySelector(sel); }
  function $$(sel, ctx) { return Array.prototype.slice.call((ctx || root).querySelectorAll(sel)); }
  function num(el, fallback) {
    var v = parseFloat(el && el.value);
    return isFinite(v) ? v : (fallback || 0);
  }
  function clamp(n, lo, hi) { return Math.min(hi, Math.max(lo, n)); }
  function fmt(n) {
    if (!isFinite(n)) return "—";
    return Math.round(n).toString().replace(/\B(?=(\d{3})+(?!\d))/g, ",");
  }
  function money(n) {
    if (!isFinite(n)) return "—";
    if (Math.abs(n) >= 10000) return fmt(n / 10000) + " 万元";
    return fmt(n) + " 元";
  }
  function pct(n) { return (isFinite(n) ? n.toFixed(1) : "0.0") + "%"; }
  function setText(sel, text) { var el = $(sel); if (el) el.textContent = text; }
  function save(key, obj) {
    try { localStorage.setItem(key, JSON.stringify(obj)); return true; }
    catch (e) { return false; }
  }
  function load(key) {
    try { return JSON.parse(localStorage.getItem(key) || "null"); }
    catch (e) { return null; }
  }
  function flash(btn, text) {
    if (!btn) return;
    if (!btn.getAttribute("data-label")) btn.setAttribute("data-label", btn.textContent);
    btn.textContent = text;
    window.setTimeout(function () { btn.textContent = btn.getAttribute("data-label"); }, 1500);
  }
  function debounce(fn, wait) {
    var timer = null;
    return function () {
      window.clearTimeout(timer);
      timer = window.setTimeout(fn, wait || 300);
    };
  }
  function makeBar(name, value, max, type) {
    var row = document.createElement("div");
    row.className = "bar-row";
    var n = document.createElement("span");
    n.className = "name";
    n.textContent = name;
    var track = document.createElement("span");
    track.className = "bar-track" + (type ? " bar-track--" + type : "");
    var fill = document.createElement("span");
    fill.className = "bar-fill";
    var ratio = max > 0 ? clamp(value / max, 0, 1) : 0;
    fill.style.width = (ratio * 100).toFixed(1) + "%";
    track.appendChild(fill);
    var v = document.createElement("span");
    v.className = "val";
    v.textContent = money(value);
    row.appendChild(n); row.appendChild(track); row.appendChild(v);
    return row;
  }
  function bindSaveReset(key, collect, restore, defaults) {
    var saveBtn = $("[data-save]");
    var resetBtn = $("[data-reset]");
    if (saveBtn) {
      saveBtn.addEventListener("click", function () {
        var ok = save(key, collect());
        flash(saveBtn, ok ? "已保存到本地" : "浏览器禁止保存");
      });
    }
    if (resetBtn) {
      resetBtn.addEventListener("click", function () {
        try { localStorage.removeItem(key); } catch (e) {}
        restore(defaults);
      });
    }
  }

  /* ---------------- 1. 项目综合评分 ---------------- */
  function initScore() {
    var key = "ev-tool-score";
    var inputs = $$("[data-score]");
    var totalEl = $("#scoreTotal");
    var levelEl = $("#scoreLevel");
    var barsEl = $("#scoreBars");
    var labels = {
      market: "市场需求", capital: "资金匹配", skill: "能力门槛",
      competition: "竞争强度", repeat: "复购能力", cash: "现金流",
      longterm: "长期价值", legacy: "传承潜力"
    };
    function values() { return inputs.map(function (i) { return clamp(num(i), 0, 10); }); }
    function calc() {
      var vals = values();
      var sum = vals.reduce(function (a, b) { return a + b; }, 0);
      var avg = vals.length ? sum / vals.length : 0;
      totalEl.textContent = avg.toFixed(1);
      var level = avg >= 8 ? "A · 值得快速验证" :
        avg >= 6.5 ? "B · 有条件推进" :
        avg >= 5 ? "C · 需要补齐短板" : "D · 先重构或放弃";
      levelEl.textContent = level;
      barsEl.textContent = "";
      vals.forEach(function (v, idx) {
        var input = inputs[idx];
        var out = input.parentNode.querySelector("output");
        if (out) out.textContent = v;
        var name = labels[input.getAttribute("data-score")] || "维度 " + (idx + 1);
        barsEl.appendChild(makeBar(name, v * 10, 100, v >= 6.5 ? "profit" : "cost"));
      });
    }
    inputs.forEach(function (i) { i.addEventListener("input", calc); });
    var saved = load(key);
    if (saved && Array.isArray(saved.values)) {
      saved.values.forEach(function (v, idx) { if (inputs[idx]) inputs[idx].value = clamp(v, 0, 10); });
    }
    calc();
    bindSaveReset(
      key,
      function () { return { values: values(), savedAt: new Date().toISOString() }; },
      function () {
        inputs.forEach(function (i) { i.value = i.getAttribute("data-default") || 5; });
        calc();
      }
    );
  }

  /* ---------------- 2. 启动资金 ---------------- */
  function initBudget() {
    var key = "ev-tool-budget";
    var map = {
      rent: "#bRent", deposit: "#bDeposit", renov: "#bRenov", equip: "#bEquip",
      stock: "#bStock", staff: "#bStaff", salary: "#bSalary", prep: "#bPrep",
      mkt: "#bMkt", lic: "#bLic", other: "#bOther", buffer: "#bBuffer"
    };
    function read() {
      var d = {};
      Object.keys(map).forEach(function (k) { d[k] = Math.max(0, num($(map[k]))); });
      return d;
    }
    function calc() {
      var d = read();
      var depositCost = d.rent * d.deposit;
      var prepStaff = d.staff * d.salary * d.prep;
      var prepFixed = (d.rent + d.other) * d.prep;
      var oneTime = depositCost + d.renov + d.equip + d.stock + d.mkt + d.lic;
      var startup = oneTime + prepStaff + prepFixed;
      var monthly = d.rent + d.other + d.staff * d.salary;
      var reserve = startup + monthly * d.buffer;
      setText("#budgetTotal", money(startup));
      setText("#budgetReserve", money(reserve));
      setText("#budgetMonthly", money(monthly));
      setText("#budgetBreakdown", money(oneTime) + " 一次性投入 · " + money(prepStaff + prepFixed) + " 筹备期支出");
      var barsEl = $("#budgetBars");
      barsEl.textContent = "";
      var rows = [
        ["押金", depositCost], ["装修", d.renov], ["设备", d.equip],
        ["首批库存", d.stock], ["筹备期人力", prepStaff],
        ["筹备期租金", prepFixed], ["营销与证照", d.mkt + d.lic]
      ];
      var max = rows.reduce(function (m, r) { return Math.max(m, r[1]); }, 1);
      rows.forEach(function (r) { barsEl.appendChild(makeBar(r[0], r[1], max, "cost")); });
    }
    $$("input").forEach(function (i) { i.addEventListener("input", calc); });
    var saved = load(key);
    if (saved && saved.data) {
      Object.keys(map).forEach(function (k) { if (saved.data[k] != null) $(map[k]).value = saved.data[k]; });
    }
    calc();
    bindSaveReset(
      key,
      function () { return { data: read(), savedAt: new Date().toISOString() }; },
      function () {
        var defaults = { rent: 8000, deposit: 3, renov: 60000, equip: 40000, stock: 30000, staff: 3, salary: 6000, prep: 3, mkt: 15000, lic: 8000, other: 3000, buffer: 6 };
        Object.keys(defaults).forEach(function (k) { $(map[k]).value = defaults[k]; });
        calc();
      }
    );
  }

  /* ---------------- 3. 盈亏平衡 ---------------- */
  function initBreakEven() {
    var key = "ev-tool-break-even";
    function read() {
      return {
        fixed: Math.max(0, num($("#eFixed"))),
        price: Math.max(0, num($("#ePrice"))),
        variable: Math.max(0, num($("#eVariable")))
      };
    }
    function calc() {
      var d = read();
      var contribution = d.price - d.variable;
      var rate = d.price > 0 ? contribution / d.price * 100 : 0;
      var units = contribution > 0 ? d.fixed / contribution : Infinity;
      var revenue = isFinite(units) ? units * d.price : Infinity;
      setText("#eContribution", money(contribution));
      setText("#eRate", pct(rate));
      setText("#eUnits", isFinite(units) ? fmt(units) + " 件/月" : "无法保本");
      setText("#eRevenue", isFinite(revenue) ? money(revenue) : "—");
      setText("#eFormula", "保本销量 = 固定成本 ÷（单价 − 单位变动成本）= " +
        fmt(d.fixed) + " ÷ (" + fmt(d.price) + " − " + fmt(d.variable) + ") = " +
        (isFinite(units) ? fmt(units) + " 件" : "无解"));
      var warn = $("#eWarn");
      if (contribution <= 0) {
        warn.textContent = "单位售价不高于单位变动成本：每卖一件都在亏损，需要先调整价格或成本结构。";
        warn.hidden = false;
      } else {
        warn.hidden = true;
      }
      var barsEl = $("#eBars");
      barsEl.textContent = "";
      barsEl.appendChild(makeBar("单件售价", d.price, Math.max(d.price, d.variable, 1), "profit"));
      barsEl.appendChild(makeBar("单位变动成本", d.variable, Math.max(d.price, d.variable, 1), "cost"));
      barsEl.appendChild(makeBar("单位贡献毛利", Math.max(0, contribution), Math.max(d.price, 1), "profit"));
    }
    $$("input").forEach(function (i) { i.addEventListener("input", calc); });
    var saved = load(key);
    if (saved && saved.data) {
      if (saved.data.fixed != null) $("#eFixed").value = saved.data.fixed;
      if (saved.data.price != null) $("#ePrice").value = saved.data.price;
      if (saved.data.variable != null) $("#eVariable").value = saved.data.variable;
    }
    calc();
    bindSaveReset(
      key,
      function () { return { data: read(), savedAt: new Date().toISOString() }; },
      function () {
        $("#eFixed").value = 30000; $("#ePrice").value = 120; $("#eVariable").value = 55;
        calc();
      }
    );
  }

  /* ---------------- 4. 利润测算 ---------------- */
  function initProfit() {
    var key = "ev-tool-profit";
    function read() {
      return {
        revenue: Math.max(0, num($("#pRevenue"))),
        cogs: Math.max(0, num($("#pCogs"))),
        staff: Math.max(0, num($("#pStaff"))),
        rent: Math.max(0, num($("#pRent"))),
        mkt: Math.max(0, num($("#pMkt"))),
        other: Math.max(0, num($("#pOther")))
      };
    }
    function calc() {
      var d = read();
      var gross = d.revenue - d.cogs;
      var grossRate = d.revenue > 0 ? gross / d.revenue * 100 : 0;
      var fixed = d.staff + d.rent + d.mkt + d.other;
      var op = gross - fixed;
      var opRate = d.revenue > 0 ? op / d.revenue * 100 : 0;
      setText("#pGross", money(gross));
      setText("#pGrossRate", pct(grossRate));
      setText("#pOp", money(op));
      setText("#pOpRate", pct(opRate));
      setText("#pFormula", "营业利润 = 销售额 − 产品成本 − 人员 − 租金 − 营销 − 其他 = " +
        fmt(d.revenue) + " − " + fmt(d.cogs) + " − " + fmt(fixed) + " = " + fmt(op) + " 元");
      var status = $("#pStatus");
      if (op < 0) {
        status.textContent = "当前为亏损。需要提高销售额、提高毛利率或压缩固定费用。";
        status.hidden = false;
      } else {
        status.hidden = true;
      }
      var barsEl = $("#pBars");
      barsEl.textContent = "";
      var max = Math.max(d.revenue, d.cogs + fixed, 1);
      barsEl.appendChild(makeBar("销售额", d.revenue, max, "profit"));
      barsEl.appendChild(makeBar("产品成本", d.cogs, max, "cost"));
      barsEl.appendChild(makeBar("固定费用", fixed, max, "cost"));
      barsEl.appendChild(makeBar(Math.max(0, op) === op ? "营业利润" : "亏损", Math.abs(op), max, op >= 0 ? "profit" : "cost"));
    }
    $$("input").forEach(function (i) { i.addEventListener("input", calc); });
    var saved = load(key);
    if (saved && saved.data) {
      Object.keys(saved.data).forEach(function (k) {
        var el = { revenue: "#pRevenue", cogs: "#pCogs", staff: "#pStaff", rent: "#pRent", mkt: "#pMkt", other: "#pOther" }[k];
        if (el) $(el).value = saved.data[k];
      });
    }
    calc();
    bindSaveReset(
      key,
      function () { return { data: read(), savedAt: new Date().toISOString() }; },
      function () {
        $("#pRevenue").value = 200000; $("#pCogs").value = 90000;
        $("#pStaff").value = 45000; $("#pRent").value = 12000;
        $("#pMkt").value = 15000; $("#pOther").value = 8000;
        calc();
      }
    );
  }

  /* ---------------- 5. 可行性检查清单 ---------------- */
  function initChecklist() {
    var key = "ev-tool-checklist";
    var boxes = $$("input[type=checkbox]");
    var groups = $$(".check-group");
    var bar = $("#checkBar");
    var percentEl = $("#checkPercent");
    var countEl = "#checkCount";
    function update() {
      var done = 0;
      groups.forEach(function (g) {
        var gb = $$("input[type=checkbox]", g);
        var gd = gb.filter(function (b) { return b.checked; }).length;
        done += gd;
        var score = g.querySelector(".group-score");
        if (score) score.textContent = gd + " / " + gb.length;
      });
      var total = boxes.length;
      var p = total ? Math.round(done / total * 100) : 0;
      setText(percentEl, p + "%");
      if (bar) bar.style.width = p + "%";
      setText(countEl, done + " / " + total + " 项已完成");
      save(key, { checked: boxes.map(function (b) { return b.checked; }) });
    }
    boxes.forEach(function (b) { b.addEventListener("change", update); });
    var saved = load(key);
    if (saved && Array.isArray(saved.checked)) {
      saved.checked.forEach(function (v, idx) { if (boxes[idx]) boxes[idx].checked = !!v; });
    }
    update();
    var resetBtn = $("[data-reset]");
    if (resetBtn) {
      resetBtn.addEventListener("click", function () {
        boxes.forEach(function (b) { b.checked = false; });
        try { localStorage.removeItem(key); } catch (e) {}
        update();
      });
    }
  }

  /* ---------------- 6. 商业模式画布 ---------------- */
  function initCanvas() {
    var key = "ev-tool-canvas";
    var areas = $$("textarea");
    function read() {
      var d = {};
      areas.forEach(function (a) { d[a.getAttribute("data-block")] = a.value; });
      return d;
    }
    function write(data) {
      areas.forEach(function (a) { a.value = (data && data[a.getAttribute("data-block")]) || ""; });
    }
    var persist = debounce(function () { save(key, { data: read(), savedAt: new Date().toISOString() }); }, 400);
    areas.forEach(function (a) { a.addEventListener("input", persist); });
    var saved = load(key);
    if (saved && saved.data) write(saved.data);
    var saveBtn = $("[data-save]");
    if (saveBtn) {
      saveBtn.addEventListener("click", function () {
        var ok = save(key, { data: read(), savedAt: new Date().toISOString() });
        flash(saveBtn, ok ? "已保存到本地" : "浏览器禁止保存");
      });
    }
    var clearBtn = $("[data-clear]");
    if (clearBtn) {
      clearBtn.addEventListener("click", function () {
        if (!window.confirm("确定清空画布上的全部内容吗？此操作不可撤销。")) return;
        areas.forEach(function (a) { a.value = ""; });
        try { localStorage.removeItem(key); } catch (e) {}
      });
    }
    var dlBtn = $("[data-download]");
    if (dlBtn) {
      dlBtn.addEventListener("click", function () {
        var lines = ["商业模式画布", "生成时间：" + new Date().toLocaleString(), ""];
        areas.forEach(function (a) {
          var label = a.parentNode.querySelector("label");
          lines.push("【" + (label ? label.textContent.replace(/^\s*0?\d+\s*/, "").trim() : a.getAttribute("data-block")) + "】");
          lines.push(a.value || "（未填写）");
          lines.push("");
        });
        var blob = new Blob([lines.join("\n")], { type: "text/plain;charset=utf-8" });
        var url = URL.createObjectURL(blob);
        var link = document.createElement("a");
        link.href = url;
        link.download = "商业模式画布.txt";
        document.body.appendChild(link);
        link.click();
        document.body.removeChild(link);
        window.setTimeout(function () { URL.revokeObjectURL(url); }, 1000);
      });
    }
  }

  var name = root.getAttribute("data-tool");
  if (name === "project-score") initScore();
  else if (name === "startup-budget") initBudget();
  else if (name === "break-even") initBreakEven();
  else if (name === "profit-calculator") initProfit();
  else if (name === "feasibility-checklist") initChecklist();
  else if (name === "business-canvas") initCanvas();
})();