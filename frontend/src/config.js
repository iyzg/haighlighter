/**
 * Application configuration
 *
 * This file centralizes all configuration values for the frontend.
 * Environment variables are accessed via import.meta.env (Vite convention).
 */

export const config = {
    // API endpoint for submitting drafts
    apiUrl: import.meta.env.VITE_API_URL || 'http://localhost:8000',

    // API endpoints
    endpoints: {
        submitDraft: '/submit-draft',
        health: '/health',
    },
};
