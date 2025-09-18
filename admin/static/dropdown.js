document.addEventListener("DOMContentLoaded", () => {
            const btn = document.getElementById("dropdownBtn");
            const menu = document.getElementById("dropdownMenu");

            btn.addEventListener("click", () => {
                menu.classList.toggle("show");
            });

            // cerrar si se hace click afuera
            window.addEventListener("click", (e) => {
                if (!btn.contains(e.target) && !menu.contains(e.target)) {
                    menu.classList.remove("show");
                }
            });
        });