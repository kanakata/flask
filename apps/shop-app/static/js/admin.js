(function () {
    window.addEventListener("DOMContentLoaded", () => {
        (function () {
            // product form
            const product_sizes_container =
                document.querySelector(".form-group.sizes");
            if (!product_sizes_container) return;
            const category_select = document.querySelector(
                ".form-control.category"
            );

            const quantity_select = document.querySelector(
                ".form-control.quantity"
            );

            const edit_category = document.querySelector("#product-category");
            const edit_tag = document.querySelector("#product-tag");

            if (edit_category.value == "foot-ware") {
                product_sizes_update(shoe_sizes);
            }

            if (edit_tag.value == "single") {
                quantity_updater("single");
            }

            category_select.addEventListener("change", (event) => {
                const selected_option =
                    event.target.options[event.target.selectedIndex];
                switch (selected_option.value) {
                    case "foot-ware":
                        product_sizes_update(shoe_sizes);
                        break;
                    default:
                        product_sizes_update(cloth_sizes);
                        break;
                }
            });

            quantity_select.addEventListener("change", (event) => {
                const selected_option =
                    event.target.options[event.target.selectedIndex];
                switch (selected_option.value) {
                    case "single":
                        quantity_updater("single");
                        break;
                    default:
                        quantity_updater("multiple");
                        break;
                }
            });

            function product_sizes_update(sizes, empty = false) {
                product_sizes_container.textContent = "";
                if (!empty) {
                    sizes.forEach((size) => {
                        const holder = document.createElement("div");
                        holder.className = "form-check";
                        holder.setAttribute(
                            "style",
                            "display: flex; gap: 0.5rem; height: 2rem; align-items: center;"
                        );

                        // input
                        const input = document.createElement("input");
                        input.className = "form-check-input size";
                        input.type = "checkbox";
                        input.name = "product_sizes[]";
                        input.id = `size-${size}`;
                        input.value = size;

                        // label
                        const label = document.createElement("label");
                        label.textContent = size;
                        label.setAttribute("for", `size-${size}`);
                        label.className = "form-check-label";

                        const elements = [input, label];
                        for (let i = 0; i < elements.length; i++) {
                            holder.appendChild(elements[i]);
                        }

                        product_sizes_container.appendChild(holder);
                    });
                }
            }

            function check(checkboxes, element) {
                if (element.checked != true) {
                    checkboxes.forEach((element) => {
                        element.removeAttribute("disabled");
                    });
                } else {
                    checkboxes.forEach((element) => {
                        if (element.checked != true) {
                            element.setAttribute("disabled", true);
                        }
                    });
                }
            }

            function checkbox_updater(checkboxes) {
                checkboxes.forEach((element) => {
                    element.checked = false;
                    let name = element.getAttribute("name");
                    if (name.endsWith("[]")) {
                        element.setAttribute(
                            "name",
                            name
                                .split("")
                                .splice(0, name.length - 2)
                                .join("")
                        );
                    }
                    element.addEventListener("change", () => {
                        check(checkboxes, element);
                    });
                });
            }

            function quantity_updater(quantity) {
                const elements = document.querySelectorAll(
                    ".form-group .form-check-input"
                );
                const colors = document.querySelectorAll(
                    ".form-group .form-check-input.color"
                );
                const sizes = document.querySelectorAll(
                    ".form-group .form-check-input.size"
                );
                switch (quantity) {
                    case "single":
                        checkbox_updater(colors);
                        checkbox_updater(sizes);
                        break;
                    default:
                        elements.forEach((element) => {
                            element.checked = false;
                            element.removeAttribute("disabled");
                            element.removeEventListener("change", () => {
                                check(elements, element);
                            });
                            let name = element.getAttribute("name");
                            if (!name.endsWith("[]")) {
                                element.setAttribute("name", `${name}[]`);
                            }
                        });
                        break;
                }
            }
        })();

        /* ---- Active Nav Link ---- */
        const current = window.location.pathname.split("/").pop();
        document.querySelectorAll(".admin-nav-link").forEach((link) => {
            if (
                link.getAttribute("href") &&
                link.getAttribute("href").includes(current)
            ) {
                link.classList.add("active");
            }
        });

        /* ---- Confirm Delete ---- */
        document.addEventListener("click", (e) => {
            const btn = e.target.closest("[data-confirm]");
            if (!btn) return;
            if (!confirm(btn.dataset.confirm || "Are you sure?"))
                e.preventDefault();
        });

        /* ---- Image Preview on Upload ---- */
        document
            .querySelectorAll('input[type="file"][data-preview]')
            .forEach((input) => {
                input.addEventListener("change", () => {
                    const preview = document.getElementById(
                        input.dataset.preview
                    );
                    if (!preview || !input.files[0]) return;
                    const reader = new FileReader();
                    reader.onload = (e) => {
                        preview.src = e.target.result;
                        preview.style.display = "block";
                    };
                    reader.readAsDataURL(input.files[0]);
                });
            });

        /* ---- Sortable Table Columns ---- */
        document.querySelectorAll("th[data-sort]").forEach((th) => {
            th.style.cursor = "pointer";
            th.addEventListener("click", () => {
                const url = new URL(window.location);
                const current = url.searchParams.get("sort");
                const col = th.dataset.sort;
                url.searchParams.set("sort", col);
                url.searchParams.set(
                    "dir",
                    current === col
                        ? url.searchParams.get("dir") === "asc"
                            ? "desc"
                            : "asc"
                        : "asc"
                );
                window.location = url.toString();
            });
        });

        /* ---- Auto-close Alerts ---- */
        document.querySelectorAll(".alert-auto").forEach((alert) => {
            setTimeout(() => {
                alert.style.transition = "opacity 0.5s ease";
                alert.style.opacity = "0";
                setTimeout(() => alert.remove(), 500);
            }, 4000);
        });

        /* ---- Bulk Select checkboxes ---- */
        const selectAll = document.getElementById("select-all");
        if (selectAll) {
            selectAll.addEventListener("change", () => {
                document.querySelectorAll(".row-check").forEach((cb) => {
                    cb.checked = selectAll.checked;
                });
            });
        }

        /* ---- Character Counter ---- */
        document.querySelectorAll("[data-maxlength]").forEach((input) => {
            const max = parseInt(input.dataset.maxlength);
            const counter = document.createElement("small");
            counter.className = "char-counter";
            counter.style.cssText =
                "display:block;text-align:right;font-size:0.7rem;color:var(--text-muted);margin-top:4px;";
            input.after(counter);
            const update = () => {
                counter.textContent = `${input.value.length}/${max}`;
            };
            input.addEventListener("input", update);
            update();
        });

        (function () {
            if (
                window.location.pathname == "/admin/dashboard" ||
                window.location.pathname == "/admin/analytics"
            ) {
                let bar_revenue = document.getElementById("bar-revenue");
                // bar_revenue.width = bar_revenue.parentElement.clientWidth;
                // bar_revenue.height = bar_revenue.parentElement.clientHeight;
                let scores = [90, 91, 82, 94, 87, 78, 98];
                let subjects = [
                    "math",
                    "chem",
                    "eng",
                    "kis",
                    "geo",
                    "bus",
                    "phy",
                ];
                let title = "jane's scores";
                var chartId = new Chart(bar_revenue.getContext("2d"), {
                    type: "bar",
                    data: {
                        labels: subjects,
                        datasets: [
                            {
                                label: title,
                                data: scores,
                            },
                        ],
                    },
                    options: {
                        responsive: true,
                    },
                });

                let pie_revenue = document.getElementById("pie-revenue");
                scores = [90, 91, 82, 94, 87, 78, 98];
                subjects = ["math", "chem", "eng", "kis", "geo", "bus", "phy"];
                title = "jane's scores";
                var chartId = new Chart(pie_revenue.getContext("2d"), {
                    type: "pie",
                    data: {
                        labels: subjects,
                        datasets: [
                            {
                                label: title,
                                data: scores,
                            },
                        ],
                    },
                    options: {
                        responsive: true,
                    },
                });
            }
        })();
    });
})();
