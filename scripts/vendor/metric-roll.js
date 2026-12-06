/**
 * Lightweight tabular-nums value transition helper (MIT License).
 * Respects prefers-reduced-motion: reduce and falls back synchronously.
 */
(function (global) {
  "use strict";

  var REDUCED =
    typeof window !== "undefined" &&
    window.matchMedia &&
    window.matchMedia("(prefers-reduced-motion: reduce)").matches;

  function rollMetric(el, nextValue, opts) {
    if (!el) return;
    var options = opts || {};
    var decimals = typeof options.decimals === "number" ? options.decimals : 1;
    var suffix = options.suffix ? String(options.suffix) : "";
    var prefix = options.prefix ? String(options.prefix) : "";
    var duration = typeof options.duration === "number" ? options.duration : 220;

    var target = Number(nextValue);
    if (!Number.isFinite(target) || REDUCED) {
      el.textContent = prefix + (Number.isFinite(target) ? target.toFixed(decimals) : String(nextValue)) + suffix;
      el.dataset.rollVal = String(target);
      return;
    }

    var prev = Number(el.dataset.rollVal);
    if (!Number.isFinite(prev) || Math.abs(target - prev) < 1e-6) {
      el.textContent = prefix + target.toFixed(decimals) + suffix;
      el.dataset.rollVal = String(target);
      return;
    }

    if (el._rollRaf) cancelAnimationFrame(el._rollRaf);
    var start = performance.now();
    function step(now) {
      var t = Math.min(1, (now - start) / duration);
      var eased = 1 - Math.pow(1 - t, 3);
      var cur = prev + (target - prev) * eased;
      el.textContent = prefix + cur.toFixed(decimals) + suffix;
      if (t < 1) {
        el._rollRaf = requestAnimationFrame(step);
      } else {
        el.dataset.rollVal = String(target);
        el._rollRaf = 0;
      }
    }
    el._rollRaf = requestAnimationFrame(step);
  }

  global.OBPMetricRoll = { roll: rollMetric };
})(window);
