// Mobile menu
var btn = document.getElementById("menuBtn");
var nav = document.getElementById("mainNav");
if (btn && nav) {
  btn.addEventListener("click", function () {
    var open = nav.classList.toggle("open");
    btn.setAttribute("aria-expanded", open ? "true" : "false");
  });
}

// Registration: show organisation field only for employers
var role = document.getElementById("role");
var orgField = document.getElementById("orgField");
if (role && orgField) {
  function toggleOrg() { orgField.style.display = role.value === "employer" ? "block" : "none"; }
  role.addEventListener("change", toggleOrg);
  toggleOrg();
}
