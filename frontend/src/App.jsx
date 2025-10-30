import React, { useRef, useState } from 'react';
import Editor from './Editor';
import Quill from 'quill';
import { config } from './config';

const Delta = Quill.import('delta');

const App = () => {
    const [range, setRange] = useState();
    const [lastChange, setLastChange] = useState();
    const [readOnly, setReadOnly] = useState(false);
    const [isLoading, setIsLoading] = useState(false);
    const [error, setError] = useState(null);

    // Use a ref to access the quill instance directly
    const quillRef = useRef();

    // Handle text submission from editor
    const handleTextSubmit = async (text) => {
        console.log('Text submitted from editor:', text);

        // Reset error state
        setError(null);
        setIsLoading(true);

        try {
            const apiUrl = `${config.apiUrl}${config.endpoints.submitDraft}`;
            console.log('Calling API:', apiUrl);

            const response = await fetch(apiUrl, {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify({ text: text }),
            });

            if (!response.ok) {
                throw new Error(`API error: ${response.status} ${response.statusText}`);
            }

            const result = await response.json();
            console.log('Feedback API response:', result);

            // Apply highlights based on API response
            if (quillRef.current && result && Array.isArray(result)) {
                const quill = quillRef.current;

                // Remove all existing highlights first
                const text = quill.getText();
                quill.formatText(0, text.length, 'highlight', false);

                // Apply new highlights based on tuples (start, length)
                result.forEach(([start, length]) => {
                    if (typeof start === 'number' && typeof length === 'number' && length > 0) {
                        quill.formatText(start, length, 'highlight', true);
                    }
                });

                console.log(`Applied ${result.length} highlights`);
            }
        } catch (error) {
            console.error('Error calling feedback API:', error);
            setError(error.message || 'Failed to get feedback. Please try again.');
        } finally {
            setIsLoading(false);
        }
    };

    return (
        <div className="app-container">
            <div className="header">
                <h1>Haighlighter</h1>
                <p className="subtitle">
                    AI-powered writing feedback • Press <kbd>Ctrl+Enter</kbd> to analyze
                </p>
            </div>

            {error && (
                <div className="error-message">
                    <strong>Error:</strong> {error}
                </div>
            )}

            {isLoading && (
                <div className="loading-message">
                    Analyzing your text...
                </div>
            )}

            <Editor
                ref={quillRef}
                readOnly={readOnly || isLoading}
                onSubmit={handleTextSubmit}
                defaultValue={new Delta()
                    .insert('Hello')
                    .insert('\n', { header: 1 })
                    .insert('Start writing your text here. Press ')
                    .insert('Ctrl+Enter', { bold: true })
                    .insert(' to get AI feedback. Highlighted areas show suggestions for improvement.')
                    .insert('\n')
                }
                onSelectionChange={setRange}
                onTextChange={setLastChange}
            />
        </div>
    );
};

export default App;