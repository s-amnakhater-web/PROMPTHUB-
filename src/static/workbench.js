
const template = document.getElementById("template").textContent;
const fields = document.getElementById("fields");
const preview = document.getElementById("preview");
const copy = document.getElementById("copy");
const message = document.getElementById("message");

const names = [...new Set(
    [...template.matchAll(/{{\s*(\w+)\s*}}/g)].map(m => m[1])
)];

names.forEach(name => {
    const label = document.createElement("label");
    label.textContent = name + ": ";

    const input = document.createElement("input");
    input.dataset.name = name;

    label.appendChild(input);
    fields.appendChild(label);
});

document.getElementById("generate").onclick = () => {
    let result = template;
    message.textContent = "";

    for (const input of fields.querySelectorAll("input")) {
        if (!input.value.trim()) {
            message.textContent = "Fill all variables.";
            copy.disabled = true;
            return;
        }

        const pattern = new RegExp(
            "{{\\s*" + input.dataset.name + "\\s*}}", "g"
        );
        result = result.replace(pattern, input.value);
    }

    preview.textContent = result;
    copy.disabled = false;
};

copy.onclick = async () => {
    try {
        await navigator.clipboard.writeText(preview.textContent);
        message.textContent = "Copied!";
    } catch {
        message.textContent = "Copy the preview manually.";
    }
};
