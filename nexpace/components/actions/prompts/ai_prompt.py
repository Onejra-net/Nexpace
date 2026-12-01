"""
AI prompt JavaScript injection helpers.

Builds JavaScript that finds an active or common chat input element, inserts
the prompt text, and dispatches input/change events so web apps register it.
"""


def build_ai_prompt_injection_script(prompt_json):
    """Return JS to inject prompt_json into a text input or editable chat box"""
    return f"""
    (function() {{
        let target = document.activeElement;

        // Fall back to the first matching input when focus is still on the document root
        if (
            !target ||
            target === document.body ||
            target === document.documentElement
        ) {{
            target = document.querySelector(
                'textarea, [contenteditable="true"], div[contenteditable]'
            );
        }}

        if (target) {{
            if (
                target.tagName === 'TEXTAREA' ||
                target.tagName === 'INPUT'
            ) {{
                target.focus();
                target.value = {prompt_json};

                // Dispatch input and change so controlled inputs update their state
                target.dispatchEvent(
                    new Event(
                        'input',
                        {{ bubbles: true }}
                    )
                );
                target.dispatchEvent(
                    new Event(
                        'change',
                        {{ bubbles: true }}
                    )
                );
            }} else if (
                target.getAttribute('contenteditable') === 'true' ||
                target.classList.contains('ProseMirror')
            ) {{
                target.focus();
                target.innerText = {prompt_json};

                // InputEvent with insertText helps rich-text editors like ProseMirror sync
                target.dispatchEvent(
                    new InputEvent(
                        'input',
                        {{
                            bubbles: true,
                            inputType: 'insertText',
                            data: {prompt_json}
                        }}
                    )
                );
            }}

            return "SUCCESS";
        }}

        return "NOT_FOUND";
    }})();
    """