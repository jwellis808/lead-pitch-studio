// Minimal standalone renderer for .dc.html design components (sc-for, sc-if, {{holes}}, events).
(function () {
  class DCLogic {
    constructor(props) { this.props = props || {}; this.state = {}; }
    setState(p) { Object.assign(this.state, typeof p === 'function' ? p(this.state) : p); render(); }
    forceUpdate() { render(); }
  }
  window.DCLogic = DCLogic;
  var HOLE = /\{\{([^}]+)\}\}/g, WHOLE = /^\s*\{\{([^}]+)\}\}\s*$/;
  function lookup(path, scope) {
    path = path.trim();
    if (path === 'true') return true;
    if (path === 'false') return false;
    if (/^-?\d+(\.\d+)?$/.test(path)) return Number(path);
    if (/^(['"]).*\1$/.test(path)) return path.slice(1, -1);
    return path.split('.').reduce(function (o, k) { return o == null ? undefined : o[k]; }, scope);
  }
  function interp(str, scope) {
    return str.replace(HOLE, function (m, p) { var v = lookup(p, scope); return v == null ? '' : String(v); });
  }
  function renderNode(node, scope, out) {
    if (node.nodeType === 3) { out.appendChild(document.createTextNode(interp(node.nodeValue, scope))); return; }
    if (node.nodeType !== 1) return;
    var tag = node.localName;
    if (tag === 'sc-for') {
      var list = lookup(WHOLE.exec(node.getAttribute('list'))[1], scope) || [];
      var as = node.getAttribute('as') || 'item';
      list.forEach(function (it, i) {
        var s = Object.create(scope); s[as] = it; s.$index = i;
        node.childNodes.forEach(function (c) { renderNode(c, s, out); });
      });
      return;
    }
    if (tag === 'sc-if') {
      if (lookup(WHOLE.exec(node.getAttribute('value'))[1], scope)) node.childNodes.forEach(function (c) { renderNode(c, scope, out); });
      return;
    }
    var el = node.namespaceURI === 'http://www.w3.org/2000/svg'
      ? document.createElementNS(node.namespaceURI, node.localName)
      : document.createElement(tag);
    for (var i = 0; i < node.attributes.length; i++) {
      var a = node.attributes[i];
      if (a.name.indexOf('hint-') === 0) continue;
      var m = WHOLE.exec(a.value);
      if (/^on[a-z]/.test(a.name) && m) {
        var fn = lookup(m[1], scope);
        if (typeof fn === 'function') el.addEventListener(a.name.slice(2), fn);
        continue;
      }
      var v = m ? lookup(m[1], scope) : interp(a.value, scope);
      if (v === false || v == null) { if (a.name.indexOf('aria-') === 0) el.setAttribute(a.name, 'false'); continue; }
      el.setAttribute(a.name, String(v));
    }
    node.childNodes.forEach(function (c) { renderNode(c, scope, el); });
    out.appendChild(el);
  }
  var comp, tpl, root;
  function render() {
    var vals = comp.renderVals();
    var frag = document.createDocumentFragment();
    tpl.content.childNodes.forEach(function (c) { renderNode(c, vals, frag); });
    root.replaceChildren(frag);
  }
  window.dcMount = function (Component) {
    tpl = document.getElementById('dc-template');
    root = document.getElementById('dc-root');
    comp = new Component({});
    render();
  };
})();
