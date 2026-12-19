const template = document.getElementById("template").textContent;
const fields = document.getElementById("fields");
const preview = document.getElementById("preview");
const copy = document.getElementById("copy");
const message = document.getElementById("message");
const generate = document.getElementById("generate");

const id = location.pathname.split("/").filter(Boolean).pop();

const pattern = /{{\s*([a-zA-Z_]\w*)\s*}}/g;

const names = [...new Set(
    [...template.matchAll(pattern)].map(m => m[1])
)];

generate.disabled = true;
copy.disabled = true;


async function loadVariables() {

    try {

        const response = await fetch("/variables/" + id);

        if (!response.ok) {
            throw new Error();
        }

        const data = await response.json();

        if (!names.length) {
            fields.textContent = "No variables required.";
        }

        names.forEach(name => {

            const variable = data.variables.find(
                v => v.name === name
            );

            const input = document.createElement("input");

            input.dataset.name = name;
            input.placeholder = "Enter " + name;

            input.value = variable?.default_value || "";

            input.required = variable
                ? Boolean(variable.is_required)
                : true;

            const label = document.createElement("label");

            label.textContent = name +
                (input.required ? " *" : " (optional)");

            input.oninput = () => {
                copy.disabled = true;
                input.style.borderColor = "";
                preview.textContent = "Generate a new preview.";
                message.textContent = "";
            };

            label.appendChild(input);
            fields.appendChild(label);
        });

        generate.disabled = false;

    } catch {

        message.textContent = "Could not load variables.";
    }
}


generate.onclick = () => {

    const values = new Map();

    let valid = true;

    copy.disabled = true;

    for (const input of fields.querySelectorAll("input")) {

        if (input.required && !input.value.trim()) {

            input.style.borderColor = "red";
            valid = false;

        } else {

            input.style.borderColor = "";
        }

        values.set(input.dataset.name, input.value);
    }

    if (!valid) {

        message.textContent = "Fill all required variables.";
        preview.textContent = "Missing required values.";

        return;
    }

    preview.textContent = template.replace(
        pattern,
        (match, name) => values.get(name) || ""
    );

    message.textContent = "Preview generated.";

    copy.disabled = false;
};


copy.onclick = async () => {

    try {

        await navigator.clipboard.writeText(
            preview.textContent
        );

        message.textContent = "Copied successfully!";

    } catch {

        message.textContent = "Please copy the preview manually.";
    }
};


loadVariables(); 