/**
 * Quill Editor Wrapper Component
 *
 * This component wraps the Quill rich text editor and provides:
 * - Custom highlight blot for AI feedback visualization
 * - Keyboard shortcuts (Ctrl+Enter to submit)
 * - Click-to-remove highlights
 */

import React, { forwardRef, useEffect, useLayoutEffect, useRef } from 'react';
import Quill from 'quill';

const Inline = Quill.import('blots/inline');

/**
 * Custom Quill blot for highlighting text with AI feedback
 */
class HighlightBlot extends Inline {
    static blotName = 'highlight';
    static tagName = 'span';
    static className = 'ql-highlight';

    static create(value) {
        const node = super.create();
        node.setAttribute('data-highlight', value || 'true');
        return node;
    }

    static formats(node) {
        return node.getAttribute('data-highlight');
    }
}

Quill.register(HighlightBlot);

/**
 * Editor Component
 *
 * Uncontrolled React component wrapping Quill editor.
 *
 * Features:
 * - Rich text editing with Quill
 * - Custom highlight format for AI feedback
 * - Ctrl+Enter to submit text for analysis
 * - Click highlights to remove them
 *
 * Props:
 * - readOnly: Whether editor is read-only
 * - defaultValue: Initial Quill Delta content
 * - onTextChange: Callback for text changes
 * - onSelectionChange: Callback for selection changes
 * - onSubmit: Callback when user presses Ctrl+Enter
 */
const Editor = forwardRef(
    ({ readOnly, defaultValue, onTextChange, onSelectionChange, onSubmit }, ref) => {
        const containerRef = useRef(null);
        const defaultValueRef = useRef(defaultValue);
        const onTextChangeRef = useRef(onTextChange);
        const onSelectionChangeRef = useRef(onSelectionChange);
        const onSubmitRef = useRef(onSubmit);

        useLayoutEffect(() => {
            onTextChangeRef.current = onTextChange;
            onSelectionChangeRef.current = onSelectionChange;
            onSubmitRef.current = onSubmit;
        });

        useEffect(() => {
            ref.current?.enable(!readOnly);
        }, [ref, readOnly]);

        useEffect(() => {
            const container = containerRef.current;
            const editorContainer = container.appendChild(
                container.ownerDocument.createElement('div'),
            );

            // Create the Quill instance
            const quill = new Quill(editorContainer, {
                theme: 'snow',
                modules: { toolbar: false },
            });

            ref.current = quill;

            // Click handler: remove highlights when clicked
            editorContainer.addEventListener('click', (e) => {
                if (e.target.classList.contains('ql-highlight')) {
                    const range = quill.getSelection();
                    if (range) {
                        const [leaf] = quill.getLeaf(range.index);
                        const leafIndex = quill.getIndex(leaf);
                        const leafLength = leaf.text.length;
                        quill.formatText(leafIndex, leafLength, 'highlight', false);
                    }
                }
            });

            // Keyboard handler: Ctrl+Enter to submit
            editorContainer.addEventListener('keydown', (e) => {
                if (e.ctrlKey && e.key === 'Enter') {
                    e.preventDefault();
                    const text = quill.getText();
                    if (onSubmitRef.current) {
                        onSubmitRef.current(text);
                    }
                }
            });

            // Set initial content
            if (defaultValueRef.current) {
                quill.setContents(defaultValueRef.current);
            }

            // Register event listeners
            quill.on(Quill.events.TEXT_CHANGE, (...args) => {
                onTextChangeRef.current?.(...args);
            });

            quill.on(Quill.events.SELECTION_CHANGE, (...args) => {
                onSelectionChangeRef.current?.(...args);
            });

            // Cleanup
            return () => {
                ref.current = null;
                container.innerHTML = '';
            };
        }, [ref]);

        return <div ref={containerRef}></div>;
    },
);

Editor.displayName = 'Editor';

export default Editor;
