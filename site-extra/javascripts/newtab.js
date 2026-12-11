// Links to the raw files (schema, profiles, examples, spec sheets) and to other sites (vendor pages,
// datasheets) open in a new tab: the browser shows the files without the site, and a vendor page
// replaces it, so there would be no way back.
document.querySelectorAll("a[href]").forEach(function (a) {
  var path = a.pathname || "";
  var elsewhere = a.host && a.host !== location.host;
  if (elsewhere || /\/downloads\//.test(path) || /\.(ya?ml|json|pdf)$/i.test(path)) {
    a.target = "_blank";
    a.rel = "noopener";
  }
});
