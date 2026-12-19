const body = document.getElementById("body");
const settings = document.getElementById("variable-settings");
const error = document.getElementById("variable-error");

const saved = JSON.parse(
    document.getElementById("saved-variables").textContent
);

const values = new Map();

saved.forEach(v => {

    values.set(v.name, {
        value: v.default_value || "",
        required: Boolean(v.is_required)
    });

});


function detectVariables() {

    const pattern = /{{\s*([a-zA-Z_]\w*)\s*}}/g;

    const matches = [...body.value.matchAll(pattern)];

    const allNames = matches.map(m => m[1]);

    const names = [...new Set(allNames)];

    const remaining = body.value.replace(pattern, "");

    const invalid = /[{}]/.test(remaining);

    error.textContent = "";

    body.setCustomValidity("");


    if (invalid) {

        error.style.color = "#fb7185";

        error.textContent =
            "Invalid variable format. Use {{topic}}.";

        body.setCustomValidity(error.textContent);

    } else if (names.length < allNames.length) {

        error.style.color = "#fbbf24";

        error.textContent =
            "Repeated variables will use the same value.";
    }


    settings.replaceChildren();


    if (!names.length) {

        settings.textContent = "No variables detected.";

        return;
    }


    names.forEach(name => {

        const data = values.get(name) || {
            value: "",
            required: true
        };

        values.set(name, data);

        const box = document.createElement("div");

        box.className = "template-box";

        box.style.marginBottom = "10px";


        const title = document.createElement("strong");

        title.textContent = name;


        const input = document.createElement("input");

        input.name = "default_" + name;

        input.placeholder = "Default value";

        input.value = data.value;

        input.oninput = () => {
            data.value = input.value;
        };


        const check = document.createElement("input");

        check.type = "checkbox";

        check.name = "required_" + name;

        check.checked = data.required;

        check.style.width = "auto";

        check.style.display = "inline";

        check.onchange = () => {
            data.required = check.checked;
        };


        const label = document.createElement("label");

        label.append(check, " Required");

        box.append(title, input, label);

        settings.appendChild(box);

    });

}

body.addEventListener("input", detectVariables);

detectVariables();